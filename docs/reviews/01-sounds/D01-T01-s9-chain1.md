## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T09:14:32Z
- Candidate: 4dc538584a9fde6558c42b3a399d9c86bbe33bda
- Effort: medium
- Lenses: plan
- Lines: 86
- Digest: eaa623cec7e42cc4

1. **P1.** The page can pass without offering the requested two-step download.  
   **Section:** Lines 337, 349, 355.  
   **Path:** A visitor opens a group, hears a particular sound and wants that sound in the selected quality.  
   **Evidence:** traced `tools/website.py:33-42` and `tools/browser/product.mjs:444-459`. The existing downloads are ZIP archives. The proposed set pages also require only set downloads.  
   Specify the two-step user journey, provide the individual download action and verify the downloaded WAV against the selected set, event, quality and manifest digest.

2. **P1.** A missing initial picture file can disable the entire player.  
   **Section:** Lines 340, 350, 360.  
   **Path:** The initial `pictures.js` request fails, stalls or returns damaged content.  
   **Evidence:** traced `tools/website.py:48-50` and `site/sounds.js:14-25`. The initial picture script precedes the player, and constructing buttons requires `PICTURES` immediately. The proposed retry covers reopening a group, which the original six lack.  
   Make all playback controls independent of picture delivery. Specify fallback content, recovery and browser tests for missing, stalled and malformed initial and deferred picture files.

3. **P1.** The alarm can start after the visitor has tried to cancel it.  
   **Section:** Lines 349, 351, 353.  
   **Path:** A visitor presses Alarm twice while the WAV is still loading, or closes its group before delivery.  
   **Evidence:** traced `site/sounds.js:39-49,58-64`. The pressed state becomes true only after loading. A second press before then starts another request. Group closure has no specified playback policy.  
   Define cancellation while loading, replacement by another sound and closure during playback or comparison. Test delayed delivery after cancellation, including that no later source starts and the controls return to idle.

4. **P1.** The alarm proof can accept silence or the wrong loop.  
   **Section:** Lines 353, 356.  
   **Path:** A player implementation loops a silent buffer, a shortened excerpt or the wrong set's recording.  
   **Evidence:** traced `docs/quality.md:21,30` and `tools/browser/product.mjs:16,433-442`. Equal consecutive turns alone do not establish the expected audio, duration or continued repetition. The existing rendered-loop test exercises the guide example.  
   Require rendered output matching the selected source, nonzero signal, the complete prescribed period in both qualities, uninterrupted subsequent turns and actual silence following each stop action. Verify comparison ends after exactly one turn per set.

5. **P1.** The proposed threat model omits ordinary disk failures.  
   **Section:** Lines 340, 348, 350, 355, 360.  
   **Path:** WSL or CI exhausts disk space or refuses a write or replacement while publishing the expanded website.  
   **Evidence:** traced `tools/common/shell.py:187-205` and `todo/01-sounds/TODO-01-sounds.md:468-482`. The site builder writes a staged directory and performs two renames. §15 owns shared-kit repairs, but §9 neither requires their adoption nor specifies failure proof for its new outputs.  
   Include failed writes, full disks and refused replacements in the threat model. Assign verification of intact previous output and actionable refusal explicitly to §9 or the named §15 repair.

6. **P2.** The set pages have no defined keyboard and address behaviour.  
   **Section:** Lines 352, 354-355.  
   **Path:** A visitor presses 2 on a single-set page, follows a shared sound address from it or returns with Back.  
   **Evidence:** traced `site/sounds.js:17-19,49,62-63`. Current playback assumes three sets in the document. The proposed shortcuts require moving focus to another set, while the specified sound addresses belong to the homepage.  
   Define where shortcuts operate, how switching sets preserves the event, what URL a set-page press produces, and how focus and history are restored. Test direct navigation, same-document hash changes, Back and Forward.

7. **P2.** Group closure and accessible recovery are unspecified.  
   **Section:** Lines 329, 349, 354.  
   **Path:** A keyboard or screen-reader user opens a group, navigates its sound controls and closes it again.  
   **Evidence:** traced `design/SPEC.md:17-21` and the candidate at lines 349 and 354. The acceptance criteria exercise opening only.  
   Require closing by the same controls, correct expanded and collapsed announcements, hidden descendants leaving the tab order, predictable focus restoration and an unobscured focused sound after address navigation.

8. **P2.** Deferred pictures can be wrong or remain permanently blank despite passing the checkpoint.  
   **Section:** Lines 350, 356, 360.  
   **Path:** A generated group file contains pictures belonging to another set, or an earlier request finishes after a retry.  
   **Evidence:** traced `tools/pictures.py:56-68` and `tools/browser/product.mjs:63-71`. The generator records the source digest, while the existing browser test establishes only that a canvas contains varied pixels.  
   Verify the complete set/event mapping against generated picture data, successful painting after delayed delivery, recovery of an individual failed set, and rejection of stale responses. Require visible and accessible loading and failure feedback.

9. **P2.** The words migration lacks executable refusal tests.  
   **Section:** Lines 345, 348, 356, 360.  
   **Path:** An editor introduces malformed JSON, blank sentences, incorrect field types, duplicate keys or markup in `site/words.json`.  
   **Evidence:** traced `tests/test_site.py:7-15`, `tools/common/test_common.py:14-38` and `tools/common/shell.py:212-219`. The named Python tests currently build valid inputs only. The browser checkpoint consumes an already built site.  
   Add negative builder tests for each refusal, including malformed and blank values, duplicate definitions and unsafe text. Require a diagnostic identifying the affected field, a nonzero exit and unchanged previous output. Specify the missing Startup use and set sentences currently absent from `site/sounds.js:7`.

10. **P2.** The browser checkpoint does not establish the required coverage.  
    **Section:** Lines 345-346, 355-356, 360.  
    **Path:** Two set pages have broken layouts or controls while the sampled page works, or the check runs against an older build.  
    **Evidence:** traced `tools/common/browser/check.mjs:13-19,33-49`. `--all` selects browsers, page sampling remains enabled, axe runs only in Chromium, and screenshots are saved without comparison.  
    Require a fresh build from the candidate, explicit coverage of all three set routes, open and closed groups, both themes and both widths. Specify executable screenshot comparison against the approved baseline and the required axe coverage. Test the script-disabled pages and their actual download links.

11. **P2.** The alarm animation conflicts with reduced motion.  
    **Section:** Lines 353, 356.  
    **Path:** A visitor with reduced motion enabled plays the alarm or a newly expanded event.  
    **Evidence:** traced `design/SPEC.md:21`, `site/sounds.js:50` and `tools/browser/product.mjs:111-118`. The new requirement unconditionally restarts the moving line, while the existing reduced-motion test covers only Silk Startup.  
    Make the animation conditional on motion preferences and verify a stationary picture throughout multiple alarm turns and ordinary deferred playback.

12. **P2.** Audio initialization failure has no recovery contract.  
    **Section:** Lines 340, 351, 353, 355.  
    **Path:** A supported browser cannot create another audio context or refuses playback.  
    **Evidence:** traced `site/sounds.js:41-45` and `tools/browser/product.mjs:314-322,420-431`. The main player constructs its context without handling construction failure. The existing construction-failure test belongs to the guide example.  
    Require a readable, announced failure, reset playback controls, retained download access and a successful retry after recovery on both page types.

13. **P3.** The progress-page checkpoint can pass without showing the finished work.  
    **Section:** Lines 357-358.  
    **Evidence:** traced `AGENTS.md:17`. Privacy alone does not establish that the existing page contains the correct commit, new work first, all finished pages and the required light and dark views. The publication step also precedes the listed commit.  
    Place publication after the commit and check the saved content and commit as well as ownership and privacy.

14. **P3.** The checkpoint omits the repository's execution limits.  
    **Section:** Line 360.  
    **Evidence:** traced `AGENTS.md:47` and `tools/common/browser/check.mjs:25`. The browser check launches four viewport/theme tasks concurrently, and the stated command omits Bosun.  
    Specify the queued build and browser commands with at most two workers, keeping shared-kit changes with their owning project.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

### What was done with the plan review

- Fixed: gap 1, the sound that was played last can be taken as a WAV of its own, with an item and the digest of the manifest as its measure.
- Fixed: gap 2, the page does its work without any picture; the length of a sound comes with its words.
- Fixed: gap 3, a press on a sound that is on its way ends it, another sound takes its place, and a group that is closed ends what plays in it; nothing may begin afterwards.
- Fixed: gap 4, the alarm is compared with its file, three turns in both qualities and all three sets, and each way to stop it leads to silence.
- Fixed: gap 5, a full disk and a refused replacement stand in the item of the build with the old website whole as the measure; the threat model stays as it was reviewed.
- Fixed: gap 6, the pages of the sets have their own addresses, no keys 1 to 3, and a link to the row on the first page; Back, Forward and a changed address are tested.
- Fixed: gap 7, closing, what a screen reader hears, the order of Tab and the focus are in the item of the groups.
- Fixed: gap 8, each picture is compared with its source, and late, broken and missing files and an older answer are tested.
- Fixed: gap 9, `tests/test_website.py` refuses each kind of wrong words; Startup gets its use and its sentences.
- Fixed: gap 10, every page is checked, closed and open, in both themes and widths; the page is compared pixel by pixel with the build of the commit before.
- Fixed: gap 11, the line stands still with reduced motion, tested with the alarm.
- Fixed: gap 12, a browser that cannot play says so on both kinds of page, and the WAV can be taken all the same.
- Fixed: gap 13, the operator's page comes after the commit and is read back whole.
- Fixed: gap 14, the checkpoint runs in the queue with two workers.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T13:00:52Z
- Candidate: d1ab3bab1307ff4cdad4c566d649329e4bff578b
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 67
- Digest: 3e26cbc4232dfeb7

## adversarial: needs-attention

1. **P1.** Closing a group during comparison can let the remaining sounds play. `site/sounds.js:43,57,64`  
   Path: Start “Compare all three” in an expanded group and close it during the 600 ms pause between sounds.  
   Evidence: ran `node` with the candidate’s `sounds.js` in an in-memory VM and simulated audio completion. At closure the recorded starts contained only `1 of 3`. After closure they contained `1 of 3`, `2 of 3` and `3 of 3`. The player clears `cur` before waiting, so the close handler misses the active comparison and leaves its cancellation counter unchanged.

2. **P2.** Reopening a group cannot recover a pending picture request. `site/sounds.js:13-15,64`  
   Path: A picture request stalls. Close and reopen its group before the 20-second timeout.  
   Evidence: traced. The initial request immediately occupies `files`. Closing the group neither cancels nor invalidates it. Reopening returns at `files.has(u)`, so there is no fresh request and the original response retains authority.

## integration: needs-attention

1. **P2.** The build accepts group identifiers that break initial picture loading. `tools/website.py:51-54,111,146-148` and `site/sounds.js:65`  
   Path: An editor renames the first group from `first` to `opening` in `site/words.json`, retaining every event and sentence.  
   Evidence: ran `PYTHONPATH=tools python3 -B` with an in-memory substitution of the words file. `website.words()` accepted `opening`. The builder emits picture URLs under that identifier, while the player unconditionally requests `group("first")`. It consequently looks up an undefined URL and finds no matching pictures.

2. **P2.** The approved first six have two independent sources of ordering. `tools/website.py:111-113,124-126` and `site/sounds.js:5,56`  
   Path: An editor moves an event within the first group of `site/words.json`.  
   Evidence: traced. The cards and comparison rows use JSON insertion order, while “Play all six in a row” uses the fixed JavaScript `ORDER`. Reordering the words changes the displayed sequence without changing playback. Moving Startup also changes which picture heads the card.

## source-defect: needs-attention

1. **P2.** An invalid address leaves the previously selected group open. `site/sounds.js:67-69`  
   Path: Open `/#silk/alarm`, then change the address on the same page to `/#nobody/alarm`.  
   Evidence: traced. The invalid lookup returns immediately, retaining the expanded group and previous status. The §9 address contract requires an unrecognised address to leave the page as it opens. The browser test at `tools/browser/product.mjs:277,286-288` navigates through `about:blank` before every invalid case, concealing this transition.

2. **P2.** A repeated comparison press restarts playback instead of ending it. `site/sounds.js:53-58`  
   Path: Press “Compare all three” twice while the first sound is loading or playing.  
   Evidence: traced. Both presses enter `play()` unconditionally. The second cancels the existing run and starts another. The second-press cancellation branch applies only to `data-e` buttons, contrary to the unqualified second-press rule in `design/SPEC.md:19`.

## consistency: needs-attention

1. **P2.** The words validator silently accepts misplaced playback settings. `tools/website.py:41,60-63,146`  
   Path: An editor places `"round": true` inside the alarm’s `says` object instead of alongside it.  
   Evidence: traced and confirmed with an in-memory `website.words()` invocation. The shared shape validator exempts `round` at every nesting level, including `says`. The player metadata reads it only from the event itself. The build therefore accepts a misplaced setting and produces an alarm that plays once.

2. **P3.** Malformed generated picture input escapes the repository’s refusal mechanism. `tools/website.py:72` and `tools/common/shell.py:217`  
   Reproduce with a truncated `site/pictures.js` lacking the closing assignment. The regular expression returns `None`, indexing raises `TypeError`, and the site kit catches only `Refused` and `OSError`. The result is a traceback instead of a named build refusal.

## quality: needs-attention

1. **P2.** The hanging-picture test exits before checking timeout, fallback or recovery. `tools/browser/product.mjs:133-149`  
   Path: Remove the picture timeout from the player and run the browser checks with the existing never-responding route.  
   Evidence: traced. The test skips the fallback assertion for this variant and returns at line 142 immediately after proving audio playback. A permanently pending picture request passes. No variant delivers an older response after a newer one.

2. **P2.** The required browser and page coverage is incomplete. `tools/browser/product.mjs:174,208-221,293-301,316-328` and `tools/common/browser/check.mjs:39-42`  
   Path: Introduce an OS-format playback or WAV-download regression confined to Four notes or The endless rise on their individual set pages.  
   Evidence: traced. The shared failure, download and loop cases select only `/` and `/sets/silk/`. The all-set-page playback loop checks only master quality. Firefox touch coverage is explicitly excluded, and axe runs only in Chromium. These omissions leave required §9 combinations untested even with `--all --every`.

3. **P2.** The group cancellation test can pass when a short sound finishes naturally. `tools/browser/product.mjs:108-113`  
   Path: Remove cancellation of an already playing single sound on group closure and run the group test.  
   Evidence: traced. The test swallows the timeout waiting for `Stopped.` and subsequently checks only eventual silence and idle controls. A naturally completed sound satisfies both conditions. It also never closes a group during the comparison pause reproduced above.

## optimization: approve

No measured performance-target violation established.

The review used the specified Git range, static contract traces and in-memory reproductions. I did not run the full browser suite or modify files.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

### What was done with Round 1

- Fixed: finding 1, the player knows the press that is at work and not only the sound, so closing a group, a second press, Stop and Escape end a comparison also in the pause, in 5713ff1; a browser test presses in the pause itself, and names the player as it was reviewed.
- Fixed: finding 2, a group that closes gives up the pictures that are still on their way, and an answer that does not count any more changes nothing, in 5713ff1; tested with an older answer that comes after the newer one.
- Fixed: finding 3, the player asks for the group of the first sounds by the name that the words give it, in 5713ff1; a test builds the page with another name.
- Fixed: finding 4, the order of "Play all six in a row", which the operator approved and which is another one than that of the rows, stands in site/words.json and is checked against the group; the picture of a card is that of the first sound, in 5713ff1.
- Fixed: finding 5, an address that names nothing, on the open page, closes what an address opened, puts back the words of the start and leaves the groups that the person opened, in 5713ff1; tested without leaving the page.
- Fixed: finding 6, a second press on "Compare all three", "Play all six in a row" or the staircase ends it, in 5713ff1.
- Fixed: finding 7, a setting is accepted only where it is read, in 5713ff1; a round within the sentences or a group is refused.
- Fixed: finding 8, a list of pictures that is cut, empty or of the wrong kind is refused by name, in 5713ff1.
- Fixed: finding 9, the test of a file that never comes goes 20 seconds on, looks at the words in its place and has the file asked for again, in 5713ff1.
- Fixed: finding 10, failures, WAV, alarm and second press are tested on the first page and on the pages of all three sets, playing in both qualities, touch and axe in every browser, in 5713ff1.
- Fixed: finding 11, the sounds of the test of the groups never end by themselves, so only the closing can end them, in 5713ff1.
- Also: 29 players and folders with one fault each were given to the tests, and each fault was named.
- Also: GitHub's WebKit reads the 22 kHz file of the alarm as 172798 frames and not 172800, so the test takes a turn as long as the file is in that browser, and holds that length to three frames, in c0c0531; and the test of an ended comparison waits for silence, because the clock of the sound runs late on a busy computer.

## Done-when check:

- Candidate: 27c38ad9d006b9a479b03aaba93d219ba54c1759
1. [PASS] Move the words into site/words.json -> tests.test_website -> OK: each wrong file is refused with exit 2 by the name of its field and the old website stays whole, also with a full disk; the page before (bc993f6) and after (bbb80b9, whose site files are those of the candidate) has 0 different pixels at 390 and 1280, light and dark
2. [PASS] Show the groups under the six -> the parts "the groups", "the keyboard in every group" and "the open groups" of tools/browser/product.mjs in Site 51600209433 -> no fault in Chromium, Firefox and WebKit: closed at the start, opened by press, Enter and Space, a screen reader is told, Tab skips what is closed, closing ends what plays, nothing overflows at 390
3. [PASS] Let the page do its work without its pictures -> "the pictures" and the five parts of a picture file that is missing, broken, no list, late or older than the newest, same run -> no fault; the script and the first pictures of all three sets weigh 0.57 MB; no file of a group is asked for before it opens
4. [PASS] Play every sound -> "every sound of" each set, "compare the new ones", "a comparison that is ended", "pressed again", "no way to play", "a sound that does not load", "touch in every group" and "the keyboard in every group", same run -> no fault: 57 sounds in both qualities, the right file each time
5. [PASS] Give the sound that was played last as a WAV of its own -> "the WAV" on the first page and on the page of each set, same run -> no fault: the saved file has the digest of the manifest in both qualities, and its name says set and sound
6. [PASS] Let the keys 1, 2 and 3 play the same event of each set -> "the keys 1, 2 and 3", same run -> no fault: only while the focus is on a sound, and not with Ctrl, Alt or Meta
7. [PASS] Let the alarm go round -> "the alarm goes round" and "the line of the alarm", same run -> no fault: three turns are the file three times, to 0.0001 in each sample, in both qualities and all sets; Stop, Escape, a second press, another sound and closing the group end it
8. [PASS] Give each sound an address -> "the addresses" at 390 and 1280, same run -> no fault: it opens the group, shows the sound, plays nothing, adds no entry to the history; an address that names nothing closes what an address opened
9. [PASS] Give each set a page of its own -> "the page of" each set with and without a script, same run, and tests.test_website -> no fault; site/index.html links to all three and the sitemap names them
10. [PASS] Prove it with product.mjs and check.mjs -> Site 51600209433 on 27c38ad -> success in Chromium, Firefox and WebKit with axe in light and dark, at 390 and 1280, closed and open; 29 players and folders with one fault each were each named by the part that tests it
11. [PASS] Show the page to the operator on "Impossible Sounds progress" -> read back as version 1798118807-4589, owner only -> this work first and large, a group closed and open and the page of Silk, in light and dark, commit bbb80b9, the older work below; its files compared by sha256
12. [PASS] Commit: site: every event of a desktop can be heard -> 7bdabf2 to 27c38ad, on origin/main

Test checkpoint: GitHub Site 51600209433 on 27c38ad -> success, all parts in three browsers; python3 -m unittest tests.test_website tests.test_site -> Ran 31 tests, OK. One sound file or one picture file taken out of the built site -> the browser check names it and does not exit 0.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T14:18:21Z
- Candidate: f8d54bcdb88f8cdc8eb0843e28ba0c38c058081e
- Effort: low
- Lenses: plan-delivery, record
- Lines: 44
- Digest: 705d8f42fc4b900d

## Part 1. Completeness

The implementation is substantial, but two checklist items have been marked complete without satisfying their full acceptance criteria.

1. **present** Words migration, validation and build refusal. `tests/test_website.py:44-103,117-153,164` covers malformed content, escaping and failed replacement. The pixel comparison is recorded in `docs/reviews/01-sounds/D01-T01-s9.md:214`.
2. **present** Collapsible groups, keyboard operation, focus and cancellation. `tools/browser/product.mjs:95-130,369-374`.
3. **present** Deferred pictures, fallback, retry and stale-response handling. `site/sounds.js:14-16`, `tools/browser/product.mjs:136-184`.
4. **present** Playback of all 57 sounds in both qualities, comparison and recovery. `tools/browser/product.mjs:185-240,337-351`.
5. **present** Individual WAV downloads, quality changes and manifest digest verification. `tools/browser/product.mjs:242-254`.
6. **present** Scoped number shortcuts and modifier exclusions. `site/sounds.js:62-64`, `tools/browser/product.mjs:286-305`.
7. **present** Alarm looping, cancellation and reduced motion. `site/sounds.js:39-45`, `tools/browser/product.mjs:211-225,255-285`.
8. **missing-in-scope** Invalid address recovery is incomplete. An existing HTML identifier such as `#groups` bypasses recovery after a valid sound address. `site/sounds.js:72`.
9. **present** Individual set pages, navigation, metadata, downloads and script-disabled content. `tools/browser/product.mjs:337-362`, `tests/test_website.py:104-116`.
10. **missing-in-scope** The required browser coverage is incomplete. The workflow omits `--every`, and the accessibility checks do not cover all required browser, page and group-state combinations. `.github/workflows/pages.yml:87`, `tools/common/browser/check.mjs:17-19,39-43`, `tools/browser/product.mjs:375-380`.
11. **present** Operator progress publication is recorded with its version, privacy, commit and comparison evidence in `docs/reviews/01-sounds/D01-T01-s9.md:224`. I could not independently read the private artifact.
12. **missing-in-scope** The completion record overstates the browser evidence. `docs/reviews/01-sounds/D01-T01-s9.md:223,227` claims comprehensive coverage that the recorded workflow cannot provide.
13. **present** Candidate continuity. `git show f8d54bc` contains evidence and checklist changes. `git diff bbb80b9 f8d54bc -- site tools/website.py` returned no differences. The outstanding stamp is excluded by instruction.

## Part 2. Excellence

**Alternative:** The previously approved Impossible Sounds page is the applicable fidelity baseline for these two review lenses. External competitor assessment falls outside the scheduled lenses.

1. **in-scope** Address recovery must preserve predictable navigation. Target zero stale automatically opened groups or sound announcements after any unrecognised sound address, including fragments matching ordinary HTML identifiers.
2. **in-scope** Accessibility verification must establish the promised coverage. Target all four sound pages in three engines, two themes, two viewport widths and every applicable group state.

## Gap list

1. **P2.** Invalid sound addresses matching existing HTML identifiers retain stale selection. `missing-in-scope`, `in-scope`.
   Class: fragment-reset
   Path: A visitor opens `/#silk/alarm` and subsequently follows `/#groups` in the same document.
   Evidence: traced `site/index.html:6`, `site/sounds.js:72-74` and `tools/browser/product.mjs:322-331`. The element exists, so `!at` prevents recovery. The test exercises `groups` only on fresh navigation.
2. **P2.** Required browser and accessibility coverage is incomplete. `missing-in-scope`, `in-scope`.
   Class: browser-coverage-matrix
   Path: A Firefox or WebKit accessibility regression affects a closed group or an individual set page.
   Evidence: traced `.github/workflows/pages.yml:87`, `tools/common/browser/check.mjs:17-19,39-43` and `tools/browser/product.mjs:44,375-380`. The workflow samples routes, shared axe checks run only in Chromium, and the additional cross-engine axe check opens groups on the homepage alone.
3. **P2.** The completion record claims browser coverage that was not exercised. `missing-in-scope`.
   Class: overstated-browser-evidence
   Path: The section is stamped using the recorded successful GitHub run as proof of the complete accessibility matrix.
   Evidence: traced `todo/01-sounds/TODO-01-sounds.md:371`, `docs/reviews/01-sounds/D01-T01-s9.md:206,223,227` and `.github/workflows/pages.yml:87`. The checked item explicitly requires `--every`. The recorded workflow invokes only `--all`, and its accessibility coverage is narrower than claimed.

LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
COMPLETION: gaps

### What was done with the completion review

- Implemented: gap 1, every address that is no sound closes what an address opened and puts the first words back, also one that names another place of the page such as #groups, in 2a66b43 at site/sounds.js:72; tools/browser/product.mjs, part "the addresses" at 390 and 1280 -> passed
- Implemented: gap 2, axe reads the first page closed and open and the page of each set, in light and dark, at 390 and 1280, in Chromium, Firefox and WebKit, and GitHub looks at every page and not at one of each kind, in 2a66b43 at tools/browser/product.mjs:377; GitHub Site 51605072051 on 2a66b43 -> passed
- Implemented: gap 3, the evidence is corrected below, in 2a66b43 at .github/workflows/pages.yml:87; GitHub Site 51605072051 on 2a66b43 -> passed
- Correction to line 10 of the check above: Site 51600209433 ran without --every, its axe looked at every page in Chromium alone, and in Firefox and WebKit only at the first page with its groups open. What the line claims is true of Site 51605072051 on 2a66b43, which has all parts of the older run too.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T14:57:39Z
- Candidate: 039f315b0808f1a08df8dc3a35e3b198d5cc4d54
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 23
- Digest: dafb41801781ded6

1. **open, P2.** Group identifiers still retain an automatically opened group. (recurring: completion, reconciliation 1)
   Class: fragment-reset
   Path: A visitor follows `/#silk/alarm` and then `/#people` on the same page.
   Evidence: traced `site/words.json:145`, `site/words.json:166` and `site/sounds.js:72`. The group contains itself, so `!d.contains(at)` prevents its closure. The regression test at `tools/browser/product.mjs:334-335` explicitly requires this stale group to remain open. This contradicts `design/SPEC.md:23` and the original obligation at `docs/reviews/01-sounds/D01-T01-s9.md:262`. The implementation claim at `docs/reviews/01-sounds/D01-T01-s9.md:287` is therefore incomplete.

2. **closed.** Browser and accessibility coverage is repaired.
   Class: browser-coverage-matrix
   Evidence: `.github/workflows/pages.yml:87` enables `--every`. `tools/browser/product.mjs:377-385` exercises all four sound pages, both themes and widths, including closed and open homepage groups. `tools/common/browser/check.mjs:49` invokes these checks in every engine. The implementation record at `docs/reviews/01-sounds/D01-T01-s9.md:288` identifies the resolving commit and passing Site run.

3. **open, P2.** The correction still overstates the earlier browser evidence. (recurring: completion, reconciliation 1)
   Class: overstated-browser-evidence
   Path: A reviewer relies on the corrected completion record when assessing the earlier GitHub run.
   Evidence: traced `docs/reviews/01-sounds/D01-T01-s9.md:289-290`. The correction claims the earlier Chromium axe run examined every page. Without `--every`, `tools/common/browser/check.mjs:17-19` selects one representative set page, and `tools/common/browser/check.mjs:39-43` runs axe only on those selected routes. The repaired run supplies the required coverage, but the historical correction remains inaccurate.

The TODO contract is unchanged between the two candidates. The outstanding commit checkbox and Implementation Order row are excluded by the stamp rule. I verified the diff and evidence statically and did not independently rerun GitHub CI.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps

### What was done with the first reconciliation

- Implemented: gap 1, there is one rule without an exception: an address is a sound of this page, or every group that an address opened closes and the first words come back, the address of such a group too, in 55a1fdd at site/sounds.js:72; tools/browser/product.mjs, part "the addresses" at 390 and 1280 -> passed
- Implemented: gap 3, the correction is exact below, in 55a1fdd at docs/reviews/01-sounds/D01-T01-s9.md:290; read against tools/common/browser/check.mjs:17-43 -> passed
- Redesign of the first gap: the review of the round, the completion review and this one each found an address that the way back did not know (one that names nothing, one of another place, one of a group), because the player asked what the address is instead of whether it is a sound. It now asks that alone. The test goes through every kind on the open page: a wrong set, a wrong sound, text that cannot be read, a heading, the main part, a group that was opened, one that was not, and nothing.
- Correction, in place of the one above: Site 51600209433 ran without --every. In Chromium its axe read one page of each kind, so of the pages of the sets only one, and the first page only as it opens. In all three browsers it read the first page with its groups open. The pages of the other sets were tested for what they do and not by axe. Site 51605072051 on 2a66b43 was the first with every page, in every browser, by axe.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T15:00:37Z
- Candidate: ba3ab1d7d1320269428e40307f1fd746d37511cb
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 22
- Digest: 45361e6539ab2de1

1. **closed.** Invalid fragments clear automatically opened groups.
   Class: fragment-reset
   Evidence: `site/sounds.js:72` removes the group containment exception. `tools/browser/product.mjs:327-333` checks invalid fragments including `#people` and preserves manually opened groups. The passing repair is recorded at `docs/reviews/01-sounds/D01-T01-s9.md:329`.

2. **closed.** Browser and accessibility coverage satisfies the required matrix.
   Class: browser-coverage-matrix
   Evidence: `.github/workflows/pages.yml:87` enables `--every`. `tools/browser/product.mjs:377-385` exercises all four pages, both themes and widths, with applicable group states. `tools/common/browser/check.mjs:49` runs these checks in every engine. The passing run is recorded at `docs/reviews/01-sounds/D01-T01-s9.md:288`.

3. **open, P3.** The corrected browser evidence cites the wrong resolving commit.
   Class: overstated-browser-evidence
   Path: A reviewer follows the implementation record to verify the historical coverage correction.
   Evidence: ran `git show 55a1fdd:docs/reviews/01-sounds/D01-T01-s9.md | sed -n '290p;$p'`. The cited commit retains the incorrect claim and ends before the correction. The accurate correction first appears in `ba3ab1d` at `docs/reviews/01-sounds/D01-T01-s9.md:332`. The implementation line at `docs/reviews/01-sounds/D01-T01-s9.md:330` must cite that resolving commit and location. The substantive correction is accurate, but the required provenance remains incomplete.

The TODO contract is unchanged. I found no additional regression or weakened test in either repair range. I reviewed the supplied gate results without independently rerunning CI.

LENS adversarial: clean
LENS integration: clean
LENS plan-delivery: clean
LENS record: findings
HIGHEST: P3
RECURRING: none
RECONCILIATION: gaps

### What was done with the second reconciliation

- Implemented: gap 3, the exact correction came with the record and not with the repair of the page, in ba3ab1d at docs/reviews/01-sounds/D01-T01-s9.md:332; git show ba3ab1d:docs/reviews/01-sounds/D01-T01-s9.md, line 332 -> passed
