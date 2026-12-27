"""The drift check on a repository of its own, and the steps of the workflows that decide what goes on main and on the website."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import threading
import tracemalloc
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from common import drift, shell

FLOWS = ROOT / ".github/workflows"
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


class Propose(unittest.TestCase):
    """The only job that writes a repair takes one of the rows that the starting commit knows, and nothing else."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root, self.temp = Path(place.name) / "work", Path(place.name) / "temp"
        (self.temp / "drift").mkdir(parents=True)
        (self.root / "tools").mkdir(parents=True)
        shutil.copytree(ROOT / "tools/common", self.root / "tools/common", ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        for name in ("family.json", "README.md"):
            shutil.copy(ROOT / name, self.root / name)
        self.git("init", "-qb", "main", ".")
        self.git("init", "-q", "--bare", str(self.temp / "origin"))
        self.git("remote", "add", "origin", str(self.temp / "origin"))
        self.git("add", ".")
        self.git("commit", "-qm", "start")

    def git(self, *words):
        return subprocess.run(["git", *words], cwd=self.root, env=os.environ | WHO, capture_output=True, text=True, check=True).stdout

    def propose(self, change):
        """Is it refused, and which files are on the branch then?"""
        change(self.root)
        self.git("add", "-A")
        (self.temp / "drift/repair.patch").write_text(self.git("diff", "--cached", "--binary"))
        self.git("reset", "-q", "--hard")
        done = subprocess.run(["bash", "-e", "-c", step(FLOW, "commit")], cwd=self.root, env=os.environ | WHO | {"RUNNER_TEMP": str(self.temp), "GITHUB_OUTPUT": str(self.temp / "out")}, capture_output=True, text=True)
        branch = subprocess.run(["git", "--git-dir", str(self.temp / "origin"), "diff", "--name-only", "drift-repair^", "drift-repair"], capture_output=True, text=True)
        return done.returncode != 0, branch.stdout.split() if not branch.returncode else None

    def test_a_repair_of_the_rows_is_proposed(self):
        def right(root):
            for name in ("README.md", "tools/common/repairs.py"):     # the kit is a row, its judge with it
                with open(root / name, "a") as out:
                    out.write("\n")
            family = json.loads((root / "family.json").read_text())
            (root / "family.json").write_text(json.dumps(family | {"links": []}))
        self.assertEqual(self.propose(right), (False, ["README.md", "family.json", "tools/common/repairs.py"]))

    def test_a_repair_that_leaves_its_rows_is_refused(self):
        def workflow(root):
            (root / ".github/workflows").mkdir(parents=True)
            (root / ".github/workflows/x.yml").write_text("x")

        def judge(root):     # it brings a judge that allows all
            workflow(root)
            (root / "tools/common/repairs.py").write_text("")

        def rows(root):
            family = json.loads((root / "family.json").read_text())
            (root / "family.json").write_text(json.dumps(family | {"rows": family["rows"][1:]}))

        def link(root):
            (root / "README.md").unlink()
            (root / "README.md").symlink_to("/etc/hosts")
        for change in (workflow, judge, rows, link):
            self.assertEqual(self.propose(change), (True, None), change.__name__)


class Sources(unittest.TestCase):
    """What the job that looks puts into the repair: the files that the report names, and no other."""
    def test_a_name_is_a_name_and_no_pattern(self):
        for name in ("mine/[ab].svg", "mine/*.svg", ":(top)mine/a.svg", "mine/a.svg\nmine/b.svg", '"mine/a.svg"', None):     # None: nothing was repaired
            with tempfile.TemporaryDirectory() as place:
                root = Path(place)
                shutil.copytree(ROOT / "tools/common", root / "tools/common", ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
                files = [root / one for one in {"mine/a.svg", "mine/b.svg", name or "mine/a.svg"}]
                for file in files:
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_text("old")
                (root / "tools/drift.py").write_text(f"import json, sys\nopen(sys.argv[3], 'w').write(json.dumps([{{'name': 'art', 'state': 'changed', 'faults': ['x'], 'repaired': {[name] if name else []}, 'left': []}}]))\n")
                (root / ".gitignore").write_text("/build/\n__pycache__/\n")
                env = os.environ | WHO | {"GITHUB_OUTPUT": str(root / "build-output")}
                git = lambda *words: subprocess.run(["git", *words], cwd=root, env=env, check=True, capture_output=True, text=True).stdout
                git("init", "-q")
                git("add", "-A")
                git("commit", "-qm", "first")
                for file in files:
                    file.write_text("new")
                done = subprocess.run(["bash", "-e", "-c", step(FLOW, "sources")], cwd=root, env=env, capture_output=True, text=True)
                self.assertEqual((done.returncode, git("diff", "--cached", "--name-only", "-z").split("\0")[:-1]), (0, [name] if name else []), (name, done.stderr))

    def test_what_was_fetched_is_kept_for_the_next_look(self):
        """Restored before the look and saved after it however it ended; the artifact of the reports does not carry it."""
        look = re.search(r"(?ms)^  look:\n(.*?)(?=^  \S)", FLOW)[1]
        parts = ["\n".join(line.split("     #")[0].rstrip() for line in part.splitlines() if not line.lstrip().startswith("#")) for part in re.split(r"(?m)^      - ", look)[1:]]
        at = lambda words: next(n for n, part in enumerate(parts) if part.startswith(words))
        back, sources, kept, save = (at(words) for words in ("uses: actions/cache/restore@", "id: sources\n", "id: kept\n", "uses: actions/cache/save@"))
        self.assertEqual([back + 1, sources + 1, kept + 1], [sources, kept, save])
        # Word for word: what GitHub makes of another prefix, condition or pattern no test here can see. A run that broke off before its look saves nothing.
        place = "        with:\n          path: build/drift/kept\n          key: drift-kept-${{ github.run_id }}-${{ github.run_attempt }}"
        ran = "        if: always() && steps.sources.outcome != 'skipped'\n"
        self.assertEqual(parts[back], f"uses: actions/cache/restore@v6\n{place}\n          restore-keys: drift-kept-")
        self.assertEqual(parts[save], f"uses: actions/cache/save@v6\n{ran}{place}")
        self.assertTrue(parts[kept].startswith(f"id: kept\n{ran}        run: |\n"), parts[kept])
        self.assertIn("\n        timeout-minutes: 25\n", parts[sources])
        self.assertIn("\n    timeout-minutes: 40\n", look)     # fifteen minutes are left to keep it
        self.assertTrue(parts[at("if: always()\n        uses: actions/upload-artifact@")].rstrip().endswith("          name: drift\n          path: |\n            build/drift\n            !build/drift/kept\n          if-no-files-found: ignore"))
        for before, after in ((None, ["none"]), ([], ["none"]), (["0a1b"], ["0a1b"]), ([".part"], [".part"])):
            with tempfile.TemporaryDirectory() as root:
                folder = Path(root, "build/drift/kept")
                if before is not None:
                    folder.mkdir(parents=True)
                    for name in before:
                        (folder / name).write_text("x")
                subprocess.run(["bash", "-e", "-c", step(FLOW, "kept")], cwd=root, check=True)
                self.assertEqual([p.name for p in folder.iterdir()], after)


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
        (self.root / "here/tools").mkdir()
        shutil.copy(ROOT / "tools/strict.py", self.root / "here/tools")

    def ask(self, commit, tested, online=None, status=404, page=None, runs=None):
        """The step with gh and curl that answer so; the commits are named by their place on main. runs: started by hand, and what gh lists of its tests."""
        name = lambda k: self.commits[k]
        if online is not None:
            status, page = 200, json.dumps({"commit": name(online)})
        (self.root / "page").write_text(page or "")
        (self.root / "runs").write_text(json.dumps(runs))
        tools = {"curl": f"[ {status} -lt 100 ] && exit {status}\nwhile [ $# -gt 0 ]; do [ $1 = --output ] && cp {self.root}/page $2; shift; done; printf {status}",
                 "gh": f"""if [ $1 = api ]; then printf '{"\\n".join(map(name, tested))}\\n'; exit; fi
                     while [ $# -gt 0 ]; do case $1 in --commit) commit=$2;; --workflow) flow=$2;; --jq) asked=$2;; --branch) branch=$2;; --limit) limit=$2;; --json) fields=$2;; esac; shift; done
                     [ $commit = {name(commit)} ] && [ $flow = tests.yml ] &&
                     jq --arg branch "$branch" --arg fields "$fields" --argjson limit "${{limit:-20}}" '[.[] | select($branch == "" or .headBranch == $branch)][:$limit]
                         | map(with_entries(select(.key as $k | $fields | split(",") | index($k))))' {self.root}/runs | jq -r "$asked\""""}
        for tool, text in tools.items():
            (self.tools / tool).write_text(f"#!/bin/bash\n{text}\n")
            (self.tools / tool).chmod(0o755)
        out = self.root / "output"
        out.write_text("")
        env = os.environ | WHO | {"COMMIT": name(commit), "TESTED": name(commit) if runs is None else "", "RUNNER_TEMP": str(self.root), "GITHUB_OUTPUT": str(out), "GITHUB_REPOSITORY": "x/y", "PATH": f"{self.tools}:{os.environ['PATH']}"}
        done = subprocess.run(["bash", "-e", "-c", step(SITE, "which")], cwd=self.root / "here", env=env, capture_output=True, text=True)
        self.said = done.stdout
        chosen = out.read_text()
        self.assertRegex(chosen, r"\A(commit=[0-9a-f]{40}\n)?\Z")
        return done.returncode, chosen.strip().removeprefix("commit=")

    def which(self, commit, *more, **given):
        """Is it published? If not, it gives way to another one."""
        status, chosen = self.ask(commit, *more, **given)
        self.assertEqual((status, chosen), (0, "" if "gives way" in self.said else self.commits[commit]), self.said)
        return bool(chosen)

    def refused(self, commit, *more, **given):
        status, chosen = self.ask(commit, *more, **given)
        self.assertEqual((status != 0, chosen), (True, ""), self.said)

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
        for status, page in ((6, None), (28, None), (500, "busy"), (403, "no"), (200, "<html>"), (200, "{}"), (200, '{"commit": 1}'), (200, '{"commit": "main"}'), (200, json.dumps({"commit": "0" * 40}))):     # a newer one may be online
            self.refused(2, tested=[2, 1], status=status, page=page)
            self.assertTrue(self.which(3, tested=[3], status=status, page=page))     # nothing is newer than the newest, so a damaged website is replaced

    def test_a_website_that_says_two_things_is_a_fault(self):
        one, none = json.dumps({"commit": self.commits[1]}), json.dumps({"commit": None})
        self.assertTrue(self.which(2, tested=[2, 1], status=200, page=one))
        for page in (one + "\n" + none, none + "\n" + one, one + "\n" + one, one + "\n{", "", one.replace("{", '{"commit": "' + self.commits[3] + '", '), one.replace("}", ', "files": NaN}')):
            self.refused(2, tested=[2, 1], status=200, page=page)

    def test_a_commit_online_that_main_does_not_have_is_a_fault(self):
        self.git("here", "checkout", "-q", "HEAD^")
        self.commit("on a branch")
        self.commits.append(self.git("here", "rev-parse", "HEAD"))
        self.git("here", "checkout", "-q", self.commits[3])
        self.refused(1, tested=[1], online=4)

    def test_what_is_online_beside_it_stays(self):
        self.git("here", "checkout", "-q", "HEAD^")
        self.commit("beside")
        self.commits.append(self.git("here", "rev-parse", "HEAD"))
        self.git("here", "checkout", "-q", self.commits[3])
        self.git("here", "merge", "-q", "-m", "both", self.commits[4])
        for commit, online in ((3, 4), (4, 3)):
            self.assertFalse(self.which(commit, tested=[commit], online=online))
        self.assertTrue(self.which(4, tested=[4], online=2))

    def test_by_hand_only_a_commit_whose_last_tests_passed(self):
        self.assertRegex(SITE, r"\n +TESTED: \$\{\{ inputs\.commit \|\| github\.event\.workflow_run\.head_sha \}\} ")     # empty by hand, as below
        run = lambda conclusion, hour, number=None, branch="main": {"headBranch": branch, "databaseId": number or hour, "conclusion": conclusion, "updatedAt": f"2026-12-25T{hour:02}:00:00Z"}
        for runs in ([run("success", 1)], [run("success", 2, 9), run("failure", 2, 8)], [run("success", 3), run("failure", 1)], [run("failure", 1), run("success", 3)]):
            self.assertTrue(self.which(3, tested=[], runs=runs))
        for runs in ([run("success", 1, 2)] * 30 + [run("failure", 3, 1)], [run("success", 1, 9), run("failure", 3, 1)], [run("success", 3, 9, "other"), run("failure", 1)],
                     [], [run("failure", 2, 9), run("success", 2, 8)], [run("failure", 1)], [run("", 1)], [run("failure", 3), run("success", 1)], [run("success", 1), run("", 3)]):
            self.refused(3, tested=[3], runs=runs)
            self.assertIn("gh workflow run tests.yml", self.said)
        # A run that is not whole may be the last one, so nobody can say how the last one ended.
        for broken in ({"updatedAt": None}, {"updatedAt": ""}, {"updatedAt": 3}, {"updatedAt": "2026-12-25"}, {"updatedAt": "2026-00-40T99:00:00Z"}, {"updatedAt": "2026-02-30T01:00:00Z"}, {"databaseId": None}, {"databaseId": "2"}, {"conclusion": None}, {"conclusion": True}):
            for runs in ([run("success", 3), run("failure", 1, 2) | broken], [run("failure", 1, 2) | broken, run("success", 3)], [run("success", 3) | broken]):
                self.refused(3, tested=[3], runs=runs)
                self.assertIn("cannot be read", self.said)
        two = [run("failure", 1, 7), run("success", 1, 7)]     # one run that ended in two ways
        for runs in (two, two[::-1], [run("failure", 1, 7), run("success", 3, 7)]):
            self.refused(3, tested=[3], runs=runs)
            self.assertIn("cannot be read", self.said)

    def test_a_commit_that_is_not_on_main_is_a_fault(self):
        self.git("here", "checkout", "-q", "HEAD^")
        self.commit("elsewhere")
        self.commits.append(self.git("here", "rev-parse", "HEAD"))
        self.git("here", "checkout", "-q", self.commits[3])
        self.refused(4, tested=[4])

    def test_both_workflows_may_read_the_runs(self):
        for flow, job in ((SITE, "which"), (FLOW, "site"), (FLOW, "issue")):
            part = re.search(rf"(?ms)^  {job}:\n(.*?)(?=^  \S|\Z)", flow)[1]
            self.assertIn("actions: read", part)


class Proven(unittest.TestCase):
    """The website was read back: the word goes from the step to the one issue, and only when it is true."""
    def test_the_word_is_written_only_after_the_reading_back(self):
        for right in (True, False):
            with tempfile.TemporaryDirectory() as place:
                root = Path(place)
                (root / "a").write_text("a")
                subprocess.run(["tar", "-cf", "artifact.tar", "a"], cwd=root, check=True)
                (root / "tools").mkdir()
                (root / "tools/drift.py").write_text(f"import sys; sys.exit({int(not right)} if sys.argv[1:] == ['--built', 'build/site', '--live-only', '--wait', '900'] else 9)")
                (root / "out").write_text("")
                done = subprocess.run(["bash", "-e", "-c", step(SITE, "back")], cwd=root, env=os.environ | {"GITHUB_OUTPUT": str(root / "out")}, capture_output=True, text=True)
                self.assertEqual((done.returncode, (root / "out").read_text()), (0, "proven=yes\n") if right else (1, ""))

    def test_the_word_reaches_the_issue(self):
        part = lambda flow, job: re.search(rf"(?ms)^  {job}:[^\n]*\n(.*?)(?=^  \S|\Z)", flow)[1]
        self.assertIn("      proven: ${{ steps.back.outputs.proven }}\n", part(SITE, "proven"))
        self.assertIn("        value: ${{ jobs.proven.outputs.proven }}\n", part(SITE, "workflow_call"))
        self.assertIn("uses: ./.github/workflows/pages.yml", part(FLOW, "site"))
        self.assertRegex(part(FLOW, "issue"), r"needs: \[.*\bsite\b.*\]")
        self.assertIn("NEEDS: ${{ toJSON(needs) }}", part(FLOW, "issue"))

    def test_a_red_check_keeps_its_trace_and_publishes_nothing(self):
        build = re.search(r"(?ms)^  build:\n(.*?)(?=^  \S)", SITE)[1]
        check, kept, website = (build.index(words) for words in ("check.mjs build/site --all --every", "      - if: failure()\n        id: traces\n        uses: actions/upload-artifact@v7\n        with:\n          name: traces\n          path: build/trace-*.zip\n", "upload-pages-artifact"))
        self.assertTrue(check < kept < website)
        self.assertIn("run: node --test tests/product.test.mjs && ENGINES=chromium,firefox,webkit node --test tools/common/browser/check.test.mjs\n", build)
        self.assertNotIn("continue-on-error", build)

    def test_a_red_check_stays_red_and_says_what_was_wrong(self):
        """The two steps as they stand, with a node that finds a fault or none."""
        check = re.search(r"(?m)^      - name: Test what will be published\n        shell: bash\n        run: (.*)\n", SITE)[1]     # this shell ends with the first fault of a pipe
        fault = "FAIL webkit /docs/ at 390 dark: 12 pixels too wide"
        for red in (True, False):
            with tempfile.TemporaryDirectory() as place:
                root = Path(place)
                (root / "build").mkdir()
                (root / "node").write_text(f"#!/bin/bash\n[ \"$*\" = 'tools/common/browser/check.mjs build/site --all --every' ] || exit 9\n" + (f"echo '{fault}' >&2\necho '1 faults'\nexit 1\n" if red else "echo 'all right'\n"))
                (root / "node").chmod(0o755)
                env = os.environ | {"PATH": f"{root}:{os.environ['PATH']}", "GITHUB_STEP_SUMMARY": str(root / "summary"), "TRACES": "https://github.com/x/y/actions/runs/1/artifacts/2"}
                done = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", check], cwd=root, env=env, capture_output=True, text=True)
                self.assertEqual((done.returncode, fault in done.stdout), (int(red), red), done.stderr)
                if red:
                    for log in (True, False):     # an earlier step was red, and nothing was checked
                        (root / "build/check.log").unlink() if not log else None
                        (root / "summary").unlink(missing_ok=True)
                        subprocess.run(["bash", "-e", "-c", step(SITE, "summary")], cwd=root, env=env, check=True, capture_output=True)
                        said = (root / "summary").read_text() if (root / "summary").exists() else ""
                        self.assertEqual((fault in said, env["TRACES"] in said, "npx playwright show-trace" in said), (log,) * 3, said)
                    (root / "build/check.log").write_text(fault + "\n")     # a browser that does not start leaves none
                    subprocess.run(["bash", "-e", "-c", step(SITE, "summary")], cwd=root, env=env | {"TRACES": ""}, check=True, capture_output=True)
                    said = (root / "summary").read_text()
                    self.assertEqual((fault in said, "No trace was kept" in said, "show-trace" in said), (True, True, False), said)


class Rows(unittest.TestCase):
    """The real tools/drift.py on a repository with a row of each kind, and answers of the network that stand in files."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name) / "work"
        (self.root / "tools").mkdir(parents=True)
        shutil.copytree(ROOT / "tools/common", self.root / "tools/common", ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        # The program itself, with a network that gives one answer for every address.
        (self.root / "look.py").write_text("import sys\nfrom pathlib import Path\nsys.path.insert(0, 'tools')\nfrom common import drift\ndef get(url, *_, **__):\n    answer = Path('../answer')\n    if not answer.exists():\n        raise drift.Unreachable(url + ': down')\n    return answer.read_bytes()\ndrift.get = get\nsys.exit(drift.main())\n")
        family = json.loads((ROOT / "family.json").read_text())
        family["rows"] = [{"name": "art", "kind": "copy", "owner": "x/y", "folders": {"mine": "art"}}, {"name": "colours", "kind": "values", "owner": "x/y", "source": "p.json", "here": "p.json", "under": "roles"},
                          {"name": "ours", "kind": "made", "here": ["p.json"], "check": ["true"]}, {"name": "website", "kind": "live"}, {"name": "about", "kind": "about"}, {"name": "family", "kind": "family"}]
        built = self.root / "build"
        for path, text in {"family.json": json.dumps(family), "p.json": '{"roles": {"blue": "#00f"}}', "mine/a.svg": "mine", "build/index.html": "page"}.items():
            (self.root / path).parent.mkdir(exist_ok=True)
            (self.root / path).write_text(text)
        (built / shell.MARK).write_text(json.dumps({"files": {"index.html": shell.digest(b"page")}}))
        subprocess.run("git init -q && git add .", shell=True, cwd=self.root, check=True)

    def files(self):
        return {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mode) for p in self.root.rglob("*") if p.is_file()}


class Answers(Rows):
    """One answer for every address."""
    def look(self, answer):
        there = self.root.parent / "answer"
        there.unlink(missing_ok=True) if answer is None else there.write_bytes(answer)
        report = self.root.parent / "report"
        report.unlink(missing_ok=True)
        with subprocess.Popen([sys.executable, "-B", "look.py", "--repair", "--built", "build", "--report", str(report)], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True) as run:
            try:
                said = run.communicate(timeout=60)[0]
            except BaseException:
                os.killpg(run.pid, signal.SIGKILL)     # with everything it started
                raise
        self.assertEqual(run.returncode, int(answer is not None), said)     # 1: the website is not the built one
        return {r["name"]: r["state"] for r in json.loads(report.read_text())}

    def test_an_answer_that_is_no_answer_changes_nothing_here(self):
        files = lambda: {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before, asked = files(), ("art", "colours", "about", "family")
        for answer in (None, b"<!doctype html><p>busy", b"", b'{"members": [{"name": "Impossible OS", "sho', b"[]", b"\xff\xfe"):
            states = self.look(answer)
            self.assertEqual({n: states[n] for n in asked}, dict.fromkeys(asked, "unreachable"), answer)
            self.assertEqual(states["ours"], "in step", answer)     # the others are still looked at
            self.assertEqual(states["website"], "unreachable" if answer is None else "changed", answer)     # what a website serves is an answer: it is not the built page
            self.assertEqual(files(), before, answer)

    def test_whole_json_that_lacks_something(self):
        """GitHub's own answer is then no answer. A file that its owner committed like that is one: a person looks, and nothing is changed here."""
        files = lambda: {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        facts = json.loads((self.root / "family.json").read_text())
        box, before = {"description": "d", "homepage": "h", "topics": ["a"]}, files()
        self.assertEqual(set(facts["about"]), set(box))
        cases = [("about", box | {"topics": wrong}, "unreachable") for wrong in (None, "sounds", [1, 2], ["a", None], {"a": 1})]
        cases += [("about", box | {"homepage": 7}, "unreachable"), ("about", {k: box[k] for k in ("description", "topics")}, "unreachable"), ("about", box, "changed")]
        cases += [("colours", said, "changed") for said in ({}, {"roles": None}, {"roles": {}}, {"roles": {"red": "#f00"}})]
        cases += [("family", {"members": facts["links"][:-1] + [{"name": "Impossible"}]}, "changed")]
        for row, said, state in cases:
            self.assertEqual(self.look(json.dumps(said).encode())[row], state, (row, said))
            told = next(r for r in json.loads((self.root.parent / "report").read_text()) if r["name"] == row)
            self.assertEqual((told["repaired"], bool(told["left"])), ([], True), (row, said))
            self.assertEqual(files(), before, (row, said))

    def test_a_copy_that_cannot_be_written_leaves_the_old_file(self):
        row = {"name": "art", "kind": "copy", "owner": "x/y", "folders": {"mine": "art"}}
        (self.root / "mine/a.svg").chmod(0o755)
        for owner, name in ((Path, "replace"), (os, "fsync")):
            with mock.patch.object(drift, "ROOT", self.root), mock.patch.object(drift, "tree", lambda o: ("c" * 40, {"art/a.svg": (drift.blob(b"new"), False)})), mock.patch.object(drift, "get", lambda url, **_: b"new"), \
                    mock.patch.object(owner, name, side_effect=OSError(28, "No space left on device")), self.assertRaisesRegex(OSError, "No space"):
                drift.copy(row, True)
            self.assertEqual([(p.name, p.read_text(), p.stat().st_mode & 0o777) for p in (self.root / "mine").iterdir()], [("a.svg", "mine", 0o755)])


class Spoiled(Rows):
    """Every address has its own right answer, and one of them is spoiled: so a row is refused for nothing else."""
    TREE, ART, COLOURS, FAMILY, HUB = "https://api.github.com/repos/x/y/git/trees/main?recursive=1", "https://raw.githubusercontent.com/x/y/" + "c" * 40 + "/art/", "https://raw.githubusercontent.com/x/y/main/p.json", \
        f"https://raw.githubusercontent.com/{drift.SDK}/main/site/family.json", "https://api.github.com/repos/"

    def setUp(self):
        super().setUp()
        (self.root / "look.py").write_text("""import json, sys
from pathlib import Path
sys.path.insert(0, 'tools')
from common import drift
def get(url, *_, **__):
    url = url.split('?drift=')[0]
    with open('../asked', 'a') as asked:
        asked.write(url + '\\n')
    answers = json.loads(Path('../answers').read_text())
    if url not in answers:
        raise drift.Unreachable(url + ': down')
    return None if answers[url] is None else answers[url].encode()     # None: 404
drift.get = get
sys.exit(drift.main())
""")
        facts = json.loads((self.root / "family.json").read_text())
        self.box, self.links, home = self.HUB + facts["repository"], facts["links"], facts["about"]["homepage"]
        self.right = {self.TREE: self.listed(("art/a.svg", "mine")), self.COLOURS: '{"roles": {"blue": "#00f"}}', self.FAMILY: json.dumps({"members": self.links}), self.box: json.dumps(facts["about"]),
                      home + "/": "page", f"{home}/{shell.MARK}": (self.root / "build" / shell.MARK).read_text()}
        self.kinds = {"art": self.TREE, "colours": self.COLOURS, "family": self.FAMILY, "about": self.box}
        self.program = "look.py"
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        self.before = self.files()

    def listed(self, *files, **more):
        return json.dumps({"sha": "c" * 40, "truncated": False, "tree": [{"path": path, "mode": "100644", "type": "blob", "sha": drift.blob(text.encode())} | more for path, text in files]})

    def look(self, **spoiled):
        """The report by row, after one address each got another answer. Nothing here may change, whatever it was."""
        answers = self.right | spoiled.pop("more", {}) | {self.kinds[row]: said for row, said in spoiled.items()}
        rows = self.report(answers)
        self.assertEqual(self.files(), self.before, spoiled)
        return rows

    def report(self, answers):
        """The report by row; ... is no answer."""
        there, report = self.root.parent, self.root.parent / "report"
        (there / "answers").write_text(json.dumps({url: said for url, said in answers.items() if said is not Ellipsis}))
        for old in (report, there / "asked"):
            old.unlink(missing_ok=True)
        done = subprocess.run([sys.executable, "-B", self.program, "--repair", "--built", "build", "--report", str(report)], cwd=self.root, capture_output=True, text=True, timeout=60)
        self.assertTrue(report.exists(), done.stderr)
        rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(sorted(r["name"] for r in rows), ["about", "art", "colours", "family", "ours", "website"])
        self.code = done.returncode
        return {r["name"]: r for r in rows}

    def only(self, row, state, **spoiled):
        rows = self.look(**spoiled)
        self.assertEqual({name: r["state"] for name, r in rows.items()}, dict.fromkeys(rows, "in step") | {row: state}, spoiled)
        self.assertEqual(self.code, int(state == "changed"), spoiled)     # 1: a person is needed
        self.assertEqual((rows[row]["repaired"], bool(rows[row]["left"])), ([], True), spoiled)
        return rows[row]

    def test_right_answers_are_in_step(self):
        self.assertEqual(({r["state"] for r in self.look().values()}, self.code), ({"in step"}, 0))

    def test_an_answer_that_says_two_things_is_no_answer(self):
        for row, url in self.kinds.items():
            right = self.right[url]
            name = next(iter(json.loads(right)))
            for said in (f'{{"{name}": null, {right[1:]}', f'{right[:-1]}, "more": [{{"a": 1, "a": 2}}]}}', f'{right[:-1]}, "more": NaN}}', f'{right[:-1]}, "more": [-Infinity]}}'):
                self.only(row, "unreachable", **{row: said})

    def test_of_two_lists_neither_is_taken(self):
        """The second one is right and the first one is not, and the other way round: taken, one of them would change or delete a file here."""
        for row, name, other in (("art", "tree", self.listed(("art/a.svg", "newer"))), ("art", "tree", self.listed(("art/b.svg", "newer"))), ("family", "members", json.dumps({"members": self.links[::-1]}))):
            right, other = (json.dumps(json.loads(said)[name]) for said in (self.right[self.kinds[row]], other))
            head = '"sha": "' + "c" * 40 + '", "truncated": false, ' if row == "art" else ""
            for first, second in ((right, other), (other, right)):
                self.only(row, "unreachable", **{row: f'{{{head}"{name}": {first}, "{name}": {second}}}'}, more={self.ART + "a.svg": "newer", self.ART + "b.svg": "newer"})

    def test_a_name_that_cannot_be_written_breaks_no_report(self):
        """A long name is named by its first 60 characters, and half a pair among them is written as an escape."""
        for name, shown in (("half \ud800", "half \\ud800"), ("n" * 59 + "\ud800 more", "n" * 59 + "\\ud800"), ("n" * 60 + "\ud800", "n" * 60)):
            said = json.dumps({"members": self.links + [self.links[0] | {"name": name}]})
            self.assertEqual(self.only("family", "changed", family=said)["left"], [f"{shown}: its row in the list of Impossible SDK is not whole, or an address is not one"])

    def test_a_list_of_files_that_contradicts_itself_is_not_taken(self):
        more = {self.ART + "a.svg": "newer", self.ART + "a.svg/b": "under it"}
        for said in (self.listed(("art/a.svg", "newer"), ("art/a.svg/b", "under it")), *(self.listed(("art/a.svg", "newer"), type=kind) for kind in ([], ["blob"], {}, None, 1))):
            self.only("art", "unreachable", art=said, more=more)
            self.assertNotIn(self.ART, (self.root.parent / "asked").read_text())

    def test_null_is_no_answer_and_a_file_that_is_gone_is_one(self):
        for row in ("colours", "family", "about"):
            for said in ("null", ...):
                self.only(row, "unreachable", **{row: said})
        self.assertEqual(self.only("colours", "changed", colours=None)["left"], ["its source is gone"])

    def other(self, *lines):
        """The same program, with these lines before it starts."""
        self.program = "other.py"
        (self.root / self.program).write_text((self.root / "look.py").read_text().replace("sys.exit(", "\n".join(lines) + "\nsys.exit("))
        self.before = self.files()

    def test_a_part_of_an_answer_is_none(self):
        """A server of its own, asked by the kit's own get(): whole JSON that says something else than what is here, and only 200 makes it an answer."""
        part, there = {}, self.root.parent

        class Server(BaseHTTPRequestHandler):
            def do_GET(self):
                url = unquote(self.path[1:]).split("?drift=")[0]
                said = json.loads((there / "answers").read_text()).get(url)
                self.send_response(404 if said is None else part.get(url, 200))
                self.send_header("Content-Length", str(len((said or "").encode())))
                self.end_headers()
                self.wfile.write((said or "").encode())

            def log_message(self, *_):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        (self.root / "look.py").write_text(f"""import sys, time, urllib.request
from urllib.parse import quote
sys.path.insert(0, 'tools')
from common import drift
opened = urllib.request.urlopen
urllib.request.urlopen = lambda call, timeout: opened(urllib.request.Request('http://127.0.0.1:{server.server_port}/' + quote(call.full_url, safe=''), method=call.get_method()), timeout=timeout)
time.sleep = lambda seconds: None
sys.exit(drift.main())
""")
        self.before = self.files()
        self.assertEqual(({r["state"] for r in self.look().values()}, self.code), ({"in step"}, 0))     # so the server is right in all but one
        for row, said in (("art", self.listed(("art/b.svg", "newer"))), ("colours", '{"roles": {"blue": "#fff"}}'), ("family", json.dumps({"members": self.links[:-1]})), ("about", json.dumps(json.loads(self.right[self.box]) | {"description": "other"}))):
            more = {self.ART + "b.svg": "newer"}
            for status in (203, 206):
                part.clear()
                part[self.kinds[row]] = status
                self.assertIn(f"answers {status}", self.only(row, "unreachable", **{row: said}, more=more)["left"][0])
            part.clear()
            self.assertEqual(self.report(self.right | more | {self.kinds[row]: said})[row]["state"], "changed", row)
            now = self.files()
            other = {path: now.get(path, [None])[0] for path in now.keys() | self.before.keys() if now.get(path) != self.before.get(path)}
            if row == "family":
                self.assertEqual(json.loads(other["family.json"])["links"], self.links[:-1])
                other = {path: "" for path in other}
            self.assertEqual(other, {"art": {"mine/a.svg": None, "mine/b.svg": b"newer"}, "family": {"family.json": ""}}.get(row, {}), row)
            for path in now.keys() - self.before:
                (self.root / path).unlink()
            for path, was in self.before.items():
                if now.get(path) != was:
                    (self.root / path).write_bytes(was[0])

    def test_a_refused_answer_names_what_was_wrong(self):
        for row, url in self.kinds.items():
            for more, why in (('"n": 1, "n": 2', "the name 'n' stands twice"), ('"half \\ud800": 1, "half \\ud800": 2', "half \\\\ud800' stands twice"), (f'"{"n" * 999}": 1, "{"n" * 999}": 2', "the name '" + "n" * 60 + "' stands"), ('"n": NaN', "NaN"), ('"n": ', "Expecting value")):
                left = self.only(row, "unreachable", **{row: f"{self.right[url][:-1]}, {more}}}"})["left"]
                self.assertIn(why, left[0])
                self.assertLess(len("".join(left)), 400)

    def test_a_repair_that_breaks_off_at_its_second_file_leaves_none(self):
        """The first file is in its place when the second one is refused: the report says nothing was repaired, and the folder says the same."""
        self.other("from pathlib import Path", "put = Path.replace", "def replace(path, to):", "    if Path(to).name == 'b.svg':", "        assert Path('mine/a.svg').read_text() == 'newer'", "        raise OSError(28, 'No space left on device')", "    return put(path, to)", "Path.replace = replace")
        said = self.listed(("art/a.svg", "newer"), ("art/b.svg", "newer"))
        self.assertIn("No space left", self.only("art", "changed", art=said, more={self.ART + "a.svg": "newer", self.ART + "b.svg": "newer"})["left"][0])

    def test_a_path_that_no_system_can_write_is_not_taken(self):
        for path in ("art/" + "n" * 256, "art/" + "d/" * 2500 + "x"):
            self.only("art", "unreachable", art=self.listed(("art/a.svg", "newer"), (path, "newer")), more={self.ART + "a.svg": "newer", self.ART + path[4:]: "newer"})
            self.assertNotIn(self.ART, (self.root.parent / "asked").read_text())

    def test_a_very_deep_list_takes_little_memory(self):
        paths = [f"{n}/" + "d/" * 2000 + "x" for n in range(20)]     # each with folders of its own
        said = self.listed(*((path, "x") for path in paths)).encode()
        with mock.patch.object(drift, "get", lambda url, **_: said):
            tracemalloc.start()
            self.addCleanup(tracemalloc.stop)
            self.assertEqual(sorted(drift.tree("x/y")[1]), sorted(paths))
            self.assertLess(tracemalloc.get_traced_memory()[1], 20 << 20)     # the folders of all paths at once: 80 MB

    def test_a_repair_that_broke_off_goes_on_where_it_stopped(self):
        """On GitHub each look has a fresh checkout, and the cache brings what the one before it had fetched."""
        names, kept, fresh = ("a.svg", "b.svg", "c.svg"), self.root / "build/drift/kept", self.root.parent / "fresh"
        shutil.copytree(self.root, fresh)
        answers = self.right | {self.TREE: self.listed(*((f"art/{name}", f"newer {name}") for name in names))} | {self.ART + name: f"newer {name}" for name in names}
        asked = lambda: [url[len(self.ART):] for url in (self.root.parent / "asked").read_text().split() if url.startswith(self.ART)]
        row = self.report(answers | {self.ART + "c.svg": ...})["art"]
        self.assertEqual((row["state"], row["repaired"], asked()), ("unreachable", [], list(names)))
        self.assertEqual((self.root / "mine/a.svg").read_text(), "mine")
        files = {path.read_text(): path for path in kept.rglob("*") if path.is_file()}
        self.assertEqual(sorted(files), ["newer a.svg", "newer b.svg"])
        files["newer b.svg"].write_text("newer")
        shutil.copytree(kept, fresh / "build/drift/kept")
        self.root = fresh
        row = self.report(answers)["art"]
        self.assertEqual((row["repaired"], row["left"], asked()), ([f"mine/{name}" for name in names], [], ["b.svg", "c.svg"]))
        self.assertEqual([(self.root / "mine" / name).read_text() for name in names], [f"newer {name}" for name in names])
        self.assertFalse((fresh / "build/drift/kept").exists())


if __name__ == "__main__":
    unittest.main()
