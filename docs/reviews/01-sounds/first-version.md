## Round 1: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T02:08:17Z
- Candidate: 49b3305c353a508ca9d69680e2f3f10d3fc89536
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Skipped: astra (incomplete: no final round verdict line)
- Lines: 224
- Digest: 9c845aaf64e17ffe

# Repository review

Reviewed commit `49b3305c353a508ca9d69680e2f3f10d3fc89536`. The pinned verifier reported `36 sound files match`, and the pinned independent checker reported `PROBLEMS: none`.

**Verdict: changes required.** The most consequential findings concern automatic repairs, interrupted publication, importer correctness and the sound-quality contract.

No files were modified. The working tree changed during the review, so the findings refer to the requested commit. Execution evidence uses read-only checks and in-memory experiments. Browser rendering and GitHub Actions execution were not performed. The six previously known findings are excluded.

## Adversarial

1. **P1.** Automatic repair accepts executable changes from another repository without independent approval.  
   **Path:** A change to Impossible Icons' shared site kit reaches the scheduled repair.  
   **Evidence:** traced `family.json:190-195`, `tools/common/drift.py:108-117,128-137`, `.github/workflows/drift.yml:38-51,84-101,110-119`. The repair replaces shared Python, JavaScript, shell scripts and tests, then uses the resulting checkout to establish whether the repair is acceptable. The separate write-enabled job limits immediate permissions, but the resulting executable changes can still enter `main` automatically.  
   **Repair:** Restrict unattended adoption to approved data assets. Require independent approval of executable kit revisions before landing them. The shared repair logic belongs to **Impossible Icons**.

2. **P1.** An interrupted website replacement can leave the published directory missing.  
   **Path:** Linux terminates the builder during replacement of an existing site.  
   **Evidence:** traced `tools/common/shell.py:187-205`. Terminate immediately after `out.rename(old)` at line 198. The old site survives inside the temporary directory, but the requested output path no longer exists. Exception recovery cannot run after a forced termination.  
   **Repair:** Exchange the completed and existing directories atomically using Linux `renameat2(RENAME_EXCHANGE)`, then remove the displaced generation. Owned by **Impossible Icons**.

3. **P1.** A directory containing an unrelated `site.json` can be destroyed.  
   **Path:** A maintainer supplies the wrong existing directory to `--out`.  
   **Evidence:** traced `tools/common/shell.py:23,189-205`. An existing directory passes the ownership check solely because a file named `site.json` exists. Its entire previous contents are subsequently removed. `tools/common/test_common.py:51-56` exercises only a directory without that marker.  
   **Repair:** Validate a versioned ownership marker containing the expected repository identity and inventory. Refuse replacement when unrelated files are present. Owned by **Impossible Icons**.

4. **P2.** A stale publication can be deployed after a newer commit reaches `main`.  
   **Path:** Another push arrives during the browser installation, build or browser checks.  
   **Evidence:** traced `.github/workflows/pages.yml:39-43,45-68,71-83`. Freshness is checked before potentially lengthy work. Deployment never repeats that check. Push A can therefore publish after B becomes current. If B fails its tests, A remains live despite the promise at line 26.  
   **Repair:** Recheck the candidate against `main` immediately before deployment, while holding the publication concurrency slot. Record a superseded result explicitly.

5. **P2.** Drift can close its issue without repairing a known website discrepancy.  
   **Path:** The live comparison detects stale files, then the publication is superseded and skipped.  
   **Evidence:** ran `PYTHONPATH=tools python3 -B` with `issue.settle([dict(name='website',state='changed',left=['old'])])`, which returned `([], True)`. `tools/common/issue.py:17-29` ignores changed website rows and skipped jobs. `.github/workflows/pages.yml:43-47` permits a successful freshness check with no publication.  
   **Repair:** Return an explicit deployment and readback outcome from the reusable workflow. Suppress website discrepancies only after successful verification. Shared issue handling belongs to **Impossible Icons**.

6. **P2.** A failed or interrupted repair can strand a downloaded file in the next repair's inventory.  
   **Path:** A disk-full error or termination occurs while updating a copied asset.  
   **Evidence:** traced `tools/common/drift.py:79-82,108-116`. The fixed `.new` sibling is also included by the next recursive inventory. It can be classified as obsolete, recreated during replacement and then unlinked again through the obsolete-file list, causing a failed recovery run.  
   **Repair:** Stage downloads in a unique directory outside the managed inventory and publish completed files from there. Owned by **Impossible Icons**.

7. **P2.** Persistent source outages can remain unreported.  
   **Path:** GitHub or a family source repeatedly fails to answer during scheduled comparisons.  
   **Evidence:** traced `tools/common/drift.py:219-220,246` and `tools/common/issue.py:25-29`. An unreachable non-website source neither fails the ordinary comparison nor creates an issue. The scheduled job can remain green indefinitely without verifying that source.  
   **Repair:** Report unreachable required sources separately from confirmed differences, with bounded retry or consecutive-failure handling. Owned by **Impossible Icons**.

## Integration

8. **P1.** The website publishes a manifest whose sound paths do not resolve.  
   **Path:** An importer retrieves `/manifest.json` from the public website and follows its paths, as described in `docs/use.md:48-52`.  
   **Evidence:** ran `PYTHONPATH=tools:source python3 -B` with `Site`, `website.build()` and a count of manifest paths absent from `site.files`. Output was `missing 36`. `tools/website.py:24-28,40` publishes audio under `/audio/...` while copying the repository manifest unchanged.  
   **Repair:** Publish the WAVs at their manifest paths and have the player consume those paths, or generate a separate website manifest with the exact published paths. Test every reference and digest.

9. **P1.** A manifest can assign the wrong sound to an OS event and still pass verification.  
   **Path:** A maintainer edits the manifest while introducing or reorganising a set.  
   **Evidence:** traced `source/verify.py:23-30`, `tests/test_sounds.py:26-34` and `tools/website.py:23-28`. Exchange the complete `notify.os` and `error.os` records within one set. The file inventory, hashes, event keys and default membership remain valid. The importer receives the wrong sound for each event.  
   **Repair:** Validate the canonical set, event and quality path for every record, including the expected format. Add a regression that swaps two complete records.

10. **P1.** The OS event identifiers can silently drift from the importer contract.  
    **Path:** An accidental change to an `events` value in `manifest.json`.  
    **Evidence:** traced `manifest.json:5-11`, `docs/use.md:14-21`, `tests/test_sounds.py:30-34` and `source/verify.py:21-30`. Change the value of `notify` while keeping its key. No check verifies the six public identifier values.  
    **Repair:** Validate the complete event-to-identifier mapping and supported schema version at the manifest boundary. Test changed and duplicate identifiers.

11. **P2.** A suspended audio context can leave the player indefinitely showing playback.  
    **Path:** A visitor presses Play while the browser cannot resume its audio context.  
    **Evidence:** ran the pinned `site/sounds.js` in `node -e` with a suspended context and an unresolved `resume()` promise. The harness reported `started suspended`, Stop enabled and `1 of 6: Silk, startup`. `site/sounds.js:35-42` starts the source without awaiting resume and then waits for `onended`.  
    **Repair:** Await successful context activation, handle rejection and an indefinitely suspended context, check the run identity after activation, and restore an actionable idle state on failure.

12. **P2.** Changing quality during a sequence leaves the selected quality inconsistent with playback.  
    **Path:** A visitor starts a set or comparison and changes the quality before the next sound.  
    **Evidence:** ran the Node harness against `site/sounds.js:37-42,57`. After switching to OS format, all six requests remained under `/full/`. The sequence captures its quality once, and neither radio has a change handler.  
    **Repair:** Apply the selected quality to subsequent sounds or explicitly stop and restart the sequence on a quality change. Announce the resulting state.

13. **P2.** A stalled audio request cannot be retried through the player.  
    **Path:** A mobile connection stalls during a download. The visitor stops playback and presses the same sound again.  
    **Evidence:** traced `site/sounds.js:30-39`. The cache retains a pending promise indefinitely. Stop invalidates the playback run but leaves the request and its cache entry intact. The next press awaits the same stalled request.  
    **Repair:** Give pending loads a bounded lifetime, cancel abandoned requests and evict failed or cancelled entries without deleting a newer request.

14. **P2.** The all-sounds ZIP can contain a misleading manifest after a path duplication.  
    **Path:** A maintainer accidentally points two records at the same WAV while updating a set.  
    **Evidence:** traced `tools/website.py:16-33` and `source/verify.py:24-30`. The archive dictionary silently collapses duplicate paths. The builder independently accepts the digest of each referenced record and continues to advertise 36 files.  
    **Repair:** Reject duplicate manifest paths before building archives and derive download counts from the validated inventory. Verify ZIP members against the enclosed manifest.

## Source-defect

15. **P1.** The published OS files miss the documented loudness targets.  
    **Path:** Impossible OS consumes the published mono files following `docs/use.md:48-52`.  
    **Evidence:** ran `PYTHONPATH=tools:source python3 -B`, reading the existing PCM samples with `look.read`, resampling the mono samples to 48 kHz in memory and applying `dsp.momentary`. The results below are native-channel measurements.

    | Sound | Master LUFS | OS LUFS | Required LUFS |
    |---|---:|---:|---:|
    | Four notes startup | -19.00 | -22.74 | -19 |
    | Endless rise startup | -19.00 | -22.57 | -19 |
    | Silk startup | -19.00 | -23.14 | -19 |
    | Silk shutdown | -21.00 | -25.79 | -21 |
    | Four notes notification | -21.00 | -24.74 | -21 |

    `source/impossible_sounds.py:32,54-57` masters stereo and then averages the channels without normalising the mono result. `docs/quality.md:7-10,24-25` provides one set of targets. The approved playback convention for mono duplication is unspecified.  
    **Repair:** Define the measurement and playback convention for both qualities, then independently meet the approved targets during mastering. Preserve the operator's listening decision when approving changed output.

16. **P2.** The generator allows peaks six decibels above the documented ceiling.  
    **Path:** A contributor changes a generator or adds a set that produces a higher crest factor.  
    **Evidence:** traced `docs/quality.md:11`, `source/dsp.py:170,184-186` and `source/impossible_sounds.py:53-54`. The published requirement is at most -9 dB, while the mastering function defaults to -3 dB and every production call accepts that default. Current published masters happen to remain below the required ceiling.  
    **Repair:** Set the mastering ceiling to the documented value and explicitly report an incompatible loudness and peak combination.

17. **P2.** Silk notification closes to a second instead of opening to a ninth.  
    **Path:** A visitor or OS user hears the current Silk notification.  
    **Evidence:** ran `git show 49b3305:source/check.py | PYTHONPATH=source python3 -B - sounds`. Its Silk notification measurements were `A4-2c`, `C5-1c`, `F5+1c`, `G5+0c`. `source/silk.py:140-146` specifies the final pair as 77 and 79, two semitones apart. `docs/sets.md:39` promises a ninth, and the generator's own docstring repeats that promise.  
    **Repair:** Reconcile the approved sound with the specification. If the ninth is intended, correct the generator and add an interval regression. Otherwise correct the description with the operator's approval.

18. **P3.** The Endless rise shutdown omits one stair from the advertised reverse journey.  
    `source/rise.py:16,93-96` defines thirteen startup positions and twelve descending positions. Reversing the startup list reveals that position 19 is absent. `docs/sets.md:25` says the same stairs are walked down. Derive the descent from the shared sequence or describe the shortened return accurately.

## Consistency

19. **P2.** The documented default-set change produces contradictory output and a failed browser check.  
    **Path:** The operator follows `docs/sets.md:44-46` to select a different approved default.  
    **Evidence:** traced `tools/readme.py:13-15`, `tools/website.py:42`, `site/sounds.js:3,17`, `site/index.html:3,14`, `README.md:47` and `tools/browser/product.mjs:6-7`. The generated count and badge change, but the introduction, historical wording and README table retain Four notes. The browser test requires `Four notesDefault`.  
    **Repair:** Generate all current-default statements from the manifest. Preserve historical statements as history and derive the browser expectation from the validated manifest.

20. **P2.** The documented process for adding a set cannot produce a working fourth set.  
    **Path:** A contributor follows `docs/quality.md:22-28`.  
    **Evidence:** traced `source/impossible_sounds.py:14`, `source/check.py:8`, `site/sounds.js:3-12`, `tools/website.py:34-35,43`, `tests/test_sounds.py:24` and `tools/browser/product.mjs:7,12`. The generator registry, independent checker, display data, descriptions, counts and browser tests each independently assume the original three sets.  
    **Repair:** Establish one validated set inventory, generate the display and download metadata from it, and document the remaining generator and editorial registrations.

21. **P2.** Full sound generation exceeds the repository's worker limit.  
    **Path:** A maintainer follows the rebuild command on a multicore WSL machine.  
    **Evidence:** ran `python3 -B` with `ProcessPoolExecutor()` and inspected its configured worker count. The result was `6`. `source/impossible_sounds.py:66` accepts the machine default, while `AGENTS.md:47` limits full builds to two workers. `docs/making.md:9` also omits the required build queue.  
    **Repair:** Cap the generator at two workers and document the repository's queued rebuild command.

22. **P3.** Silk score provenance names a different owner from the current wallpaper source.  
    `source/read_cloth.py:26`, `source/silk_score.json:1` and `family.json:181-187` disagree about the wallpaper source. Run the extractor against the currently declared wallpaper and inspect the recorded source. Record the actual source repository, path and revision or digest.

## Quality

23. **P2.** The picture repair command cannot recover a missing or truncated generated file.  
    **Path:** A previous generation was interrupted, or a maintainer removes the generated file before rebuilding.  
    **Evidence:** traced `tools/pictures.py:36-40,54-56` and `family.json:225-238`. Even `--write` must first read and successfully parse the existing generated JavaScript. A missing file raises `FileNotFoundError`, and a truncated assignment can fail before generation begins. Automatic repair repeats the same failure.  
    **Repair:** Treat missing or invalid previous output as an empty cache in write mode. Regenerate from the masters and return a concise diagnostic in check mode.

24. **P2.** The pop regression depends on the current metadata trailer length.  
    **Path:** A maintainer follows the documented rebuild, which removes the content-credentials trailer.  
    **Evidence:** ran `python3 -B` to inspect the RIFF data boundary of `sounds/silk/masters/startup.wav`. Its trailer is 5,766 bytes. `tests/test_sounds.py:68-72` writes at absolute offset `-6000`, currently 234 bytes before the PCM end. The documented untagged rebuild moves that mutation thousands of bytes earlier. A different trailer can place it entirely outside the sound.  
    **Repair:** Calculate the mutation from the WAV data offset, frame size and declared PCM length. Assert that the resulting failure identifies the planted pop.

25. **P2.** The page inventory test accepts dead or unreachable player definitions.  
    **Path:** A maintainer refactors the player and leaves an obsolete set definition or event array in the script.  
    **Evidence:** traced `tests/test_sounds.py:74-78`. The test searches source text for substrings and a regular expression. It does not establish that the rendered controls consume those definitions, or that the controls request the corresponding manifest records.  
    **Repair:** Compare the rendered set and event inventory with the manifest, including the selected sound mapping. Remove the dependency on JavaScript formatting.

26. **P2.** The browser's painted-picture assertion succeeds when all canvases disappear.  
    **Path:** A template refactor removes the canvas children while preserving the picture buttons.  
    **Evidence:** traced `tools/browser/product.mjs:6-9`. The first assertion counts `.pic` buttons. The next calls `.every()` on `.pic canvas`, which returns true for an empty collection. It also accepts a single nonzero byte as a painted picture.  
    **Repair:** Require exactly one correctly sized canvas per expected picture and check a meaningful distribution of rendered pixels.

27. **P3.** The shared page-title test never examines the title.  
    `tools/common/test_common.py:33-38` checks the heading count and description length only. Remove `<title>` from the frame in a test fixture and the named assertion still succeeds. Check for exactly one nonempty title. Owned by **Impossible Icons**.

28. **P3.** The picture checker accepts invalid browser Base64 characters.  
    `tools/pictures.py:29-33` uses permissive Python Base64 decoding, whereas `site/sounds.js:22` uses `atob`. Insert a non-Base64 punctuation character into otherwise valid picture data. Python can discard it during comparison while the browser rejects the value. Decode strictly in the checker and regenerate invalid entries.

29. **P3.** The shared test setup contains a discarded lookup.  
    `tools/common/test_common.py:21-22` evaluates `type(cls).__dict__.get("build")` and discards the result. Remove that statement and call the registered static builder directly. Owned by **Impossible Icons**.

## Optimization

30. **P2.** The player downloads an entire sequence before the visitor has heard its first sound.  
    **Path:** A visitor compares startup sounds on a limited connection and stops immediately.  
    **Evidence:** ran the pinned player in the Node harness. A single Silk set press issued all six requests before context activation completed. `site/sounds.js:37` eagerly fetches and decodes the entire list. The built startup files measured 1,624,370, 2,079,410 and 2,079,410 bytes, so a startup comparison requests **5,783,190 bytes** immediately. Stop cancels none of those transfers.  
    **Repair:** Load the current sound and prefetch one successor. Cancel unused pending work when a sequence is stopped or superseded.

31. **P3.** Playback redraws pictures even when reduced motion is requested.  
    `site/sounds.js:26-28,41` redraws the active canvas on every animation frame. A 7.2-second startup at 60 Hz entails approximately 432 animation callbacks, while `design/SPEC.md:21` requires no picture motion under that preference. Suppress the animation loop when reduced motion is active and retain a static playing indicator.

32. **P3.** Every set-container resize repaints all eighteen canvases.  
    `site/sounds.js:26-28` observes only the sets container and redraws every stored picture on each notification, including off-screen comparisons whose dimensions have not changed. Resize the viewport continuously to reproduce the repeated work. Observe individual picture dimensions and repaint only changed canvases. The repository provides no frame-time budget, so no measured latency breach is claimed.

## Design

33. **P2.** Reduced motion does not prevent the moving playback line.  
    **Path:** A visitor enables reduced motion at operating-system level and plays a picture.  
    **Evidence:** traced `design/SPEC.md:21`, `site/sounds.js:27,41` and `site/sounds.css:60`. The only product preference rule concerns transparency. The player always advances the highlighted region and line. `tools/common/browser/check.mjs:26` requests reduced motion but never verifies a playing picture remains static.  
    **Repair:** Respect `prefers-reduced-motion` in the player, including live preference changes. Test that separated frames remain identical during playback under that preference.

34. **P2.** Stop and quality controls are out of reach while listening to the upper sets.  
    **Path:** A visitor starts the first set on a 390-pixel phone.  
    **Evidence:** traced `design/SPEC.md:12`, `site/index.html:4-10` and `site/sounds.css:39,51-53`. The controls follow all three sets, which stack vertically on mobile. Sticky positioning begins only when their containing section reaches the viewport and ends with that section. A visitor at the first set must scroll past the remaining sets to reach Stop.  
    **Repair:** Place the player controls in a sticky region covering the complete listening experience, preserving the approved visual arrangement as closely as possible.

35. **P2.** Startup loses its visible name and duration on mobile.  
    **Path:** A visitor uses the specified 390-pixel layout.  
    **Evidence:** traced `design/SPEC.md:10-11`, `site/sounds.js:14-17` and `site/sounds.css:53`. The startup label and duration occupy the same `<i>` element hidden below 620 pixels. Startup has no separate event row. The resulting picture shows only its play icon.  
    **Repair:** Keep the startup name and duration visible at narrow widths, using a compact layout that preserves the picture.

36. **P2.** The startup comparison lacks its three promised individual descriptions.  
    **Path:** A visitor reaches the startup comparison after the other five events.  
    **Evidence:** traced `design/SPEC.md:13` and `site/sounds.js:7,18-19`. The first five comparisons generate three picture cells and three explanatory sentences. Startup generates only a heading and a comparison button.  
    **Repair:** Supply startup's three descriptions and render it through the same comparison component, reusing existing picture controls where appropriate.

37. **P2.** Repeated comparison and sequence controls have indistinguishable accessible names.  
    **Path:** A screen-reader user navigates the page by its button list.  
    **Evidence:** traced `design/SPEC.md:20` and `site/sounds.js:17-19`. Three buttons expose the identical name `Play all six in a row`, and six expose `Compare all three`. Their set and event relationships are supplied visually through surrounding content.  
    **Repair:** Include the corresponding set or event in each accessible name through `aria-labelledby` or visually hidden text, retaining the visible wording.

38. **P2.** The product stylesheet overrides shared family colours and typography.  
    **Path:** A visitor switches between the listening page and its guides, or switches between light and dark.  
    **Evidence:** traced `design/SPEC.md:9,22`, `tools/common/site/style.css:1-8,21-25` and `site/sounds.css:2-14`. The listening page redefines shared root colour variables, introduces a separate body font and changes the page-wide body metrics. Guides retain the family frame defaults. Dark-mode selectors additionally have different specificity from the light-mode overrides.  
    **Repair:** Keep the shared frame on the family tokens. Scope approved product-specific colours and typography to `.sound`, and reconcile genuine additional design roles with the kit owner, **Impossible Icons**.

39. **P3.** The mobile comparison spacing rule cannot match its intended element.  
    `site/sounds.css:52` uses `.sound .sound .cell p`, while `site/index.html:1` supplies only one `.sound` ancestor. At 390 pixels the desktop paragraph margin survives. Remove the duplicate selector component.

40. **P3.** The downloads can show `0.0 MB` for real files.  
    `tools/website.py:31` rounds every individual archive to one decimal megabyte regardless of size. A ZIP below 50,000 bytes would display zero. Use a shared size formatter that switches to kilobytes for small downloads and retains a meaningful nonzero value.

## Verdict

LENS adversarial: findings  
LENS integration: findings  
LENS source-defect: findings  
LENS consistency: findings  
LENS quality: findings  
LENS optimization: findings  
LENS design: findings  
HIGHEST: P1

## What became of the findings of 49b3305

The reviewer gave its findings but no verdict line, so this pass does not count as the returned review; the whole is read again after the repairs. "Here" is the commit that brings this list.

| Finding | True | What was done |
| --- | --- | --- |
| Known 1 | yes | Here: `source/whole.py`; `WholeFiles` in `tests/test_source.py`. The kit: §15 |
| Known 2 | yes | Here: `source/verify.py`; `Named` in `tests/test_source.py` |
| Known 3 | yes | §15 |
| Known 4 | yes | Here: `source/check.py` reads the table; `Measured` in `tests/test_source.py` |
| Known 5 | yes | §2 |
| Known 6 | yes | Here: `tools/browser/product.mjs` |
| 1 | no | The owner of both repositories decided that kit repairs land by themselves after the tests |
| 2, 3, 5, 6, 7, 27, 29 | yes | In the kit: asked of Impossible Icons, §15 |
| 4 | no | Publications run one at a time, and the newer commit follows; a red one must not replace a green one |
| 8 | yes | Here: the website serves every file at its path in the manifest; the browser check follows them |
| 9, 10, 14 | yes | Here: `source/verify.py` checks place, format, events and schema; `Named` |
| 11, 12, 13, 30 | yes | Here: `site/sounds.js`; four parts of `tools/browser/product.mjs` |
| 15 | in part | The sounds stay as they were approved; `docs/quality.md` now says what the table measures and what mono loses |
| 16 | yes | Here: the ceiling of `source/dsp.py` is -9 dB; three loud sounds made again are the same, sample for sample |
| 17, 18 | yes | Here: `docs/sets.md` and `source/silk.py` say what is heard; the sounds stay |
| 19 | yes | Here: the page takes the name from the manifest; a test holds the README and `docs/sets.md` to it |
| 20 | yes | Here: counts come from the manifest, and `docs/quality.md` names each place a new set needs |
| 21 | yes | Here: two workers |
| 22 | yes | Here: read again from the file of Impossible Wallpapers, with its digest; the score is the same |
| 23, 28 | yes | Here: `tools/pictures.py`; `Named` |
| 24, 25, 26 | yes | Here: `tests/test_sounds.py` and `tools/browser/product.mjs` |
| 31, 32, 33 | yes | Here: `site/sounds.js`; the part "reduced motion" |
| 34 | yes | Here: `site/sounds.css`; the part "Stop in reach". The page at rest looks as before |

Each handler of the player was taken out in a built copy, one at a time (16 cases), and the browser check named every one. All seven pages were looked at, at 390 and 1280 pixels, light and dark: nothing else to repair.

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T02:26:58Z
- Candidate: 0b7e5e36ca6e41fa5d457d00c9ba266d05d729de
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 320
- Digest: 75fc0c1665cce961

Reviewed commit `0b7e5e36ca6e41fa5d457d00c9ba266d05d729de`. **Changes required.**

The verifier reported `36 sound files match`. The independent measurements reported `no problems` for all 18 sound pairs. Targeted, read-only experiments nevertheless reproduced failures in verification, pop detection and playback.

No files were modified. Two working-tree files changed during the review, so their findings refer to the pinned Git objects. Browser rendering, live GitHub Actions execution and hostile-input vulnerability discovery were outside the verification performed. The adversarial verdict covers operational failures, cancellation and races.

## Adversarial

1. **P1.** Drift lands website changes before their browser tests pass.

   **Path:** The scheduled repair adopts a shared component that passes Python tests but breaks the player or layout.

   **Evidence:** traced `.github/workflows/drift.yml:94-130`, `.github/workflows/tests.yml:29-34`, `.github/workflows/pages.yml:63-66`. The repair enters `main` at line 118 of `drift.yml`. The browser checks run afterwards, inside publication. A browser failure leaves the broken repair on `main`, with the previous website still live.

   **Repair:** Run the browser checks against the proposed repair before `land`. Reuse the tested artifact for publication. The owner's decision on finding 1 permits automatic adoption after testing, but the present ordering does not establish that the website passed before adoption.

2. **P2.** Manual publication can replace a tested site with a failing commit.

   **Path:** A maintainer manually dispatches Site while the newest commit's Python checks are failing or incomplete.

   **Evidence:** traced `.github/workflows/pages.yml:3-4,27-43,60-83`. Manual dispatch deliberately bypasses the Tests conclusion. The builder checks file hashes but does not perform all independent sound measurements. A commit with a valid manifest and a failed acoustic check can therefore publish manually.

   **Repair:** Require a successful Tests result for the exact candidate, or invoke the reusable tests before manual publication. The table's rejection of finding 4 does not account for this route around its stated green-publication rule.

3. **P2.** A killed generator leaves a file that prevents subsequent verification.

   **Path:** WSL terminates generation while a WAV is being written, then the maintainer repeats the documented rebuild.

   **Evidence:** traced `source/whole.py:8-17`, `source/verify.py:65-69`, `docs/making.md:9-11`. Forced termination bypasses exception cleanup. The abandoned `.part` remains under `sounds/`, where verification treats it as an unknown sound file. A successful repeat generation creates a different temporary name and leaves the previous one behind.

   **Repair:** Give the writer a defined recovery procedure for its own abandoned temporary files under the single-writer model. Add a forced-termination regression. The existing `WholeFiles` tests exercise catchable errors only.

4. **P2.** Suspension during loading leaves the player waiting indefinitely.

   **Path:** A visitor starts a sound on a slow connection and backgrounds the browser before its download completes.

   **Evidence:** ran `git show 0b7e5e36:site/sounds.js | node -e '<in-memory Web Audio and delayed-fetch harness>'`. Suspending the context before resolving the fetch produced `suspended 1 false Silk, startup`. A source was started on the suspended context and Stop remained enabled. At `site/sounds.js:38-44`, the state-change handler ignores suspension while `node` is null, and playback subsequently trusts an already resolved `up` promise. Lines 47-51 have the same problem for the repeated alert.

   **Repair:** Validate the current context state immediately before scheduling each sound and after sequence gaps. Handle suspension throughout an active request. Test suspension during loading and between sounds. Finding 11 remains partially repaired.

5. **P2.** The picture repair can certify a picture against the wrong master digest.

   **Path:** A maintainer rebuilds a WAV and runs picture generation before renewing the manifest, or drift encounters a changed WAV alongside stale metadata.

   **Evidence:** traced `tools/pictures.py:43-60,66-70`, `tests/test_source.py:56-68`. Generation reads the actual WAV but records the digest from the manifest without checking it. The existing test even replaces a click with an error sound while retaining its old manifest entry and expects picture generation to succeed.

   **Repair:** Calculate and compare the actual master digest before drawing. Refuse renewal on disagreement and leave the existing pictures intact. Update the test to distinguish stale pictures from stale manifests.

## Integration

6. **P1.** Manifest verification accepts duplicate set identities.

   **Path:** A contributor copies an existing set entry while preparing another set and forgets to change its identifier.

   **Evidence:** ran `PYTHONPATH=source python3 -B` with an in-memory manifest containing a second copy of the first set and called `verify.main()`. It printed `36 sound files match` and returned `0`. `source/verify.py:38-65` collapses repeated paths into a set without rejecting duplicate owners. The website subsequently rejects duplicate additions at `tools/common/shell.py:99-104`.

   **Repair:** Reject duplicate set identifiers and duplicate file ownership before evaluating file facts or allowing `--write`. Test both verification modes. Findings 9 and 14 remain incomplete.

7. **P2.** Manifest renewal accepts a truncated published WAV.

   **Path:** A partially copied published WAV loses part of its trailing content-credentials data while retaining the PCM payload.

   **Evidence:** ran `PYTHONPATH=source python3 -B` with the final byte removed in memory from `sounds/silk/masters/click.wav`. `verify.facts()` accepted the file while `check.header()` rejected it, producing `truncated True False`. `source/verify.py:25-32` ignores the declared RIFF size, format-chunk length, byte rate, block alignment and frame divisibility. Lines 61-62 permit renewal of the resulting facts.

   **Repair:** Validate the entire required WAV header before updating manifest facts. Add regressions for a truncated trailer, invalid alignment and partial PCM frame. This is an incomplete repair of Known 2.

8. **P2.** Malformed manifest records produce tracebacks instead of actionable verification results.

   **Path:** A maintainer removes a required field while editing a set or accidentally supplies a null file record.

   **Evidence:** traced `source/verify.py:37-53`, `tools/website.py:15-29`. Missing `sets`, `sounds` or `path` keys and malformed record types are accessed directly. The existing schema comparison checks only the schema version and event mapping. The builder's exception handler at `tools/common/shell.py:212-219` does not catch these structural errors.

   **Repair:** Validate required object shapes, field types and identifiers before traversal. Report the offending manifest location and refuse the write or build. Cover missing keys and wrong types in `Named`.

9. **P2.** Changing quality during a pending load can still play the previously selected format.

   **Path:** A visitor presses a large startup sound and switches to OS format before the master arrives.

   **Evidence:** traced `site/sounds.js:33,39-42,47-49,59` and `tools/browser/product.mjs:175-181`. Quality is captured before awaiting the load. Neither radio input has a change handler. The test changes quality after the first start and checks only the third and subsequent requests.

   **Repair:** Define the transition explicitly. When the requested sound has yet to start, cancel and reload it in the selected format. Apply the new selection to the next sound of an active sequence and discard obsolete pending work. Test the first pending request and immediate successor. Finding 12 remains partial.

10. **P2.** The shared README generator produces an unusable family link when a member has no website.

    **Path:** Impossible SDK supplies a family member whose website has not yet launched, with a repository address and a null `site`.

    **Evidence:** traced `tools/common/drift.py:181-193`, `tools/common/readme.py:25-26`, `tools/common/shell.py:116`. The family validator accepts this shape for non-header members. The footer correctly falls back to the repository, while the README interpolates `None` as the link destination.

    **Repair:** Use the same website-or-repository selection in both renderers and test a family member without a website. Owned by **Impossible Icons**.

## Source-defect

11. **P1.** The independent pop detector misses the final audio window.

    **Path:** A generator or conversion error introduces a discontinuity immediately before the final zero sample.

    **Evidence:** ran `PYTHONPATH=source python3 -B` against the published Silk startup, substituting an in-memory amplitude of `0.125` at selected positions before calling `check.sound()`. At 50 frames from the end it reported `a pop near its end`. At 10 and 2 frames from the end it returned `[]`. `source/check.py:57-58` excludes the final window from `range()`. The repaired test at `tests/test_sounds.py:65-77` happens to exercise a detectable position.

    **Repair:** Include the final complete or partial window in the analysis. Test discontinuities at the final few frames in both formats, alongside the existing trailer-independent regression.

12. **P2.** The OS comparison establishes average energy but cannot establish that the OS file is its master's conversion.

    **Path:** A rebuild produces a wrong mono signal with the expected duration and approximately the same energy, such as reversed audio or a wrongly ordered conversion buffer.

    **Evidence:** traced `source/check.py:99-106`, `source/impossible_sounds.py:31-41`, `docs/quality.md:24`. The check compares duration and mean-square energy. Reversing the samples preserves both quantities. Events outside the pitch table have no additional correspondence check.

    **Repair:** Independently compare the time-aligned, band-limited mono master with the OS signal, allowing the documented resampling and quantisation tolerances. Test a reversed OS file.

13. **P2.** The README still promises equal loudness across qualities and sets.

    **Path:** A visitor compares different sets in OS format based on the README's unconditional loudness promise.

    **Evidence:** ran `PYTHONPATH=source python3 -B` using the independent loudness calculation on the masters and their duplicated mono averages. Silk shutdown lost 1.776 dB, Four notes shutdown lost 0.619 dB, and Endless rise shutdown lost 1.155 dB. `README.md:64` promises equal loudness, while `docs/quality.md:14,24` describes a master target and mono loss. `source/check.py:100-105` enforces neither equal OS loudness between sets nor the documented 2 dB ceiling.

    **Repair:** Qualify the README promise as matching master loudness. Define the mono playback convention and enforce the documented maximum loss independently. Preserve the approved audio. Finding 15's partial verdict is justified, but its remaining consequences are unresolved.

14. **P2.** The website says every sound was measured for pitch.

    **Path:** A visitor reads the measurement assurance, or a generator change introduces an incorrect Endless rise interval.

    **Evidence:** traced `site/index.html:13`, `source/check.py:20-24,121-130`. The pitch table covers four distinct set/event combinations out of eighteen. It contains no Endless rise event and no error, recycle or click event. The check measures both formats of the selected combinations only.

    **Repair:** Describe precisely which tunes receive pitch checks. Add independent checks for the explicitly specified musical intervals where pitch is part of the acceptance contract.

15. **P3.** The website retains the misleading reverse-staircase description.

    `site/sounds.js:11` still describes the shutdown as the same stairs. Compare `source/rise.py:16,93` with the corrected `docs/sets.md:25`. The descending sequence omits position 19. Update the website description to match the guide. Finding 18 was repaired in only one consumer.

16. **P3.** Wallpaper provenance is hardcoded independently of the input.

    `source/read_cloth.py:13-14,27` always records `ImpossibleWallpapers wallpapers/silk-dark.jpg`, including when invoked with the artificial image at `tests/test_source.py:54-60`. The digest identifies the actual bytes, but the source label need not identify their origin. Record the supplied source identity explicitly and test it. Finding 22 corrected the current attribution without correcting future attribution.

## Consistency

17. **P2.** The documented fourth-set procedure still produces an incomplete website.

    **Path:** A contributor follows `docs/quality.md:30-36` and registers another generator, manifest entry, guide table and JavaScript descriptions.

    **Evidence:** traced `site/index.html:3-4`, `site/sounds.js:17-19,22-24`, `site/sounds.css:22-24,47,58`, `tools/website.py:47`, `family.json:4-7`. The introductory count, accessible set count, comparison wording, grid layout and set colour definitions retain three-set assumptions. A fourth set has no `--p` or `--q` colour assignment for its picture. The tests do not require an appropriate fourth colour or updated editorial counts.

    **Repair:** Derive numerical labels from the inventory, document the required visual configuration and verify that every registered set has a valid picture palette and complete descriptions. Finding 20 remains incomplete.

18. **P2.** Browser verification exceeds the repository's two-worker maximum.

    **Path:** A maintainer runs the complete browser checks or Pages executes them during publication.

    **Evidence:** traced `AGENTS.md:47`, `tools/browser/product.mjs:34,229`, `tools/common/browser/check.mjs:25`. Product checks schedule three concurrent workers, while the shared browser check creates four parallel viewport contexts. The generator itself now correctly uses two workers at `source/impossible_sounds.py:67`.

    **Repair:** Bound both browser work queues to two workers. The shared browser fixture belongs to **Impossible Icons**. Finding 21 corrected the generator but leaves inconsistent enforcement elsewhere.

19. **P3.** The rebuild instructions bypass the prescribed build queue.

    `docs/making.md:9` directs maintainers to launch the complete generator directly. `AGENTS.md:47` establishes queued heavy work, and the previous finding 21 explicitly identified this documentation omission. Document the queued command for the repository environment while retaining portable instructions for external users.

20. **P3.** The drawing utility still overwrites its destination directly.

    `source/look.py:49-53` calls `S.save(out)` directly. Interrupting a repeat drawing can truncate an existing image. Write to a temporary sibling and replace the destination after successful encoding. The common whole-file mechanism currently covers the other source writers.

## Quality

21. **P2.** The repaired browser inventory comparison silently ignores numerical counts.

    **Path:** A template change removes a sound row while its comparison picture still provides the same set/event identity.

    **Evidence:** ran `node -e 'console.log(Object.entries(18),Object.entries(0))'`, which printed `[] []`. `tools/browser/product.mjs:54-57` compares all values using `Object.entries()`, including `pictures` and `rows`. The distinct-event inventory can still be complete when a row disappears.

    **Repair:** Compare primitive values directly and compare sorted entries only for mappings. Assert the expected row and picture identities separately. Finding 25 remains incomplete.

22. **P2.** Download verification accepts a missing displayed size.

    **Path:** A download-template edit removes the size text or changes its unit without updating the browser check.

    **Evidence:** ran `node -e 'console.log(Math.abs(Number(undefined)-10)>.051)'`, which printed `false`. At `tools/browser/product.mjs:224-225`, a failed match produces `NaN`, and the comparison fails to report it.

    **Repair:** Require a successful size match and a finite positive number before applying the rounding tolerance. Test removal of the size text.

23. **P2.** Download checks can pass with duplicated links and missing sets.

    **Path:** A builder regression gives one set another set's download link or duplicates the full-quality link in the OS slot.

    **Evidence:** traced `tools/browser/product.mjs:216-225`. The check requires the total link count but derives each expected archive from the link under test. A duplicated valid link can pass while a required download is absent. It also does not compare the link with the card's set identity.

    **Repair:** Construct the expected complete link inventory independently from the manifest. Assert each link's uniqueness, owning card and quality before checking its archive.

24. **P2.** Stop and Escape tests verify the interface without verifying that playback stops.

    **Path:** A player refactor loses the audio source's stop call while retaining the state-reset code.

    **Evidence:** traced `site/sounds.js:36`, `tools/browser/product.mjs:10-15,93-98,113-120,209-213`. The instrumentation records starts and gains. Stop, second press, Escape and touch assertions inspect disabled and pressed states. Removing the source stop operation leaves those assertions satisfied while audio can continue.

    **Repair:** Record source lifecycle and actual termination, including the repeated-alert bus. Assert cancellation of the previous source on Stop, Escape, repeated press and rapid replacement.

25. **P2.** Sequence tests can pass while playing the wrong sound.

    **Path:** A maintainer changes the source-selection logic without changing the status text.

    **Evidence:** traced `tools/browser/product.mjs:69-77,125-142`. The independent manifest download check proves each file decodes. Sequence checks compare the displayed status sentences, and the repeated alert checks only the number of starts. Neither establishes the identity and order of the buffers actually started.

    **Repair:** Associate decoded buffers with their requested manifest paths and compare the started sequence with the independently expected set/event/quality order.

26. **P2.** The repaired picture cache still fails on valid JSON with a broken record.

    **Path:** An incomplete manual regeneration or merge leaves a picture record without its encoded points, or replaces a set's picture mapping with null.

    **Evidence:** traced `tools/pictures.py:31-38,48-57`. A missing `p` raises `KeyError`, and a null set mapping causes `AttributeError`. Neither is covered by the parse exception handler. The existing cases at `tests/test_source.py:112-120` cover missing files, truncated JSON and invalid encoded characters.

    **Repair:** Validate cached mapping and field types before reuse. Treat malformed cached records as absent and rebuild them. Findings 23 and 28 are repaired for the tested inputs only.

27. **P3.** The peak-ceiling repair has no regression that exercises the limiter.

    `source/dsp.py:170,184-186` now correctly defaults to -9 dB. `tests/test_source.py:148-173` exercises published sounds, loudness, length and pitch, but no fixture forces the peak limiter to engage. The published masters already satisfy the ceiling, so changing the default back could escape those tests. Add a high-crest-factor fixture and verify the ceiling and incompatible-target reporting.

28. **P3.** Painted-picture verification omits height.

    `tools/browser/product.mjs:59-65` checks canvas presence, width and alpha variation, but never compares canvas height with its button. Reduce the backing height while preserving its width and colour variation. The check can pass with visibly stretched pictures. Check both dimensions against the intended device-pixel scale. Finding 26 is substantially repaired.

29. **P3.** The repeated-alert player creates an unnecessary empty playback operation.

    `site/sounds.js:37-49` calls `play([])` as an initialization mechanism, which invokes `awake()`, sets the controls, immediately finishes the empty list and then invokes `awake()` again in `climb()`. Extract shared context initialization and cancellation into a dedicated function. Test one activation attempt per press.

## Optimization

30. **P2.** Changing quality leaves obsolete prefetch work running.

    **Path:** A visitor starts Silk in full quality, switches to OS format during startup and continues listening.

    **Evidence:** traced `site/sounds.js:31-32,40-42,59`. The full-quality notification is prefetched before the switch. The next iteration separately requests its OS version. The pinned manifest records 553,010 bytes for the master and 89,600 bytes for the OS copy. The obsolete 553,010-byte request remains live and may be decoded despite never being played, exceeding the intended current-plus-one-useful-successor loading policy.

    **Repair:** Cancel pending prefetches made obsolete by a quality change. Extend `tools/browser/product.mjs:175-181` to hold the prefetched request open and verify cancellation.

31. **P3.** The browser inventory test downloads and decodes all files simultaneously.

    `tools/browser/product.mjs:69-74` submits all 36 files to one `Promise.all`, separately in every browser engine. This creates unnecessary simultaneous allocation and decode pressure during publication. Limit the operation to a small queue while keeping complete file coverage. No wall-clock performance target is specified, so no latency breach is claimed.

## Design

32. **P2.** Startup has no visible name or duration on mobile.

    **Path:** A visitor uses the specified 390-pixel layout.

    **Evidence:** traced `design/SPEC.md:10-11`, `site/sounds.js:15-17`, `site/sounds.css:55`. Both the startup name and length are inside the hidden `<i>`. Startup has no separate row. The comparison pictures also lose their duration.

    **Repair:** Keep a compact startup label and duration visible on narrow screens. Finding 35 is present in the first review but absent from its disposition table.

33. **P2.** Startup lacks its promised per-set comparison descriptions.

    **Path:** A visitor reaches the startup comparison at the bottom of the event list.

    **Evidence:** traced `design/SPEC.md:13`, `site/sounds.js:7,18-19`. Five events render descriptions and picture controls for all sets. Startup renders only a heading and comparison button.

    **Repair:** Supply the three startup descriptions and render the comparison from the same event model. First-review finding 36 has no recorded disposition.

34. **P2.** Screen-reader users cannot distinguish repeated sequence controls.

    **Path:** A screen-reader user navigates the page using its list of buttons.

    **Evidence:** traced `design/SPEC.md:20`, `site/sounds.js:17-19`. All set-level buttons expose the same name. All event comparisons also expose the same name. Their distinguishing context exists outside the controls' accessible names.

    **Repair:** Include the set or event in each accessible name, retaining the visible wording. Assert unique accessible names in the browser tests. First-review finding 37 has no recorded disposition.

35. **P2.** The listening page overrides shared family design tokens.

    **Path:** A visitor navigates between the listening page and a guide in light or dark mode.

    **Evidence:** traced `design/SPEC.md:9,22`, `tools/common/site/style.css:1-10,21-25`, `site/sounds.css:2-14`. The product stylesheet overrides shared root colours and global body typography. The kit's more specific dark selectors also mean the override behaviour differs by theme.

    **Repair:** Preserve the approved product appearance within `.sound`, leaving the family frame on its shared tokens. Agree additional shared roles with **Impossible Icons** where necessary. First-review finding 38 has no recorded disposition.

36. **P2.** The repeated-alert control sits outside the sticky player's containing region.

    **Path:** A mobile visitor scrolls down to “Play that alert five times” and starts playback there.

    **Evidence:** traced `site/index.html:4-11`, `site/sounds.css:40-41`, `tools/browser/product.mjs:192-200`. The sticky player's parent ends before the facts section containing `#again`. Once the parent has scrolled away, its sticky child cannot follow. The regression checks only playback from the first startup picture.

    **Repair:** Include the repeated-alert section within the player's sticky containing region and test Stop visibility when playback starts there. Finding 34 remains partial.

37. **P3.** The mobile comparison spacing selector is unreachable.

    `site/sounds.css:54` requires `.sound .sound .cell p`, while `site/index.html:1` provides a single `.sound` ancestor. At mobile width, the desktop margin survives. Remove the duplicate selector component. First-review finding 39 has no recorded disposition.

38. **P3.** Small download sizes can round to zero.

    `tools/website.py:34,39` formats every archive in megabytes. A small archive below 50,000 bytes displays `0.0 MB` in an individual card. Use a unit-aware formatter and test the rounding boundary. First-review finding 40 has no recorded disposition.

## Repair reconciliation

The pinned first review contains **40 numbered findings**, although its disposition table stops at 34. Findings 35-40 remain present and have no recorded disposition. The exclusions for sections 2 and 15 have been respected.

| Earlier finding | Assessment |
|---|---|
| Known 1 | Partial. Ordinary write failures preserve the destination. Forced termination recovery remains incomplete. |
| Known 2 | Partial. Inventory detection works. Header and manifest validation remain incomplete. |
| Known 4 | Partial. The quality table is read and tested. Final-window pop detection remains incomplete. |
| Known 6 | Partial. Browser coverage improved, with the assertion gaps identified above. |
| 1 | The owner's automatic-adoption decision stands. Browser testing still occurs after landing. |
| 4 | Serialization protects publication order. Manual dispatch still bypasses the green-test rule. |
| 8 | Confirmed. Manifest paths are published and fetched by the browser check. |
| 9, 10, 14 | Partial. Canonical paths and guide event mappings are checked. Duplicate identities remain accepted. |
| 11, 12, 13, 30 | Partial. Failed-load retry and bounded initial loading work. Suspension and quality transitions remain incomplete. |
| 15 | Partial verdict justified. README wording and the mono-loss check remain unresolved. |
| 16 | Ceiling corrected. Limiter regression missing. |
| 17, 18 | Guide corrections confirmed. The player's staircase wording remains stale. |
| 19 | Confirmed. Manifest-driven current-default output and editorial default checks are present. |
| 20 | Partial. Additional-set presentation and counts remain hardcoded. |
| 21 | Generator corrected. Browser concurrency and rebuild instructions remain inconsistent. |
| 22 | Current digest recorded. Future extraction still assigns a fixed provenance label. |
| 23, 28 | Missing, truncated and invalid-character cases covered. Structurally malformed cache entries remain unhandled. |
| 24, 25, 26 | Trailer-independent mutation confirmed. Inventory and canvas checks remain incomplete. |
| 31, 32, 33 | Confirmed by source inspection. Reduced-motion playback avoids the animation loop and resize observation is per picture. |
| 34 | Partial. Upper-set playback is addressed. The repeated-alert control remains outside the sticky region. |

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
LENS design: findings
HIGHEST: P1
OVERALL: needs-attention

## What became of the findings of 0b7e5e3

This is the returned review of the whole. "Here" is the commit that brings this list. The table of the first reading ended at 34 by mistake; its findings 35 to 40 came back as 32, 33, 34, 35, 37 and 38 and are answered below.

| Finding | True | What was done |
| --- | --- | --- |
| 1 | no | The website is published only after the browser check, so a visitor never gets the fault; a red Site is seen and repaired on `main` |
| 2 | no | Publishing by hand without waiting for the tests is what that button is for, and `pages.yml` says so |
| 3 | yes | Here: one name for the part, which the next run writes over; `WholeFiles` |
| 4 | yes | Here: asked again before each sound begins; the part "a page that falls asleep while it loads" |
| 5 | yes | Here: no picture of a sound that the manifest does not know; `Named` |
| 6, 7, 8 | yes | Here: `source/verify.py`; `Named` |
| 9, 30 | yes | Here: another quality drops what is on its way; the part "another quality before it arrived" |
| 10 | yes | In the kit: asked of Impossible Icons, §15 |
| 11 | yes | Here: `source/check.py` looks at the last piece too; `Measured` |
| 12 | yes | Here: each OS file is compared with its master, tone by tone; `Measured` |
| 13 | yes | Here: `README.md` speaks of the masters; the loss of 2 dB is measured |
| 14 | yes | Here: the page and `README.md` say that the notes of the tunes are measured |
| 15 | yes | Here: `site/sounds.js` |
| 16 | yes | Here: `source/read_cloth.py` is told the origin; `WholeFiles` |
| 17 | in part | Here: `docs/quality.md` names the colours and the words. A fourth set is an editorial change, made by hand |
| 18 | yes | Here: two at a time. Four views at once in `check.mjs` are one browser of the kit |
| 19 | no | The queue belongs to the maintainer's computer and stands in `AGENTS.md`; the guide is for everybody |
| 20 | no | `source/look.py` draws a view for a person; nothing reads it and one command draws it again |
| 21, 22, 23, 25, 28, 31 | yes | Here: `tools/browser/product.mjs` |
| 24 | yes | Here: the part "what reaches the speaker" writes down every sample |
| 26 | yes | Here: `tools/pictures.py`; `Named` |
| 27 | yes | Here: `Measured` |
| 29 | yes | Here: `begin` in `site/sounds.js` |
| 32, 33, 35 | no | The operator approved the page as it is; a look is theirs to change |
| 34 | yes | Here: each button has a name of its own, and the browser check asks for it |
| 36 | yes | Here: the row of Stop reaches to the last button that plays |
| 37 | yes | Here: the rule that never worked is gone; the page looks as it did |
| 38 | no | The smallest archive has 0.5 MB |

## Heard as broken

The operator heard the sounds as broken on 2026-12-24. The files are whole, and each OS file is its master to -44 dB or better, so nothing is aliased. The player was at fault: Stop, or a press on another sound, cut the wave at 42 to 65 percent of its level, which is a loud pop; the loudness moved in steps; and the sound had the smallest buffer, which crackles on a busy computer. Here: a sound is let go in a twentieth of a second, the loudness glides, and the buffer is the large one (0.10 s in place of 0.03 s on this computer; the line on the picture waits as long). The part "what reaches the speaker" failed on the old player in all three ways and passes on this one.

## Each promise of `family.json`, broken in a clone of its own

2026-12-24, at 43aeb07, when every row was in step: `python3 tools/drift.py` with nothing, with `--repair`, and with nothing again, in a new clone for each line. `git status` was read after each step: the repair changed nothing but the broken file, and at the end every clone was equal to the commit.

| Broken | Named | What `--repair` wrote | Afterwards |
| --- | --- | --- | --- |
| `identity`: a changed picture | exit 1, that file | that file, exit 0 | exit 0, clean |
| `wallpapers`: a changed file | exit 1, that file | that file, exit 0 | exit 0, clean |
| `wallpapers`: a deleted file | exit 1, that file | that file, exit 0 | exit 0, clean |
| `site kit`: a changed program | exit 1, that file | that file, exit 0 | exit 0, clean |
| `readme`: old counts | exit 1 | `README.md`, exit 0 | exit 0, clean |
| `pictures`: a changed picture | exit 1, that picture | `site/pictures.js`, exit 0 | exit 0, clean |
| `family`: an old line | exit 1 | `family.json`, exit 0 | exit 0, clean |
| `links`: a dead address | exit 1, with `family` and `readme` | `family.json`, exit 0 | exit 0, clean |
| `sound files`: an unknown sound | exit 1, that file | nothing, exit 1 | a person takes it away: exit 0, clean |
| `sound files`: a changed sound | exit 1, with its picture | nothing, exit 1 | a person puts it back: exit 0, clean |
| `sound files`: a deleted sound | exit 1, with its picture | nothing, exit 1 | a person puts it back: exit 0, clean |
| `about`: another description | exit 1, both texts | nothing, exit 1 (`--about` is for a person) | put back: exit 0, clean |
| `website`: the build of the live commit | exit 0 | not asked | clean |
| `website`: one built page changed | exit 1, 1 of 75 files | nothing, exit 1: a publication repairs it | still named; built again: exit 0, clean |

## The workflows on GitHub

| Proof | Run | What it showed |
| --- | --- | --- |
| A real drift | 51441930481, from 12773b6 | The family list differed. Jobs look, propose, tests, land, which, build, deploy, proven and issue all ended well; the repair is commit 8e29530, and the website then named that commit |
| The repaired website | 51494598531, commit 93d70b2 | Three browsers, published, every file read back |
| A red test | Tests 51495285677, commit 94305fb | Red on purpose, pushed 2026-12-24 02:52 UTC |
| ... holds the site back | Site 51495590259 | Skipped: no build and no deployment job ran; GitHub knows 0 deployments of 94305fb, and the website still named 93d70b2 |
| ... and the way back | Tests 51495630230, Site 51495933097, commit aa624b8 | The revert, green up to the job `proven`; the website names aa624b8 |
| The drift check after the change of `pages.yml` | 51496477734, from aa624b8 | Everything in step; issue 1 closed itself. Propose, land and site were skipped, as nothing had to be repaired |

Two runs of Site were red before 93d70b2 and published nothing: 51491049988 (Firefox starts no sound on a computer without a sound device; the runner has a virtual one now) and 51493402072 (WebKit gives the measuring ear no sample; the other parts prove the player there).

## Each repair undone on its own

2026-12-24, on the code of the commit that brings this list: one line of a program was put back or taken out in a copy, and the one test named here was run. 50 lines of Python and 27 of the player, one at a time; every one was named by its test.

| Program | Lines | Tests that failed |
| --- | --- | --- |
| `source/whole.py` | 5 | `test_a_write_that_fails_leaves_the_old_file_and_nothing_beside_it` |
| `source/impossible_sounds.py` | 2 | `test_a_sound_is_written_that_way` |
| `source/verify.py` | 17 | `test_a_header_that_is_not_true_is_named`, `test_a_manifest_that_says_something_else_is_named`, `test_a_sound_in_the_format_of_another_quality_is_named`, `test_an_unknown_a_missing_and_a_broken_sound_are_named`, `test_every_program_writes_that_way` |
| `tools/pictures.py` | 6 | `test_a_missing_or_changed_sound_is_named_and_its_picture_stays`, `test_every_program_writes_that_way`, `test_missing_cut_off_and_broken_pictures_are_named_and_drawn_again`, `test_sounds` |
| `source/read_cloth.py` | 4 | `test_a_picture_without_a_score_leaves_the_old_one`, `test_every_program_writes_that_way` |
| `source/check.py` | 15 | `test_a_header_that_is_not_true_is_named`, `test_a_pop_at_the_very_end_is_named`, `test_a_table_without_a_sound_is_named`, `test_an_os_file_that_is_another_sound_is_named`, `test_each_limit_of_the_guide_is_measured`, `test_the_sounds_pass_and_what_is_wrong_with_one_is_named` |
| `source/dsp.py` | 1 | `test_a_sound_with_a_high_peak_is_held_at_9_dB` |
| `site/sounds.js`, `site/sounds.css` | 27 | `tools/browser/product.mjs`, the part of each, see below |

Of the player: the running number, what is dropped at Stop and at another quality, the fade, the late switch-off, the glide of the loudness, the large buffer, the page that sleeps before, while it loads and while it plays, the quality after waking, the next try after a lost sound and its message, the refused answer, one successor and no more, the still picture, the second press, Escape, the order and the end of a row, the names of "Compare all three" and "Play all six", the pressed mark, the five alerts, Stop at the top and at the bottom, a row by touch.

The first sitting missed three. The whole size in the header and the page that falls asleep while it plays have a test now. The third, a look at the status of an answer, has one too: a refusal that carries a whole sound. A cut on the right side alone, planted in the player, is named as well: each side is measured for itself.
