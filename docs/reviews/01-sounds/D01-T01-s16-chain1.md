## Plan self-check:

1. Each `Done when:` runs the real `tools/drift.py --repair --report <file>` on a repository of its own and compares every file; each test is run once with `tools/common/drift.py` of 3e10919, where it has to fail.
2. An unreachable row writes nothing, ends with 0 and is looked at again in six hours; the fourth silent look in a row opens the one issue. A member that is not whole is "changed", is left to a person and changes nothing here.
3. The kit is a copy, so nothing here is written by hand into `tools/common/`. None else is known.
4. `--repair`, `--report` and the states "unreachable" and "changed" are read in `tools/common/drift.py` at 34c5347; `object_pairs_hook` and `parse_constant` are of `json.loads` in Python 3.13.
5. `tests/test_drift.py` holds the class `Answers` with a row of each kind, a network that gives one answer and a report; the new tests use it. 34c5347 is on `main` of Impossible Icons and is the last commit there that changes `tools/common/`.
6. `family.json` and the report keep their form. An answer that was right before is right still: the drift check of this repository is run on the real network with the new kit.
7. A name that stands twice, NaN, Infinity, `null`, a type that is a list or an object, a file under a file and half a pair of surrogates are each given to the program.
8. One run writes at a time, as in §15; `drift.yml` queues.
9. Linux only, as the threat model says; the kit's files that Windows and the Mac load (`tools/common/shell.py`) do not change.
10. Links of the owner and links in the place of a copy are refused as before, with the kit's own tests in `tests/test_site.py`.
11. Each item has one action, a path in backticks, `Done when:` and a cheaper substitute.
12. See 2; a list of files that contradicts itself is refused before the first download, so there is no half repair to take back.
13. The line names Linux and Python, one writer, kills, and answers that are cut off, malformed, ambiguous or missing.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T17:41:49Z
- Candidate: 3d087089db5cef8431696bee7e945c38c2c94e55
- Effort: medium
- Lenses: plan
- Lines: 11
- Digest: 329871fa57f8e0d8

1. **P2.** The threat model drops disk failure guarantees. Path: A WSL or GitHub runner exhausts its disk or refuses a replacement during repair or report writing. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:531,550,577`. Section 15 expressly covers both failures, while §16 replaces the kit responsible for those writes and covers only termination. Retain the earlier guarantees and require the existing failure tests to pass against the adopted kit.
2. **P2.** The ambiguous JSON test can pass without exercising every parser. Path: GitHub or a family repository returns an otherwise valid answer containing duplicate keys or a nonstandard numeric constant. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:584,590` and `tests/test_drift.py:323-326,334-346`. The existing fixture supplies one response to every address. An unrelated schema rejection can therefore satisfy several assertions. Require otherwise valid, row-specific responses for both defects, including nested duplicates, and matching valid controls. Verify each defective case independently against the old kit.
3. **P2.** The surrogate test permits losing the affected row. Path: The SDK supplies a member name containing an unpaired surrogate. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:585`, `tools/common/issue.py:48-58` and Impossible Icons `34c5347:tools/common/drift.py:385-405,426-428`. Checking every other row permits dropping the family result or recording a successful repair. Require the family row exactly once, `changed`, an escaped diagnostic in `left`, no repairs, unchanged `family.json` and the expected results for every unaffected row.
4. **P2.** The contradictory-tree test can pass before reaching the partial-write defect. Path: GitHub lists both a file and its descendant during a copy repair. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:586,590`, `tests/test_drift.py:323-326` and `tools/common/drift.py:202-210`. Returning the tree JSON for blob requests causes digest rejection before any write. Supply matching blob responses and an earlier writable file, demonstrate the old partial repair independently, then require the new kit to refuse the tree before fetching blobs. Exercise the non-string type separately.
5. **P2.** The missing-file test lacks a genuine absence fixture. Path: An owner removes a values file and GitHub responds with HTTP 404 or 410. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:587`, `tests/test_drift.py:323,334-346` and `tools/common/drift.py:94-101,231-235`. The current fixture raises `Unreachable` for an absent answer. The actual transport returns `None` for a missing file. Add distinct fixtures for absence, transport failure and literal JSON `null`. Assert the missing-source diagnostic, empty repairs and unchanged files.
6. **P3.** Rejection diagnostics leave unnecessary investigation work. Path: An operator investigates an ambiguous upstream response. Evidence: traced `todo/01-sounds/TODO-01-sounds.md:584` and Impossible Icons `34c5347:tools/common/drift.py:104-126`. The parser discards the specific rejection reason. Renovate is the strongest comparable automated repository maintenance product. To improve recovery within this CLI, require the owner kit to preserve a bounded diagnostic identifying the source and offending key or numeric constant, with a report read-back test.

LENS plan: findings  
HIGHEST: P2  
PLAN: gaps  
OVERALL: needs-attention
