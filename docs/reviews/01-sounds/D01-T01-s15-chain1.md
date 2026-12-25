## Plan self-check:

1. Each `Done when:` names a test that runs the program or the step itself. The checkpoint fails when `family.json` is written in place, because `test_a_list_of_members_that_is_not_whole_is_not_taken` lets `Path.replace` fail and compares the file; that is tried by hand as a mutation before the commit.
2. A full disk and a refused replacement leave the old file and no part of the new one; a killed build leaves a whole website; a check that nobody can answer ends with 75; a refused repair ends the job `propose` with 1 before anything is pushed; a refused start by hand ends with 1 and says which tests to start.
3. None left that is known. A repair that `drift.yml` lands has no Tests run of its own, so a start by hand of that commit is refused until Tests was started for it; the sentence says so.
4. `gh run list --workflow --branch --commit --json conclusion,updatedAt` was read in `gh run list --help`; `git diff --cached --raw -z --no-renames` is what `repairs.py` parses at 2f8b515; `os.EX_TEMPFAIL` is 75 in `tools/common/drift.py` of that commit.
5. All named paths exist today or are made by step 1 (`tools/common/repairs.py`, `tools/common/browser/check.test.mjs`). `test_the_row_of_family_json` stands in `tests/test_release.py` and expects "in step" for a silent GitHub today.
6. Nobody outside imports these tools. `family.json` keeps its form. A `build/site` of an older build is recognised by its own list, and one that was changed is refused with a sentence.
7. The kit's tests give 24 broken answers: HTML, a list, an empty one, no UTF-8, deep nesting, a cut list, wrong paths, wrong digests and modes, duplicates.
8. One run writes at a time: the workflow group `drift` and `pages` queue on GitHub. Two builds into one folder change places in one step of the system, so neither leaves half a website.
9. `tools/release.py` runs on Linux only for `--newest`; `os.EX_TEMPFAIL` does not exist on Windows, where `tests.test_sounds` and `tests.test_linux` run and do not load it, so the number is written as the module constant of the kit's contract and not read at import.
10. A link of the owner, a link in the place of a copy and a folder that is a link are refused by the kit, each with its test; `repairs.py` refuses a mode other than a plain file.
11. Each item has one action, a path in backticks, `Done when:` and a cheaper substitute.
12. See 2; the next look in six hours is the retry of an unreachable row, and the fourth silent look in a row opens the issue.
13. The line covers Linux and Python, one writer, kills and full disks, and answers from outside. Links and special files of other repositories are input from outside.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:25:48Z
- Candidate: b7784a5d2e953f324f0724034df46db8dac56ae2
- Effort: medium
- Lenses: plan
- Lines: 30
- Digest: f80010c6171db1aa

1. **P1.** The repair validator accepts a replacement of itself. §15 line 544 requires refusal, but the pinned kit permits it. **Path:** A scheduled repair receives a changed `tools/common/repairs.py` from Impossible Icons. **Evidence:** ran `python3 -B` against the pinned `repairs.refused()` with the candidate's `family.json` and a staged modification of that path. It returned `[]`, meaning accepted. `family.json:220-225` permits the entire folder, and Icons `tools/common/repairs.py:19-44` has no exception for the validator. Require an explicit refusal in the trusted proposal step or an updated owner revision, with an otherwise valid patch that changes only the validator.

2. **P1.** A malformed release can erase the last known release. §15 line 543 changes the exit code without completing input validation. **Path:** GitHub returns a release with valid Boolean flags and an array for `tag_name`. **Evidence:** ran `PYTHONPATH=tools python3 -B` with `drift.get` returning `[{"draft":false,"prerelease":false,"tag_name":[]}]`. `release.newest("x/y")` returned `{}`. `tools/release.py:257-263,276-283` treats that as no public release and permits overwriting `release.json`. Require validated release fields before selection, exit 75 on malformed entries, and regression tests starting with a populated release.

3. **P1.** The initial adoption runs the old repair machinery against moving sources. §15 line 535 does not establish a reproducible or safe import. **Path:** The operator runs the prescribed repair after Icons advances, or while another managed source differs locally. **Evidence:** traced `tools/common/drift.py:68-73,76-94,109-118,239-242`. The current implementation reads `main`, repairs every eligible row and removes unrecognized files in managed folders. Require a scoped import from the exact owner commit, preservation of unrelated local files, and verification of contents and executable modes. The named script also has Git mode `100644`, so specify `python3 tools/drift.py` where invoking it.

4. **P1.** The pinned kit does not consistently classify malformed external answers as unreachable. §15 line 540 cannot establish its promised behaviour merely by copying that revision. **Path:** A source returns a valid JSON object missing its values, an incomplete family member, or incorrectly typed repository topics. **Evidence:** traced Icons `tools/common/drift.py:202-207,266-269,279-286,317-338`. These paths produce `changed` or an exception classified as `changed`. Require explicit validation and tests for each supported response shape, distinguishing a genuine difference from an answer that cannot establish one. Obtain the corresponding owner revision before requiring exact kit equality.

5. **P2.** The five-row integration test omits the live row. §15 line 540 specifies `--repair --report` without a built website. **Path:** The developer runs the prescribed test against the repository copy. **Evidence:** traced Icons `tools/common/drift.py:230-235,346-363`. The row selector excludes `live` without `--built`, and the live comparison requires a valid inventory. Supply a real built fixture, a report destination, controlled external responses and an explicit assertion that all six expected rows ran. Exercise unreachable transport separately from a reachable website serving different bytes.

6. **P2.** The release test conflates an empty release list with a broken answer. §15 line 543 calls for five broken answers without specifying them. **Path:** The existing test is updated using its current five non-null responses. **Evidence:** traced `tests/test_release.py:443-458` and `tools/release.py:250-264`. One response is `[]`, a valid answer before the first public release. Specify five genuinely malformed responses, retain the valid empty case, and exercise both the initial check and a failed renewal after a successful initial lookup.

7. **P1.** The publication decision lacks a refusal path for unreliable freshness evidence. §15 line 546 covers test outcomes but leaves malformed, incomplete and unavailable evidence unspecified. **Path:** A manual publication or rerun receives an invalid live marker, an HTTP error, or incomplete test history. **Evidence:** traced `.github/workflows/pages.yml:48-62` and `tests/test_drift.py:79-112`. The selector discards invalid marker JSON, treats curl exit 22 as absence and queries only successful runs. Require validated commit identities, distinction between confirmed absence and failed lookup, and the latest applicable test result for the exact commit. Test malformed answers, reruns, successful manual tests and refusal without a publication output.

8. **P2.** The publication proof can pass without observing the issue lifecycle. §15 line 545 permits a wiring inspection alone. **Path:** Deployment is skipped, readback fails, or a later successful publication resolves an existing website issue. **Evidence:** traced `.github/workflows/drift.yml:134-166` and Icons `tools/common/issue.py:48-57,71-80`. The consumer requires the exact value `needs.site.outputs.proven == "yes"`. Exercise the reusable workflow output contract through the issue consumer, proving that failed and skipped readbacks retain the issue and successful readback permits closure. Verify the history lookup permission with repeated unreachable reports.

9. **P2.** A green browser run cannot demonstrate failure-trace retention. §15 lines 547 and 551 accept success without exercising artifact upload. **Path:** A real browser check fails and the workflow stops before uploading its diagnostic archive. **Evidence:** traced `.github/workflows/pages.yml:83-93` and Icons `tools/common/browser/check.mjs:42-51`. Trace creation and GitHub artifact retention are separate operations. Require a controlled failed check, successful download and inspection of its trace, a failed job result, and confirmation that deployment did not run. Explicitly configure all three engines for `check.test.mjs`, whose default is Chromium.

10. **P2.** The concurrent-context test can pass while other fault paths still report the wrong page. §15 line 548 names one planted fault. **Path:** Two product checks run concurrently and the first raises a page error or throws during its work. **Evidence:** traced `tools/browser/product.mjs:36-54` and Icons `tools/common/browser/check.mjs:42-44,97`. Explicit assertions, page errors and caught exceptions use different reporting paths. Exercise all three through the actual product module with distinguishable pages and verify both the reported location and retained trace.

11. **P2.** The whole-file proof does not specify failures at each actual writer. §15 lines 539 and 551 allow generic helper coverage and require a mutation check only for `family.json`. **Path:** A later change bypasses atomic replacement in the README or copied-file writer, or a disk fills during writing. **Evidence:** traced Icons `tools/common/test_common.py:153-166,189-201,389-405` and `tools/common/drift.py:191-198,296`. Require failure injection through each real writer, checking original bytes, permissions, temporary-file cleanup after handled failures and successful recovery after termination. Demonstrate that bypassing replacement in each writer fails its test.

12. **P2.** The outstanding owner findings can be closed by documentation alone. §15 line 542 accepts an explanation for unrepaired behaviour without assigning its completion. **Path:** An owner repair remains incomplete when the kit is adopted. **Evidence:** traced `docs/reviews/01-sounds/first-version.md:244-251,615` and §15 lines 535-542. Require a disposition and executable regression for every accepted finding, including ownership refusal, interrupted-copy recovery and persistent unreachable sources. Assign any genuinely deferred behaviour to a named section.

13. **P3.** The browser diagnostics lack a direct recovery route. §15 lines 547-548 should benchmark against Playwright Trace Viewer with GitHub Actions artifacts. Add a failure summary naming the browser, page, failed check, downloadable trace and exact replay command, so the operator can investigate without searching the job log.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

### What was done with the plan review

- Gap 1: the item said it wrongly and is corrected. The kit is a row that a machine repairs, by decision of the operator (`first-version.md`, finding 1); what judges a repair is the program of the commit it started from.
- Gap 2: true, a release with a list as `tag_name` would have emptied `release.json`. In the item of `tools/release.py`.
- Gap 3: the kit is taken at the exact commit, and compared by mode, digest and path.
- Gap 4: true, measured with the kit at 2f8b515. The item stays as it is, the section stays open, and Impossible Icons is asked.
- Gap 5: the test has a built folder and the row `live`.
- Gap 6: the broken answers are named, and the empty list is its own case.
- Gap 7: an item of its own. The newest commit of `main` needs no answer of the website, so a damaged one is replaced and never blocks its own repair.
- Gap 8: the step is run with a reading back that fails and one that passes; `test_the_one_issue` of the kit has the consumer, with the same word.
- Gap 9: not taken as a live run. The trace of a failed check is proven in three browsers by `check.test.mjs`; a red Site run on `main` made on purpose would only prove GitHub's own upload step.
- Gap 10: three ways to tell a fault, each with its context.
- Gap 11: the three writers are named, and each is tried with a write in place.
- Gap 12: what is not repaired is asked again or has a section.
- Gap 13: not taken. The log names the browser, the page, the fault and the command that opens the trace.

## The findings that went to Impossible Icons

The numbers are those of `first-version.md`; the commits are of Impossible Icons, and the tests run here in `tests.test_site` or, for the browser, in the Site run.

| Finding | Commit | Test |
| --- | --- | --- |
| 2, killed between two renames | ac6d959 | `test_a_build_that_is_killed_leaves_a_whole_website` |
| 3, a folder with some `site.json` | ac6d959 | `test_a_folder_of_somebody_else_is_never_replaced` |
| 5, an issue closed without proof | ac6d959 | `test_an_issue_stays_while_nobody_can_say`, `test_the_one_issue` |
| 6, a left download in the list | ac6d959, b5d0585 | `test_a_copy_that_breaks_off_is_whole_after_the_next_look` |
| 7, a source that never answers | ac6d959 | `test_the_one_issue` (four looks in a row) |
| 27, the title of a page | ac6d959 | `test_every_page_has_a_title_a_description_and_one_heading` |
| 29, a lookup thrown away | ac6d959 | gone from `setUpClass`; every test of `Site` uses it |
| 10, a member without a website | ac2541c | `test_the_family_in_the_readme_is_who_has_a_website` |
| 18, four pages at a time | ac6d959 | "a right website passes, two pages at a time" in `check.test.mjs` |
| Request bc03b7, "nobody can say" | ac6d959, b5d0585 | `test_a_check_may_say_that_nobody_can_say` |

Not whole yet, and asked of Impossible Icons: an answer that is right JSON and incomplete. Measured at 2f8b515 with the real `look()`: `about` with `topics` null, a text, numbers or objects says "changed" (a mix of kinds breaks the look off with a TypeError), `values` with `{}` or `{"roles": null}` says "its source is gone", and `family` with one member cut short says "changed". No local file is changed in any of them.
