"""The steps of the workflows that decide what goes on main and on the website, run against repositories of their own."""
import json
import os
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

FLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"
FLOW, SITE = ((FLOWS / f"{name}.yml").read_text(encoding="utf-8") for name in ("drift", "pages"))
step = lambda flow, name: textwrap.dedent(re.search(rf"(?m)^      - id: {name}\n(?:.*\n)*?        run: \|\n((?:          .*\n)+)", flow)[1])
WHO = {"GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@example.com", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@example.com", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


class Hub(unittest.TestCase):
    """A repository on a hub, with a second commit that waits on a branch."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name)
        self.git(".", "init", "-q", "--bare", "-b", "main", "hub")
        self.git(".", "clone", "-q", "hub", "here")
        self.commit("first")
        self.git("here", "push", "-q", "origin", "HEAD:refs/heads/main")
        self.commit("repair")
        self.repair = self.git("here", "rev-parse", "HEAD")
        self.git("here", "push", "-q", "origin", "HEAD:refs/heads/drift-repair")

    def git(self, place, *words):
        return subprocess.run(["git", *words], cwd=self.root / place, env=os.environ | WHO, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name):
        self.git("here", "commit", "-q", "--allow-empty", "-m", name)


class Land(Hub):
    def land(self):
        out = self.root / "output"
        out.write_text("")
        done = subprocess.run(["bash", "-e", "-c", step(FLOW, "land")], cwd=self.root / "here", env=os.environ | WHO | {"COMMIT": self.repair, "GITHUB_OUTPUT": str(out)}, capture_output=True, text=True)
        return done.returncode, out.read_text().strip(), self.git("hub", "rev-parse", "main") == self.repair

    def test_a_tested_repair_lands_and_its_branch_goes(self):
        self.assertEqual(self.land(), (0, "landed=yes", True))
        self.assertEqual(self.git("hub", "branch", "--format", "%(refname:short)"), "main")

    def test_a_main_that_went_on_is_no_fault_and_is_left_alone(self):
        self.git("here", "checkout", "-q", "HEAD^")
        self.commit("somebody else")
        self.git("here", "push", "-q", "origin", "HEAD:refs/heads/main")
        self.assertEqual(self.land(), (0, "landed=no", False))
        self.assertEqual(self.git("hub", "log", "-1", "--format=%s", "main"), "somebody else")

    def test_any_other_refusal_is_a_fault(self):
        hook = self.root / "hub/hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        status, said, landed = self.land()
        self.assertEqual((status != 0, said, landed), (True, "", False))

    def test_the_website_is_published_only_with_the_repair(self):
        site = FLOW[FLOW.index("\n  site:\n"):FLOW.index("\n  issue:\n")]
        self.assertIn("needs.land.outputs.landed != 'no'", site)


class Which(Hub):
    """Which commit the website is published from."""
    def setUp(self):
        super().setUp()
        self.commits = [self.git("here", "rev-parse", "HEAD^"), self.repair]
        for name in ("third", "fourth"):
            self.commit(name)
            self.commits.append(self.git("here", "rev-parse", "HEAD"))
        self.tools = self.root / "tools"
        self.tools.mkdir()

    def which(self, commit, tested, online=None, status=22):
        """The step with gh and curl that answer so; the commits are named by their place on main."""
        name = lambda k: self.commits[k]
        for tool, says in (("gh", "\\n".join(map(name, tested))), ("curl", None if online is None else json.dumps({"commit": name(online)}))):
            path = self.tools / tool
            path.write_text("#!/bin/sh\n" + (f"exit {status}\n" if says is None else f"printf '{says}\\n'\n"))
            path.chmod(0o755)
        out = self.root / "output"
        out.write_text("")
        env = os.environ | WHO | {"COMMIT": name(commit), "GITHUB_OUTPUT": str(out), "GITHUB_REPOSITORY": "x/y", "PATH": f"{self.tools}:{os.environ['PATH']}"}
        done = subprocess.run(["bash", "-e", "-c", step(SITE, "which")], cwd=self.root / "here", env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual("gives way" in done.stdout, not out.read_text())
        return out.read_text().strip() == f"commit={name(commit)}"

    def test_a_tested_commit_is_published_although_main_went_on(self):
        self.assertTrue(self.which(1, tested=[1, 0], online=0))

    def test_it_gives_way_to_a_newer_tested_one(self):
        self.assertFalse(self.which(1, tested=[2, 1, 0], online=0))

    def test_an_old_run_never_brings_an_old_site_back(self):
        self.assertFalse(self.which(1, tested=[], online=3))

    def test_the_same_commit_may_be_published_again(self):
        self.assertTrue(self.which(3, tested=[3, 2], online=3))

    def test_a_website_without_the_file_holds_nothing_back(self):
        self.assertTrue(self.which(2, tested=[2, 1]))

    def test_a_website_that_does_not_answer_is_a_fault(self):
        for status in (6, 28):     # no address, no answer in time: a newer one may be online
            with self.assertRaises(AssertionError):
                self.which(2, tested=[2, 1], status=status)

    def test_a_commit_that_is_not_on_main_is_a_fault(self):
        self.git("here", "checkout", "-q", "HEAD^")
        self.commit("elsewhere")
        self.commits.append(self.git("here", "rev-parse", "HEAD"))
        self.git("here", "checkout", "-q", self.commits[3])
        with self.assertRaises(AssertionError):
            self.which(4, tested=[4])

    def test_both_workflows_may_read_the_runs(self):
        for flow, job in ((SITE, "which"), (FLOW, "site")):
            part = re.search(rf"(?ms)^  {job}:\n(.*?)(?=^  \S|\Z)", flow)[1]
            self.assertIn("actions: read", part)


if __name__ == "__main__":
    unittest.main()
