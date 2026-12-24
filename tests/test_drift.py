"""The step of drift.yml that puts a tested repair on main, run against repositories of its own."""
import os
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

FLOW = (Path(__file__).resolve().parents[1] / ".github/workflows/drift.yml").read_text(encoding="utf-8")
STEP = textwrap.dedent(re.search(r"(?m)^      - id: land\n(?:.*\n)*?        run: \|\n((?:          .*\n)+)", FLOW)[1])
WHO = {"GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@example.com", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@example.com", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


class Land(unittest.TestCase):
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

    def land(self):
        out = self.root / "output"
        out.write_text("")
        done = subprocess.run(["bash", "-e", "-c", STEP], cwd=self.root / "here", env=os.environ | WHO | {"COMMIT": self.repair, "GITHUB_OUTPUT": str(out)}, capture_output=True, text=True)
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


if __name__ == "__main__":
    unittest.main()
