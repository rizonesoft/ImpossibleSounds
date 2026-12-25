## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:37:52Z
- Candidate: 81cdba23d5161eaf087b42055c60a2b319950801
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 40
- Digest: 8dfaf544b5314375

## adversarial: needs-attention

1. **P1.** An invalid live commit permits an older publication. `.github/workflows/pages.yml:67-76` validates the SHA's shape but treats a failed ancestry lookup as evidence that the live commit is not newer.
   - Path: A rerun of an older publication receives a damaged `site.json` containing a syntactically valid but nonexistent commit.
   - Evidence: ran the extracted `which` step with `bash -e`, an older candidate, no newer successful test run and a live commit of 40 zeroes. It exited 0 and emitted `commit=c1cf94d5850af2d30f46f95c305bbb40da0ca2af`. The underlying `git merge-base` exited 128. Refuse unresolved commits and distinguish ancestry-check errors from a negative result.

2. **P2.** A deeply nested release response escapes the unreachable contract. `tools/release.py:256-266` omits `RecursionError` from the JSON decoding exceptions.
   - Path: The external release endpoint returns excessively nested JSON within the kit's response-size limit.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with `release.drift.get` returning `b'[' * 100000 + b']' * 100000`. `release.renew(release.ROOT, False)` raised `RecursionError`. The resulting exit 1 sends `tools/common/drift.py:212-220` down the repair path instead of reporting unreachable.

## integration: needs-attention

3. **P2.** Browser setup failures lose their originating context. `tools/browser/product.mjs:47-59` creates the page and installs its initialization script outside the exception handler. A failure also skips the context close.
   - Path: Playwright rejects `newPage()` or `addInitScript()` while a second product check is running.
   - Evidence: ran `node --input-type=module` against the product module with the first context rejecting `newPage()` and the second awaiting setup. Observed `page setup 1 { n: 2, reports: [], closed: [] }`. The exception reaches `tools/common/browser/check.mjs:98-99`, whose fallback selects the last open context. Report setup failures through the originating context and close it in `finally`.

## source-defect: approve

## consistency: needs-attention

4. **P3.** The integration harness violates the repository's child-process teardown rule. `tests/test_drift.py:268` uses `subprocess.run(timeout=60)` for a program that starts further processes through `tools/common/drift.py:211`. Reproduce by delaying a child beyond the timeout. Python terminates the direct process without guaranteeing termination of its descendants. The global `AGENTS.md` section 11 explicitly requires process-group teardown on Linux.

## quality: needs-attention

5. **P2.** The malformed-answer integration test can inspect a previous invocation's report. `tests/test_drift.py:265-279` reuses the report filename and ignores the subprocess exit status.
   - Path: A regression crashes the drift command before it writes a report for one of the consecutive malformed responses.
   - Evidence: traced `tests/test_drift.py:268-269,274-278`. After the HTML response, the empty response and subsequent malformed responses expect identical states. A crash on the empty response leaves the HTML report available and every assertion can pass. Require a fresh report and assert the expected process exit status for each invocation.

6. **P3.** The browser regression test tolerates missing fault reports. `tests/product.test.mjs:32-36` requires only more than half the contexts to report each fault type. Suppressing reports from a minority of contexts still passes. Track the contexts expected to produce each injected fault and compare their identities with the reports received.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 1

All six findings are true. 1: `git cat-file` refuses a commit that `main` does not have, before any comparison. 2: `RecursionError` is a broken answer. 3: opening and preparing a page is inside the part, which tells the fault with its context and closes it. 4: the program of the test has a process group that ends with it. 5: each look has a new report, and its exit code is held. 6: every context has to tell its faults. Taken back one at a time, 1, 2 and 3 make their tests fail.

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:43:18Z
- Candidate: 7845be923cd9631fbf0660404a8ef961ad3bed41
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: 3122424db2e7266a

## adversarial: needs-attention

1. **P1.** An empty release tag still erases the last known release. `tools/release.py:257-263,276-282` accepts an empty string as a valid tag, discards the entry during version selection and writes `{}`.
   - **Path:** GitHub returns `[{"draft":false,"prerelease":false,"tag_name":""}]` during scheduled drift repair with a populated `release.json`.
   - **Evidence:** ran `PYTHONPATH=tools python3 -B` with the response above, a mocked existing version and a mocked `whole.write`. `renew(ROOT, True)` returned `0` and called `whole.write` with `'{}\n'`. Reject empty tag names before version selection and return 75.

2. **P1.** The live commit check accepts commits outside `main`. `.github/workflows/pages.yml:69-77` checks object existence but never establishes that the live commit belongs to the publication history. An unrelated commit passes the existence check and fails the descendant comparison, allowing publication.
   - **Path:** An older Site run receives a damaged live marker naming a commit from the repository's repair branch, with no newer successful push run in the queried history.
   - **Evidence:** ran `git cat-file -e 'origin/drift-repair^{commit}'`, which succeeded. Both `git merge-base --is-ancestor origin/drift-repair HEAD` and `git merge-base --is-ancestor e71788a origin/drift-repair` returned 1. The selector therefore emits the older candidate. Require the live commit to be an ancestor of the fetched `main` and distinguish comparison errors from negative results.

## integration: needs-attention

3. **P2.** Browser context teardown failures are attributed to another check. `tools/browser/product.mjs:47-48,910` lets a rejected `context.close()` escape the part and reject the concurrent worker group.
   - **Path:** Playwright fails while saving a trace during context closure, for example when the runner runs out of disk space, while another part remains active.
   - **Evidence:** traced `tools/common/browser/check.mjs:35-37,42-44,98-102`. The wrapper removes the originating context before awaiting `tracing.stop()`. Its rejection reaches the outer handler without a context, which selects the remaining page and its trace. Handle teardown errors within the originating part and preserve its identity.

## source-defect: needs-attention

4. **P2.** The manual publication selector cannot reliably identify the latest test when timestamps tie. `.github/workflows/pages.yml:57-58` orders solely by `updatedAt`, although the section requires the last tests to have passed.
   - **Path:** Two test runs for the same commit receive updates within the same second, with the newer failed run listed before an older successful run.
   - **Evidence:** ran `jq -r 'sort_by(.updatedAt) | last | .conclusion'` against a failure followed by a success with identical timestamps. It returned `success`. Include a deterministic run-order field and refuse ambiguous evidence.

## consistency: approve

## quality: needs-attention

5. **P2.** Publication refusal tests accept the wrong failure. `tests/test_drift.py:166-169,187-190,197-200` wraps the entire helper in `assertRaises(AssertionError)`. The helper raises that same exception when a failed command incorrectly writes a publication output.
   - **Path:** A workflow regression writes `commit=...` before rejecting an unavailable website or failed manual test.
   - **Evidence:** traced `tests/test_drift.py:166-168`. The empty-output assertion fails first, satisfying the enclosing `assertRaises`. The test consequently accepts the publication output it is supposed to forbid. Return the exit status and output separately and assert both directly.

6. **P3.** The explicit browser-fault test permits missing reports. `tests/product.test.mjs:52-57` requires only one `seen by` message and validates the identities of messages received. Suppress all but one matching report and the test can still pass. Compare the reporting contexts against the complete set expected to encounter that fault.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 2

All six findings are true. 1 and 2 come from classes that round 1 had patched by case, so the class is closed now: no answer empties a `release.json` that names a release, and what is online has to be a commit of `main` or it is a fault. 3: a context that cannot be closed is told by its own part. 4: the number of the run decides between two of the same second. 5: a refusal is asked for its status and its empty output apart. 6: every part has to tell a fault in its own context. A damaged `release.json` is still written anew, with a test.

## Round 3: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:51:39Z
- Candidate: eaa34e477dd7e0abe436eb3fa3b023947b7e8077
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Skipped: astra (exited 1)
- Skipped: fallback (exited 1)
- Lines: 1
- Digest: 0555d87060386853

No reviewer returned a review. This round is not an approval.

## Round 4: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:53:45Z
- Candidate: eaa34e477dd7e0abe436eb3fa3b023947b7e8077
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Skipped: astra (exited 1)
- Skipped: fallback (exited 1)
- Lines: 1
- Digest: 0555d87060386853

No reviewer returned a review. This round is not an approval.

## Round 5: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T04:57:37Z
- Candidate: eaa34e477dd7e0abe436eb3fa3b023947b7e8077
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: 43090e1e47ae1cfa

## adversarial: needs-attention

1. **P1.** An incomplete release list can downgrade the published release. `tools/release.py:282-295` protects against an empty result but accepts an older nonempty result.
   - Path: Scheduled drift repair receives a valid but incomplete GitHub response containing `v1.0.0` while `release.json` records `2.0.0`.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with mocked `known_of`, `drift.get` and `whole.write`. `renew(ROOT, True)` returned `0` and requested a write of version `1.0.0`. Refuse a regression in the known public version and return 75.

2. **P2.** Repeated full release pages exhaust the drift job. `tools/release.py:252-260` continues indefinitely whenever the response contains exactly 100 entries and retains every qualifying entry.
   - Path: The external endpoint repeatedly returns the same full page despite the increasing page parameter.
   - Evidence: traced `tools/release.py:254-260`. Each iteration appends the same releases and leaves `more` true. No duplicate-page or progress check terminates the loop. The workflow eventually reaches its timeout without completing the drift report.

## integration: needs-attention

3. **P2.** Context teardown failures still select another page and trace. `tools/browser/product.mjs:48` supplies the correct context after closure fails, but the kit has already removed that context from its lookup.
   - Path: Playwright rejects context closure while another product check remains open.
   - Evidence: ran `node --input-type=module` with the candidate's `watched()` implementation and two mock contexts. Rejecting closure of `/first` produced `FAIL first: close failed on /second at 1280 light`. `tools/common/browser/check.mjs:36,42-44` also selects the remaining context's trace. The owner needs to retain the originating context's diagnostic information through teardown.

## source-defect: needs-attention

4. **P2.** Release field validation covers only the winning publication date. `tools/release.py:257-265` accepts a malformed `published_at` on another qualifying public release, contrary to `todo/01-sounds/TODO-01-sounds.md:543`.
   - Path: GitHub returns a valid `v1.0.0` alongside `v0.9.0` whose `published_at` is a list.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with that mocked response. `newest('x/y')` returned version `1.0.0` without raising `Unreachable`. Validate each qualifying public release before selecting the highest version.

## consistency: approve

## quality: needs-attention

5. **P2.** The teardown regression test misses the actual consumer failure. `tests/product.test.mjs:30,60-63` records the supplied context ID directly, bypassing the kit's context lookup and trace selection.
   - Path: The teardown failure in finding 3 occurs with two concurrent product checks.
   - Evidence: ran `node tests/product.test.mjs`. All four tests passed, while the same candidate's `watched()` implementation attributed the failed closure to `/second`. Exercise the actual diagnostic consumer in the regression test.

6. **P3.** The publication selector tests accept an output missing its key. `tests/test_drift.py:166` uses `removeprefix("commit=")` without requiring that prefix. Reproduce by replacing the successful output with the bare SHA. The helper still returns the expected SHA, although GitHub Actions would receive no valid `commit` output.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 5

Rounds 3 and 4 are no reviews: Codex could not start on the busy computer, because a server that it requires had ten seconds to answer. All six findings of round 5 are true.

1, 2 and 4 are the third time that a release answer was believed too soon, so the reading is made anew: every entry is judged whole before one is chosen, the same page twice or a list without an end is no answer, and a version that was public never goes back to an older one or to none. 3 and 5 are in the kit's own `watched()` and are asked of Impossible Icons (1798174732049440-4ad4f6); `tools/browser/product.mjs` gives the right context. 6: the output has to be the whole line.

## Round 6: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:03:43Z
- Candidate: 194293556a8732ebfd524902dd54d67f1b94fb36
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 38
- Digest: ac3574adafd075da

## adversarial: needs-attention

1. **P1.** Conflicting release records can overwrite the published date. `tools/release.py:268,277-278` selects the first occurrence of the highest version without checking whether other occurrences contradict it.
   - Path: Scheduled drift repair receives an inconsistent external response containing two `v1.3.1` releases with different publication dates.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with mocked `drift.get` and `whole.write`. Given dates `2025-11-25` and `2026-12-25`, `renew(ROOT, True)` returned 0 and requested a write of `2025-11-25`, replacing the recorded `2026-12-25`. Reversing the entries changed the result. Reject contradictory publication records with exit 75.

## integration: needs-attention

2. **P2.** Publication of an older tested commit requires tests absent from that commit. `.github/workflows/pages.yml:85-88,103` checks out the selected revision and unconditionally runs both newly introduced browser test files.
   - Path: A successful Tests run for a pre-adoption commit triggers Site after the kit adoption reaches `main`, while the newer commit has yet to pass its tests.
   - Evidence: ran `git cat-file -e e71788a:tests/product.test.mjs` and `git cat-file -e e71788a:tools/common/browser/check.test.mjs`. Both failed because the files are absent. The selector permits this revision, but the build cannot publish it.

3. **P2.** Browser context creation failures still escape the concurrent worker group. `tools/browser/product.mjs:47-48,910` awaits `newContext()` outside the part's error handling.
   - Path: Playwright rejects context creation or trace initialization while another product check is running.
   - Evidence: ran `node --input-type=module` with the first `newContext()` rejecting and the second awaiting page setup. Observed `cannot start 2 [] []`, with no part-specific report and no completed closure. The rejection reaches `tools/common/browser/check.mjs:98-102`, which can attribute it to the other active page and begin teardown while that worker remains active.

## source-defect: needs-attention

4. **P2.** Malformed publication timestamps are accepted as valid release records. `tools/release.py:256` relies on `strptime`, which accepts unpadded date and time components. This falls short of the malformed external answer requirement in `todo/01-sounds/TODO-01-sounds.md:528,543`.
   - Path: The external release endpoint returns `published_at` containing `2026-1-2T1:2:3Z` for the current release.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with that response and mocked `whole.write`. `renew(ROOT, True)` returned 0 and requested a write of `2026-01-02`. Require the complete timestamp representation before parsing its calendar values.

## consistency: approve

## quality: needs-attention

5. **P3.** The release integration test can reuse a previous report. `tests/test_release.py:458-460` reads the same report across invocations without removing it first. Reproduce by making the drift command exit 0 before writing its report on the second consecutive malformed response. The previous `unreachable` result satisfies the assertions. `tests/test_drift.py:281-282` already removes the previous report for this reason.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 6

1: one version with two dates is no answer; the same entry twice is one, because the pages move while they are read. 3: a part whose page never comes says so, and the others go on. 4: the whole form of a date is asked for. 5: each look has a new report. Not taken: 2. Every commit from before the kit has its tests behind it and is published already, and a run of one that is started again gives way to the newer one that is online, so it never comes to those steps.

## Round 7: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:11:08Z
- Candidate: 0f716dba2baaac784101e7c96a387802138155ee
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Skipped: astra (exited 1)
- Skipped: fallback (exited 1)
- Lines: 1
- Digest: 0555d87060386853

No reviewer returned a review. This round is not an approval.

## Round 8: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:19:10Z
- Candidate: 0f716dba2baaac784101e7c96a387802138155ee
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 34
- Digest: bb33b17a41ee4d7d

## adversarial: needs-attention

1. **P1.** A malformed live manifest can authorize an older publication. `.github/workflows/pages.yml:67` accepts a stream of JSON documents when only one supplies a valid commit. The remaining documents can contradict or invalidate that answer.

   Path: An older publication checks a damaged or malformed external `site.json` before deciding whether to replace the live website.

   Evidence: ran `printf '{"commit":"%s"}\n{"commit":null}\n' "$(git rev-parse HEAD~2)" | jq -er '.commit | strings | select(test("^[0-9a-f]{40}$"))'`. The command returned `194293556a8732ebfd524902dd54d67f1b94fb36` and exited 0. Reversing the documents also succeeded. Require exactly one JSON document before accepting its commit.

## integration: needs-attention

2. **P2.** A failed release verification can produce an inconsistent repair patch. `tools/release.py:303-310` writes the new release before the kit performs its second check. If that check returns 75, the kit reports no repaired files despite the completed write.

   Path: GitHub answers the initial release check and repair, then becomes unreachable during verification. The subsequent README repair reads the updated `release.json`, while the workflow stages only reported repairs.

   Evidence: ran `python3 -B` with `drift.look()` on the repository's release row and mocked subprocess results of 1, 0 and 75. It returned `state: unreachable` and `repaired: []`. Traced the subsequent README read at `tools/readme.py:15` and selective staging at `.github/workflows/drift.yml:49-51`. The resulting patch can contain a README that names a release absent from its accompanying `release.json`. This needs coordination with the kit owner.

## source-defect: approve

## consistency: approve

## quality: needs-attention

3. **P3.** The browser failure tests do not establish that every remaining part runs. `tests/product.test.mjs:32-33,61-72` derives the expected contexts from the contexts actually created. Reproduce by terminating the worker queue after several successful creations and two refused creations. The observed context counts and error identities can still satisfy the assertions despite omitted parts. Compare the attempted parts against a complete baseline.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 8

Round 7 is no review, for the reason of rounds 3 and 4. All three findings of round 8 are true. 1: `site.json` has to be one document. 2 is in the kit's `made()`, needs GitHub to fall silent between two calls of one row, and is repaired by the next look: asked of Impossible Icons (1798176011206526-0dfbd2). 3: every test of a fault has to see as many parts as there are without one.

## Round 9: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:25:24Z
- Candidate: fe6a80787ef1d6b85b71935f4dde7ba7667091a9
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 44
- Digest: 80d374adc3186465

## adversarial: needs-attention

1. **P1.** Contradictory commit fields can authorize an older publication. `.github/workflows/pages.yml:67` requires one JSON document but accepts duplicate `commit` keys within that document. The last value wins.

   Path: An older publication receives a malformed external `site.json` naming both the current deployment and an older ancestor.

   Evidence: ran `printf '{"commit":"%s","commit":"%s"}' "$(git rev-parse HEAD)" "$(git rev-parse HEAD~2)" | jq -ers 'select(length == 1) | .[0].commit | strings | select(test("^[0-9a-f]{40}$"))'`. It returned `d04dd588ff2b27f60e64e8767ddc566766eb3b4d` successfully. With no newer successful push in the returned history, lines 69-77 authorize publication of `HEAD~1`.

2. **P1.** Conflicting publication dates inside one release bypass the contradiction check. `tools/release.py:267` discards duplicate JSON keys before line 275 checks for conflicting dates.

   Path: GitHub's external release response contains two `published_at` fields for the same release. Drift can replace the known publication date with the contradictory value.

   Evidence: ran `python3 -B` with `drift.get` returning a single `v1.3.1` record containing `published_at` values `2026-12-25T00:00:00Z` and `2025-01-01T00:00:00Z`, then called `renew(ROOT, False)`. It returned `1` and recommended `--write` instead of returning `75`. Line 310 would write the conflicting date.

## integration: needs-attention

3. **P2.** Manual publication can select a stale successful run after a failed rerun. `.github/workflows/pages.yml:57` sorts only the runs returned by the default `gh run list` limit.

   Path: A commit has more than 20 test runs, and an older run is rerun and fails after the newer runs passed. Its original run falls outside the fetched history.

   Evidence: ran `gh run list --help`, which reports `Maximum number of runs to fetch (default 20)`. Traced lines 57-58. The selector sorts by update time only after fetching the limited history, so an omitted rerun cannot influence the decision.

## source-defect: approve

## consistency: approve

## quality: needs-attention

4. **P2.** The manual publication fixture supplies evidence the real command might never fetch. `tests/test_drift.py:155-157` gives `jq` every supplied run and ignores the branch, requested JSON fields and pagination arguments.

   Path: A workflow regression removes `--branch main` or omits `updatedAt` from `--json`, or the latest rerun falls outside the default result limit.

   Evidence: traced `tests/test_drift.py:155-157,213-219`. Remove `--branch main` or `updatedAt` from the workflow's requested fields. The fake command still returns the same complete fixture, so the publication tests continue to accept the broken selector.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 9

All four findings are true. 1 and 2 are the class that rounds 1, 6 and 8 had closed by case: an answer that can be read and contradicts itself. `tools/strict.py` reads both answers now: one document, and no name twice in one object. The filter of `jq` is gone. 3: up to 1000 runs of the commit are looked at. 4: the made-up `gh` gives only the branch, the fields and the number of runs that it is asked for. Taken back one at a time, each makes its test fail.

## Round 10: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:30:24Z
- Candidate: dcf2b61c9450b1a50ba2e4fcde12fe4a3245f535
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 38
- Digest: 94ac13cc392cd91d

## adversarial: needs-attention

1. **P1.** Invalid JSON can authorize publication and release repairs. `tools/strict.py:19` accepts `NaN`, `Infinity` and `-Infinity`, despite the requirement to reject malformed external answers.

   Path: An external `site.json` or GitHub release response contains a non-finite numeric literal alongside otherwise valid fields.

   Evidence: ran `printf '{"commit":"%s","files":NaN}' "$(git rev-parse HEAD~2)" | python3 -B tools/strict.py`. It exited successfully and printed `0f716dba2baaac784101e7c96a387802138155ee`. The older-publication check at `.github/workflows/pages.yml:67-77` accepts that answer. I also ran `renew(ROOT, False)` with each of the three invalid literals in a newer release's `id`. All three returned `1` and recommended writing the release instead of returning `75`.

2. **P1.** Contradictory publication flags can promote a prerelease. `tools/release.py:255-256,271-277` discards drafts and prereleases before checking for contradictions.

   Path: GitHub returns two records for the same release ID and version with conflicting publication flags, including when records change during pagination.

   Evidence: ran `python3 -B` with `drift.get` returning two records for ID `101`, tag `v1.3.2`, identical publication dates and opposite `prerelease` flags. `renew(ROOT, False)` returned `1` and recommended writing `1.3.2`. The write path at `tools/release.py:311` would publish the disputed version in `release.json`.

## integration: approve

## source-defect: approve

## consistency: approve

## quality: needs-attention

3. **P2.** The manual publication tests bypass the workflow expression that activates their safeguard. `tests/test_drift.py:167-168` supplies `TESTED` independently of the workflow.

   Path: A workflow edit adds `github.sha` as a fallback to `TESTED`, making manual dispatch appear already tested and allowing publication after failed tests.

   Evidence: traced `.github/workflows/pages.yml:52-58` and `tests/test_drift.py:167-168,217-224`. Reproduce by changing the `TESTED` expression to match `COMMIT`. The fixture still supplies an empty `TESTED` for every manual case, so the refusal tests continue exercising the safeguard even though the deployed workflow skips it.

## optimization: approve

LENS adversarial: findings
LENS integration: clean
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 10

All three findings are true. 1: a number that JSON does not have is refused by `tools/strict.py`. 2: every release that is out is compared, trials too, so one tag says one thing; a draft is not counted, because a draft may have the tag of a public release. 3: the line of the workflow that says which commit is tested is held by the test that depends on it.

## Round 11: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T05:33:27Z
- Candidate: 62b80bd66bb95cf7af5a905dcff04d931f248a6b
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 38
- Digest: 3b1652eccad72626

## adversarial: needs-attention

1. **P1.** Contradictory release identities still authorize a repair. `tools/release.py:251-260,272-282` discards the release ID before checking consistency. Two records identifying the same release can disagree about its tag and publication status.

   Path: GitHub returns inconsistent release records across pages or a malformed external response.

   Evidence: ran `python3 -B` with `drift.get` returning two records with ID `101`, one public `v1.3.2` and one prerelease `v1.3.1`. `renew(ROOT, False)` returned `1` and recommended writing `1.3.2`. The contradictory answer should return `75`.

## integration: needs-attention

2. **P1.** An incomparable live commit permits publication of an older candidate. `.github/workflows/pages.yml:69-77` establishes that the live commit belongs to main's history, then assumes that failure to prove the candidate is its ancestor permits publication. Merged histories invalidate that assumption.

   Path: An external `site.json` names a merged sibling of an older publication candidate. Both commits belong to main's history.

   Evidence: ran the workflow's ancestry and selection commands with `COMMIT=$(git rev-parse 6cbbd0d^1)`, `online=$(git rev-parse 6cbbd0d^2)` and `tested=$COMMIT`. Both commits are ancestors of HEAD, neither is an ancestor of the other, and the workflow emitted `commit=51f5b998a3da3aefa2f900b7dc516e8111eb67af`. Publication should require positive evidence that the live revision is an ancestor of the candidate.

## source-defect: approve

## consistency: approve

## quality: needs-attention

3. **P2.** The publication proof test permits removal of the strict readback mode. `tests/test_drift.py:246-250` checks only `sys.argv[1:4]`, ignoring `--wait 900`.

   Path: A workflow edit removes `--wait 900` from `.github/workflows/pages.yml:151`. The kit then permits a different live commit when its file list matches.

   Evidence: traced `tools/common/drift.py:251-253`. With zero wait, a differing `site.json` is explicitly forgiven when its files match. The fixture accepts the shortened command and still writes `proven=yes`, although the selected commit was never proven online.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

## Writer note: what was done with round 11

All three findings are true. 1: the number of a release and its tag each say one thing. 2: a commit is published over what is online only when it has that commit in it; the newest commit of `main` has them all, so it always comes through. 3: the whole command of the reading back is held, with its wait.

Impossible Icons gave a newer kit while this was read (`ac15655`, request 1798176656045251-536953), so what follows is read in the chain of D01 T01 §15 and this file ends here.
