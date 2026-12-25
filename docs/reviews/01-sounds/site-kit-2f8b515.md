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
