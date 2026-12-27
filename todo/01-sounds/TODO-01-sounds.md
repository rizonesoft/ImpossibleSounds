---
schema_version: 1
id: sounds
domain: 01-sounds
status: active
title: "TODO-01 -- Impossible Sounds"
---

# TODO-01 -- Impossible Sounds

> **Goal:** The system sounds of Impossible OS are complete, proven and free to use, and are the same files wherever they are played.

> **Current state:** Measured 2026-12-23. Three sets (Four notes, the default; The endless rise; Silk) of six sounds each stand in `sounds/`, in two qualities, named by `manifest.json` and made by `source/`. The website with the page the operator approved (`site/`), the guides (`docs/`), the README made from the files, the drift check (`tools/drift.py`, every six hours on GitHub) and 15 tests are there. The site kit in `tools/common/` is a copy of the one in Impossible Icons. Nothing imports the sounds yet.

## Inputs

- Operator, 2026-12-23: a public repository for the sounds with the treatment of the other repositories, a website almost exactly as the preview page of the handover, drift protection, and imports by Impossible OS and every program.
- `design/SPEC.md`: the page and the rules of a sound.
- `docs/quality.md`: what a sound has to pass.
- Impossible OS `todo/09-desktop-shell/TODO-02-file-associations-resources.md` and `todo/10-platform-services/TODO-01-audio-system.md`: who plays them.

## Outcome

- Every moment a desktop can speak of has a sound in each set, or is silent for a written reason.
- Anyone hears, compares and takes the sounds on `sounds.impossibleos.co`, and can use them on Windows, Linux and the Mac.
- What Impossible OS and the programs play is the file that is here.

**Adjacency:** all=not-applicable (files and a website; nobody keeps records in it)

**Adjacency rationale:** No user data is kept here. The choice of a set is a setting of Impossible OS and is planned there.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Outside review of the first version | -- | [x] |
| 2 | §2 | Every sound remade from its generator and compared | §1 | [x] |
| 3 | §3 | Releases with a version and checksums | §1 | [x] |
| 4 | §4 | Map of all events a desktop has | §1 | [x] |
| 5 | §5 | Sounds for devices: connected, removed and failed | §2, §3, §4 | [x] |
| 6 | §6 | Sounds for power: low, critical and charging | §5 | [x] |
| 7 | §7 | Sounds for people and time: message, reminder and alarm | §6 | [x] |
| 8 | §8 | Sounds for answers: question, permission, screenshot and volume | §7 | [x] |
| 9 | §9 | Page for every event | §5, §6, §7, §8 | [x] |
| 10 | §10 | Sound scheme for Windows 11 | §3, §4, §11 | [x] |
| 11 | §11 | Sound theme for Linux desktops | §3, §4 | [x] |
| 12 | §12 | Alert sounds for the Mac | §3, §4, §11 | [x] |
| 13 | §13 | Rows of the family list and proof of every importer | §1 | [ ] |
| 14 | §14 | Picture for shared links on GitHub | -- | [ ] |
| 15 | §15 | Site kit that writes whole files and survives bad answers | §1 | [x] |
| 16 | §16 | Site kit that takes no answer that says two things | §15 | [x] |
| 17 | §17 | Site kit that takes no part of an answer and says why | §16 | [x] |
| 18 | §18 | Older website online again in one step | -- | [-] |
| 19 | §19 | Site kit that names what it could not take back | §17 | [ ] |
| 20 | §20 | Drift run that sums up what it went on with | §17 | [-] |

## 1. Outside review of the first version

> **Started:** 2026-12-24T02:03:47Z

The first version (2026-12-23) was built in one go: the website, the guides, the drift check, the workflows and the copy of the site kit in `tools/common/`. This section has it read by the pinned reviewer and repairs what it finds, before anything is built on it. Codex read all four new repositories once on 2026-12-23 (40 findings); the true ones about the code were repaired the same day and those about the plan are in the sections below, so this section reads the state after that.

**Corrected 2026-12-24:** `tools/common/` is a copy that `tools/drift.py` keeps equal to the one of Impossible Icons, so a fault there is asked of `impossible/icons` and never repaired here, where the next drift check would undo it; adopting the repaired kit is §15. Run 51441930481 met a real drift, so no planted one is needed on GitHub. WebKit needs system libraries that only an administrator can install on this computer, so the three browsers are proven by the job `build` of Site on GitHub, and Chromium and Firefox here. The plan review (a40408a) added the writers of sounds and of the Silk score, the whole of `site/` and all guides, the controls of the page, every row of `family.json`, the way back from the red test, and the check of non-Python repairs.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Review `tools/`, `site/`, `source/`, `tests/`, the guides and `.github/workflows/` with `scripts/review-dispatch.py`. Done when: the findings stand in `docs/reviews/01-sounds/first-version.md`.
2. Repair each true finding at its source. Done when: every blocking finding has a test that failed first.
3. Prove the workflows on GitHub at the repaired commit. Done when: `docs/reviews/01-sounds/first-version.md` names each run.

- [x] Give the reviewer the whole of `tools/`, `source/`, `tests/`, `site/`, `.github/workflows/`, `README.md` and the four guides that `family.json` names, by `scripts/review-dispatch.py --kind round --writer claude --prompt <file> --record docs/reviews/01-sounds/first-version.md`. Done when: a returned review stands there (a pass that returned none does not count) and each finding is marked true or false with its evidence. Cheaper substitute: a review of the last diff alone.
- [x] Look at every page of a fresh `build/site` at 390 and 1280 pixels, light and dark, with `node tools/common/browser/check.mjs build/site --every --pictures build/pictures`. Done when: the check exits 0, all pictures are looked at and each visible fault is a finding in `docs/reviews/01-sounds/first-version.md`. Cheaper substitute: the check alone, without looking.
- [x] Prove every control of `design/SPEC.md` in `tools/browser/product.mjs`: silence before a press, a picture and a row by mouse, keyboard and touch, the line that follows, the order of "Play all six" and "Compare all three", Stop, loudness, a sound that does not load and loads at the next press, the picture that stands still with "reduce motion", the switch of light and dark, and the contents and sizes of each ZIP. Done when: each has an assertion that fails when its handler in `site/sounds.js` is taken out. Cheaper substitute: a picture of the page.
- [x] Break each promise of `family.json` in a scratch clone, one row after the other: `identity`, `wallpapers`, `site kit`, `readme`, `sound files` (changed, deleted, unknown), `pictures`, `website` (with `--built`), `about`, `family` and `links`. Done when: `docs/reviews/01-sounds/first-version.md` shows for each the name and exit status, what `--repair` wrote, that nothing else changed, and a clean look afterwards. Cheaper substitute: reading the code.
- [x] Compare the WAV files and `manifest.json` both ways in `source/verify.py`, and name a missing file without a traceback. Done when: `tools/drift.py` names an unknown and a deleted sound in a test, and `--repair` leaves both for a person. Cheaper substitute: the test of `tests/test_sounds.py` alone.
- [x] Write only whole files, beside the place first and then replaced, through one function in `source/whole.py`, in `source/impossible_sounds.py`, `source/read_cloth.py`, `source/verify.py` and `tools/pictures.py`. Done when: a test lets each write and each replacement fail and finds the old file whole and no remainder. Cheaper substitute: a write that is only short.
- [x] Repair every finding of `docs/reviews/01-sounds/first-version.md` that is true at its source; send those in `tools/common/` with `helio ask impossible/icons`. Done when: each true finding names its commit and its check (Python, browser or workflow) that failed before, or its message and §15. Cheaper substitute: a list of faults for later.
- [x] Prove `.github/workflows/drift.yml` on GitHub: run 51441930481 for repair, tests, landing and publication, and a new run at the repaired commit when a repair changed `drift.yml`, `pages.yml` or `tests.yml`. Done when: `docs/reviews/01-sounds/first-version.md` names the run, its commit, the end of each job, the drift, the repair commit 8e29530 and the commit it published. Cheaper substitute: a run on this computer.
- [x] Prove that a red test holds the site back in `.github/workflows/pages.yml`: push one test that fails on purpose to `main`, wait at most 15 minutes for Tests and Site, and push the revert at once when both ended, one was cancelled or the time is over. Done when: `docs/reviews/01-sounds/first-version.md` names the red run of Tests, the run of Site without a build or a deployment, that `gh api repos/rizonesoft/ImpossibleSounds/deployments` knows no deployment of the red commit, and the green runs of the revert up to the job `proven`. Cheaper substitute: reading the condition of the job.
- [x] Commit: `review: faults of the first version repaired`

**Test checkpoint:** `bosun run -- python3 -m unittest discover -s tests` and `node tools/common/browser/check.mjs build/site --every` exit 0 on the final candidate, its Site run is green in three browsers, and the check of each repaired finding fails when its production change is reverted.

> **Verified:** 2026-12-24 | §1 | f5ec3b2867864d13211e26ce1900954c10387f3e
> **Review:** `docs/reviews/d01-t01-s1.json`

## 2. Every sound remade from its generator and compared

> **Started:** 2026-12-24T04:33:46Z

Nothing yet proves that the published WAV files are what `source/` makes. A generator that drifts from its files is found here, on every push.

**Measured 2026-12-24:** a remake of all 36 files took 77 seconds with two sounds at a time and gave every sample of the published files, with numpy 2.3.5 of Ubuntu, with the wheel of `requirements.txt`, and (24 files) with AVX-512 switched off. So the samples are compared for equality, with no tolerance. What follows the sound in a published file (the content credentials) is not made by the generator and is not compared.

The button of `pages.yml` publishes without waiting for the tests on purpose, as the file says, so the comparison holds back every publication but that one.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Let `source/verify.py --remake` make all sounds in a new folder of its own and compare them. Done when: their samples are compared and the folder is gone.
2. Run it with the measurements in `.github/workflows/tests.yml`. Done when: a drift makes the run red.

- [x] Remake with `python3 source/verify.py --remake`, after the usual look at the manifest, in a new temporary folder that is taken away again, so that no older file hides a missing one; `--remake four-notes/click` remakes that sound alone, for a quick look. Done when: 36 sounds agree, and a changed constant in `source/four.py` is named with exit 1 in a test that runs the generator. Cheaper substitute: a folder that somebody has to keep clean.
- [x] Compare every sample of both qualities, and leave out only what follows the sound. Done when: a test changes the last bit of one sample at the beginning, in the middle and at the end, left, right and in the OS format, and each is named; another length, another format, a missing and an unmentioned file are named; another tag at the end passes. Cheaper substitute: comparing lengths.
- [x] Name every failure of the computer in place of a traceback in `source/verify.py`: a generator that ends early, a full disk, a file or folder that cannot be read. Done when: a test has each end with exit 1 and a sentence, `sounds/` and `manifest.json` unchanged, and the next run in order. Cheaper substitute: a traceback that somebody has to read.
- [x] Take only known words in `source/verify.py`, whole and before anything is written, and `--remake` or `--write` but not both. Done when: a test with a manifest that is out of date sees exit 2 and the same bytes for a misspelt, a shortened and an unknown word beside `--write`, for both words in both orders, and for a sound that does not exist. Cheaper substitute: a misspelt option that passes as a clean look.
- [x] Keep numpy and pillow pinned in `requirements.txt`, and name that file in `docs/making.md` in place of the newest version. Done when: a test finds both pinned to one version. Cheaper substitute: the newest version of the day.
- [x] Remake, compare and run `python3 source/check.py sounds` in a job `sounds` of its own in `.github/workflows/tests.yml`, on Linux and on Windows, at the commit that `drift.yml` asks for. Done when: both end within 10 minutes with 36 equal sounds, a test finds the asked commit in every checkout of the file, and on this computer the remake succeeds and the comparison names a changed constant, a stopped generator ends the comparison, and `source/check.py` names a planted pop. Cheaper substitute: measurements run by hand.
- [x] Say in `docs/making.md` how to see that a remake is the published sound. Done when: the commands of the guide are run as they stand there. Cheaper substitute: a claim without a command.
- [x] Commit: `source: published sounds are what their generators make`

**Test checkpoint:** `bosun run -- python3 source/verify.py --remake`, `python3 source/check.py sounds` and `bosun run -- python3 -m unittest discover -s tests` exit 0, and the comparison fails when one generator constant is changed.

> **Verified:** 2026-12-24 | §2 | a63a8904e135e2cce01fd299c2864bc4c4e73da3
> **Review:** `docs/reviews/d01-t01-s2.json`

## 3. Releases with a version and checksums

Who installs or imports the sounds by hand needs one file with a version. A release on GitHub holds the archives, `SHA256SUMS` and the notes; the website offers the newest one. Importers go on naming a commit.

**Decided 2026-12-24:** the ZIPs are made with `archive` of the site kit, which gives the same bytes for the same files and the same zlib; another zlib may pack otherwise, so the files are made once, on GitHub, and `SHA256SUMS` belongs to them. The website keeps its own ZIPs of each quality; a release and the website are the same sounds, not the same ZIPs. `release.json` names the newest public release and is a copy of what GitHub says, so page and README never offer one that did not come to be. `drift.yml` renews it like every other copy, and `release.yml` starts it when a release is public. A `made` row of the site kit cannot say that nobody can say, so the check passes with a sentence when GitHub gives no answer, and Impossible Icons is asked for that word.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Build the archives with `tools/release.py`. Done when: two builds give the same bytes.
2. Publish with `.github/workflows/release.yml` on a version tag. Done when: the release and the website offer the same sounds.

- [x] Keep the version in `family.json` (`version`) and the notes in `CHANGELOG.md`, newest first, each as `## 1.0.0 (2026-12-24)` with at least one line. `python3 tools/release.py --check [tag]` ends with exit 1 and a sentence for: a version that is not three plain numbers, a missing or broken file, a tag that is not `v` and the version, and an entry anywhere in the notes that has another form, no text, no real date, or a number that is not lower than the one above it. Done when: a test has each of them, and notes with three entries pass. Cheaper substitute: a version typed by hand in three places.
- [x] Write `python3 tools/release.py --out <new folder>`: `impossible-sounds-<version>.zip` with the whole `manifest.json`, `impossible-sounds-<set>-<version>.zip` for each set with a manifest of that set alone, which is then its default, each with `LICENSE.txt` and the paths of the repository; `SHA256SUMS` over all; and `notes.md`. It builds beside the folder and renames at the end, so a run that is stopped leaves nothing under that name, and a folder that exists is refused. Done when: two builds of one commit are equal byte by byte; a test unpacks every archive and finds each path of its manifest with its size and digest, no other sound, no absolute path and no `..`; and a full disk in the middle leaves no folder and the next run works. Cheaper substitute: an archive GitHub makes of the whole repository.
- [x] Publish with `python3 tools/release.py --publish <tag> --from <folder>`: the names a release must have come from the manifest; a draft is made, every file is read back and compared with the one in the folder, the tag still names the commit that was built, and only then is it public. A draft of that tag by the workflow itself is taken away first, one by anybody else is refused, and a release that is public is read back and never changed. Done when: tests with an invented GitHub see that nothing becomes public after a failed upload, a missing, an unexpected and a changed file, a moved and a deleted tag, a foreign draft; and that a second run after a lost answer ends well with one release. Cheaper substitute: an upload that is not read back.
- [x] Run it from `.github/workflows/release.yml` when a tag `v*` is pushed, one run at a time: `--check` and that the commit is on `main`, then `tests.yml` at that commit, then build and publish at the same commit, then `drift.yml`. Only the job that publishes may write. Done when: a test holds the order, the rights and the commit of each job, and on GitHub a tag with a wrong version ends before the tests and leaves no draft. Cheaper substitute: publishing from this computer.
- [x] Keep the newest public release in `release.json` (version, date, address) with `python3 tools/release.py --newest [--write]`, as a row `release` of `family.json` before `readme`; show it in `README.md` through `tools/readme.py`, and on the front page as one sentence below the ZIPs, both from that file alone; without a release both say nothing. Done when: tests see the row in step, changed and repaired with the README, and passed with a sentence without an answer or with a broken one; and `tools/browser/product.mjs` finds the sentence with its version, date and address, reached by keyboard and as wide as the page at 390 pixels, in light and dark. Cheaper substitute: a link to the list of releases.
- [x] Say in `docs/making.md` how a release is made and what to do when one fails (raise the version, never move a tag), and in `docs/use.md` how to check one ZIP or all of them on Linux, Mac and Windows. Done when: the commands for Linux and Windows were run on files of the release, with a whole and a changed ZIP, and the one for the Mac is the documented one of `shasum`. Cheaper substitute: steps that only this section knows.
- [x] Commit: `release: archives with a version and checksums`

After the commit the tag `v1.0.0` is pushed. Published is: it can be downloaded without an account, `sha256sum -c SHA256SUMS` passes, its sounds are those of its commit, `Expand-Archive` of Windows unpacks each ZIP with the same digests, and page and README name it. `docs/reviews/01-sounds/D01-T01-s3.md` names the tag, commit and run.

**Test checkpoint:** `python3 -m unittest tests.test_release` exits 0 and fails when one byte of an archive is changed.

> **Verified:** 2026-12-24 | §3 | c5d8b39ca7daaedafff08ffbe2b11135b7c84009
> **Review:** `docs/reviews/d01-t01-s3.json`

## 4. Map of all events a desktop has

Windows, Mac and Linux play sounds for more than six events. This section writes down which of them Impossible OS has, which sound each gets, and which stay silent on purpose, so that no program ever uses a sound for the wrong thing.

**Read 2026-12-24:** Windows 11 (build 26300) has 72 events of its own in `HKCU\AppEvents\Schemes\Apps` (`.Default`, `Explorer`, `sapisvr`); the labels of other programs (CorelDRAW, Visual Studio) stay out. The freedesktop sound naming specification 0.2 has 125 names. Impossible OS plans six (`SOUND_STARTUP` to `SOUND_RECYCLE`, its section 09-desktop-shell/TODO-02 §7). A Mac has one alert sound that the person chooses, so it has no names to map.

**Decided 2026-12-24:** the name of a sound in Impossible OS is `SOUND_` and its name here in capitals with `_` for `-`, as the six are now and as C allows it, so nothing lists it twice. A sound that §5 to §8 make stands in `events.json` as planned until it is in `manifest.json`, so nobody is sent to a file that is not there. An event is therefore playable, planned or silent, and an importer plays nothing for the last two; on Linux a silent name gets an empty `<name>.disabled`, as the sound theme specification has it, so that no sound of another theme is heard in its place (§11). `tools/readme.py` of the site kit writes only `README.md`, so the page gets a tool of its own in the same manner.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Write the names of Windows and of the specification down as they are. Done when: each list names its source and version.
2. Write `events.json` and make `docs/events.md` from it. Done when: every name of both lists has its row, and both agree by a test.

- [x] Keep the names as they were read in `tests/names/windows-11.txt` (`Explorer/EmptyRecycleBin`, with the program) and `tests/names/freedesktop-0.2.txt`, each with its source, version, day and the command that reads it. Done when: the lists are written by those commands and not by hand, and a test holds the digest of each and counts 72 and 125. Cheaper substitute: the names that come to mind.
- [x] Write `events.json`: each event with a key of its own that a program names, a meaning in a sentence, its names on Windows and Linux, and either the sound it gets or the reason why it is silent; and the list `planned` of the 13 sounds that §5 to §8 make. Done when: every name of both lists stands in one row and only one; a test refuses a doubled or badly formed key, an empty meaning or reason, a row with neither or both of sound and reason, an unknown or doubled name, a sound that is neither in `manifest.json` nor planned or is in both, a sound that no event has, and two sounds with one name in Impossible OS; and it has a table of its own of which key gets which of the 19 sounds, so that a swap is named. Cheaper substitute: a table in the text alone.
- [x] Make the tables of `docs/events.md` with `tools/events.py --write` through `source/whole.py`, and look at them without it, as a row `events` in `family.json`. Done when: `tools/drift.py` in a copy names a changed meaning and repairs it, names a broken `events.json` and leaves the page as it was, a full disk leaves the old page whole, and planned, playable and silent events are told apart; a sound that comes into `manifest.json` while it is still planned is named, and in order again when it is taken out of `planned`. Cheaper substitute: a second list by hand.
- [x] Say in `docs/events.md` when a program plays a sound: name the event and never a file, one sound for one happening, silence for what the person just did and sees, clicks off unless the person wants them, never a sound as the only sign, and what to do when an event is planned or silent; with three examples of right and three of wrong. Done when: a test finds the key of each example in `events.json`, right examples with a sound and wrong ones with the rule they break, and the example of `docs/use.md` that plays a notification for a press of Save plays one for something that ended in the background. Cheaper substitute: a list without advice.
- [x] Show the page among the guides of the website through `family.json`, and link it from `docs/use.md`. Done when: a part of `tools/browser/product.mjs` goes from the guides and from "Use the sounds" to it by a press and counts its rows against `events.json`, and `tools/common/browser/check.mjs` passes at 390 and 1280 pixels, light and dark. Cheaper substitute: a page that only GitHub shows.
- [x] Tell `impossible/main` and `impossible/apps` with `helio tell` that events have names and where the map is, and show the finished page on "Impossible Sounds progress". Done when: both messages are sent, and the progress page is read back with the guide first, in light and dark, and its commit. Cheaper substitute: waiting until they find it.
- [x] Commit: `events: every event of a desktop has its sound or its silence`

**Test checkpoint:** `python3 -m unittest tests.test_events` exits 0 and fails when an event loses its reason or a name.

> **Verified:** 2026-12-24 | §4 | 26be3615f49c0375d61bb3276f335035bcb5dccd
> **Review:** `docs/reviews/d01-t01-s4.json`

## 5. Sounds for devices: connected, removed and failed

> **Started:** 2026-12-24T07:43Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T07:41:17Z; its review chain is kept as `docs/reviews/01-sounds/D01-T01-s5-chain1.md`.

A drive or a phone that is plugged in, taken out or not recognised. The six first sounds stay as they are, to the byte.

**Read 2026-12-24:** the events stand in lists of their own in `EVENTS` and `LEVEL` of `source/impossible_sounds.py`, `EVENTS` of `tests/test_sounds.py`, the table of `docs/use.md` that `source/verify.py` compares with `manifest.json`, and `EV` and `ORDER` of `site/sounds.js`. The generator calls a function by the name of the event, and `device-in` is no name of a function. `source/verify.py --write` renews numbers and adds no event. `source/check.py` and `tools/pictures.py` read the manifest already, and `source/check.py` reads loudness and length from `docs/quality.md`, but measures only events of the manifest, looks for notes only where it is told to, and passes over a tune without its file. The archives of the website take every sound of the manifest, and `tools/browser/product.mjs` expects six in each.

**Decided 2026-12-24:** `manifest.json` lists the events and `docs/quality.md` their loudness and length, and the generator reads both; `source/check.py` keeps a reader of its own, since it is there to see with other eyes. Connected is one step up, removed the same step down and softer, and failed begins three times on one note and does not arrive. `notify` of Four notes goes up and comes back in three notes, that of The endless rise climbs three, that of Silk is two pairs, and `error` is two steps of another kind; so a device is told apart by how many strokes it has and where they go, and not by loudness. In Four notes the step is im-POS, in The endless rise a step of the staircase, in Silk a thread through the cloth. Whether they please is for a person who listens: the operator hears them on "Impossible Sounds progress", and nothing here claims more than was measured.

**Order of a new event, decided 2026-12-24:** its name in `manifest.json`, its row in `docs/quality.md`, its use in `events.json` and out of `planned` there, all in one change; then `tools/events.py --write`, `source/impossible_sounds.py`, `source/verify.py --write`, `tools/pictures.py --write`, `tools/readme.py --write`. `docs/making.md` says it, and §6 to §8 follow it. `--write` never deletes: a file that the manifest does not name is named, and a person decides.

**Not here:** the approved page keeps its six sounds until §9 gives all of them a place at once, so that it changes once and not four times. The build begins after §3, because release 1.0.0 is the first 18 sounds; the 13 new ones come out together as 1.1.0 (§8).

**Phase:** 2
**Needs:** none
**Surface:** no
**Corrected 2026-12-24:** the threat model below is wider than the one of the first plan review, whose gap 4 asked for a full disk and for a file that Windows holds; the chain of that review is kept beside this one. The commits up to f40d247 already hold the three events and count 54 files; the 36 files named below are those of release 1.0.0. The environment is Python 3.13 with everything in `requirements.txt`, pillow too. `README.md` is written in place by the site kit, which belongs to Impossible Icons (§15): until that is repaired, `tools/readme.py` replaces the file whole itself, marked as a workaround. The three events alone are made into `sounds/`; a whole rebuild goes to another folder.

**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes. A run can end at any point: killed, on a full disk, or refused by Windows because a program holds a file; each file is then the old one or the new one, `source/verify.py` names what does not agree, and the same commands again put it right. People who may push here are trusted, but slip.

**Build order:**

1. Let every tool read the events of `manifest.json`. Done when: the 36 files of today come out the same, sample for sample.
2. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`, in a copy of the repository that has the three events. Done when: `source/check.py` has measured all 18 new files and each passes.
3. Bring them in by the order of a new event. Done when: 54 files match.

- [x] Read the events in `manifest.json` and their loudness and length in `docs/quality.md` from `source/impossible_sounds.py`, call the function of an event by its name with `_` for `-`, and let `source/verify.py --write` add the entry of an event whose files are there. Done when: `python3 source/verify.py --remake` passes with the 36 files of today; tests in a copy make every event in every set by that name, and name a set without the function, without a file, and an event without its row in `docs/quality.md`; and a file that the manifest does not name is still there after `--write`. Cheaper substitute: lists changed by hand in five places.
- [x] Let every step of the order be ended in the middle. Done when: tests in a copy end the generator between the two qualities, give `source/verify.py --write` a full disk and a file that cannot be replaced, and find each time a named failure, exit 1 for one that the program handles and exit 1 of `source/verify.py` after one that killed it, the other files as they were, `source/verify.py` naming what is not whole, and all right after the same commands again; and a run that ends before the pictures or before the README is named by `tools/pictures.py` and `tools/readme.py`, which `tools/drift.py` runs, the last command of the order. Cheaper substitute: trust in single whole files.
- [x] Make the table of files, names and uses in `docs/use.md` with `tools/events.py --write`: the events from `manifest.json`, the name as `SOUND_` and capitals, and the use from a list `uses` in `events.json` that holds the six sentences of today and one for each new sound. Done when: a test in a copy walks the whole order of a new event with a name that is in no list, now or later (`door-chime`), from the first change to a right `source/verify.py`; and a stale table, a missing use and a wrong name are each refused. Cheaper substitute: a row by hand.
- [x] Count the strokes in `source/check.py`: the starts of a sound by its sudden rises, and the note after each, in both qualities, against a list of each sound with a step or a tune. Done when: tests refuse a stroke that is missing, one too many, one held note in place of three, and the notes the other way round; a sound of the list without its file is a fault; and all right for the old sounds in the list. Cheaper substitute: looking for the right note at the right time alone.
- [x] Give `device-in`, `device-out` and `device-failed` a loudness and a length in `docs/quality.md` and a row in each table of `docs/sets.md`. Done when: `source/check.py` measures against those numbers and refuses a sound 3 dB too loud with the sentence on its loudness; removed measures softer than connected in every set, and a test refuses them equal and the other way round; and a test names a table of `docs/sets.md` that lacks a sound. Cheaper substitute: numbers in the code alone.
- [x] Make them in Four notes with `device_in`, `device_out` and `device_failed` of `source/four.py`: im-POS, POS-im, and im three times. Done when: they pass `python3 source/check.py sounds` with their strokes and notes. Cheaper substitute: one sound at another pitch or speed.
- [x] Make them in The endless rise with the same three functions of `source/rise.py`: D to F sharp, back, and D three times; a note sounds in every octave there, and the ear takes the shorter way, so a step stays below half an octave. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Make them in Silk with the same three functions of `source/silk.py`: F-C, C-F, and F three times. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Hold the six first sounds: `tests/older.sha256`, which `tests/test_sounds.py` reads, has the digests of the 36 files as release 1.0.0 has them. Done when: they are read from the `SHA256SUMS` and the archives of the public release, and one changed bit fails the test, also after `source/verify.py --write`. Cheaper substitute: trust in the manifest, which a rebuild renews.
- [x] Bring the three events in by the order above. Done when: `source/verify.py` counts 54 files, `tests/test_events.py` finds them playable, `tools/browser/product.mjs` takes what an archive of the website holds from the manifest (9 sounds in that of a set and a quality, 54 files in that of all) and still finds the page with its six in their order, and every count of sounds and files in `README.md`, the guides and the website is right. Cheaper substitute: files that the manifest does not name.
- [x] Publish them, once they are committed and pushed, on the operator's page "Impossible Sounds progress", which stays the one page and private. Done when: the page is read back with the new sounds first and large, in all three sets, with their commit, the older sounds below, and its nine new files are those of the commit; and it is looked at in light and dark. Cheaper substitute: a list of names.
- [x] Commit: `sounds: devices`

**Test checkpoint:** `python3 source/check.py sounds`, `bosun run -- python3 source/verify.py --remake`, `python3 -m unittest tests.test_sounds tests.test_events tests.test_source`, `python3 tools/drift.py` and `tools/browser/product.mjs` over a build (every file decoded, the six of the page played in their order, the archives) exit 0; `python -m unittest tests.test_sounds` does so on Windows too; and `device-in` in the place of `device-out` makes the first fail.

> **Verified:** 2026-12-24 | §5 | cd5d6aa343b39d036cd40adeb81ae61b6e0b12ea
> **Review:** `docs/reviews/d01-t01-s5.json`

## 6. Sounds for power: low, critical and charging

> **Started:** 2026-12-24T08:19:36Z

The battery is low, almost empty, or begins to charge. Low and critical have to be told apart without looking. The older sounds stay as they are, to the byte.

**Decided 2026-12-24:** low sinks three slow steps and rests; critical sinks the same three twice, each time in less than half the time that low takes, and louder; charging climbs, and does not sink. So the three are told apart by their strokes and their way, as §5 has it, and critical says the same thing as low, only more urgently. Critical has the loudness -20, one LUFS above `error` and above every other sound but `startup`, because the computer switches off within minutes; it is played once and does not repeat, and the window beside it says the same (`docs/events.md`: never a sound as the only sign). In The endless rise each step is smaller than half an octave, or the ear takes it the other way.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** as §5: Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes. A run can end at any point; each file is then the old one or the new one, `source/verify.py` names what does not agree, and the same commands again put it right. People who may push here are trusted, but slip.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`, in a copy of the repository that has the three events. Done when: `source/check.py` has measured all 18 new files and each passes.
2. Bring them in by the order of a new event (§5). Done when: `source/verify.py` counts 72 files.

- [x] Give `battery-low`, `battery-critical` and `charging` a loudness and a length in `docs/quality.md`, a use in `events.json`, their strokes and notes in `source/check.py` and a row in each table of `docs/sets.md`. Done when: the tests of §5 for a loudness, a missing row, a stroke too many and a sound in the place of another take the new ones too. Cheaper substitute: numbers in the code alone.
- [x] Make them in Four notes with `battery_low`, `battery_critical` and `charging` of `source/four.py`: si-POS-im; the same twice; im, si and the im above. Done when: they pass `python3 source/check.py sounds` with their strokes and notes in both qualities. Cheaper substitute: one sound at another pitch or speed.
- [x] Make them in The endless rise with the same three functions of `source/rise.py`: A, F sharp, D; the same twice; D, F sharp, A, D. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Make them in Silk with the same three functions of `source/silk.py`: C, A, F; the same twice; F, C, F. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Prove that low and critical are not taken for each other, nor charging for either. Done when: a test finds, in every set and both qualities, twice as many strokes in critical as in low, each of its two halves in less than half the time of low, critical louder as measured than every sound of its set but `startup`, each step of low going down and each of charging going up as §5 counts the ways; it names a slow second half, a critical that is as loud as `error` or softer, and each of the three in the place of another. Cheaper substitute: the word of the maker.
- [x] Bring the three events in by the order in `docs/making.md`. Done when: `source/verify.py` counts 72 files, the 54 older files are those of the commit before this section, held by digests in `tests/older.sha256` that a changed bit in a device sound breaks also after `source/verify.py --write`, the part of the downloads in `tools/browser/product.mjs` finds 12 sounds in the archive of a set and a quality and 72 files in that of all, the approved page has its six, `tests/test_events.py` finds the three playable, and every count in `README.md`, the guides and the website is right. Cheaper substitute: files that the manifest does not name.
- [x] Publish them, once they are committed and pushed, on the operator's page "Impossible Sounds progress", which stays the one page and private. Done when: the page is read back as private to its owner with the new sounds first and large, in all three sets, with their commit, the older ones below, and its nine new files are those of the commit; and it is looked at in light and dark. Cheaper substitute: a list of names.
- [x] Commit: `sounds: power`

**Test checkpoint:** `python3 source/check.py sounds`, `bosun run -- python3 source/verify.py --remake` and `python3 -m unittest tests.test_sounds tests.test_events tests.test_source` and the part of the downloads in `tools/browser/product.mjs` exit 0, and `battery-low` in the place of `battery-critical` makes the first fail.

> **Verified:** 2026-12-24 | §6 | 0f18bcc8234848a4908f49906195459facc9fb7d
> **Review:** `docs/reviews/d01-t01-s6.json`

## 7. Sounds for people and time: message, reminder and alarm

> **Started:** 2026-12-24T09:47Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T08:41:28Z; its review chain is kept as `docs/reviews/01-sounds/D01-T01-s7-chain1.md`.

A message, a reminder of the calendar, and an alarm or timer that goes on until it is stopped, so its end has to meet its beginning without a gap. The older sounds stay as they are, to the byte.

**Decided 2026-12-24:** the message is a quick turn, up a step and back; the reminder one note twice, half a second apart; the alarm eight notes in two groups of four, on a beat of 0.3 s. The alarm is one turn of 12 beats, 3.6 s to the sample, and the player repeats the file: the last note dies away inside its own rest, so the file begins and ends at zero as every other one, and no player can make a pop of it, also one that needs a moment to begin again. Laying the tail over the beginning was tried and refused: it needs a file that does not begin at zero, or it ticks at every turn. In The endless rise each turn climbs two octaves in steps below half an octave, and the next one goes on from there.

**Corrected 2026-12-24:** a pop is found by its own shape and not by the times of the list, which would have missed one beside a stroke that the list has wrong; the alarm has the loudness -21, one LUFS under critical, so that §6 stays true.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** as §5: Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes. A run can end at any point; each file is then the old one or the new one, `source/verify.py` names what does not agree, and the same commands again put it right. People who may push here are trusted, but slip.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`, in a copy of the repository that has the three events. Done when: `source/check.py` has measured all 18 new files and each passes.
2. Bring them in by the order of a new event (§5). Done when: `source/verify.py` counts 90 files.

- [x] Give `message`, `reminder` and `alarm` a loudness and a length in `docs/quality.md`, a use in `events.json`, their strokes and notes in `source/check.py` and a row in each table of `docs/sets.md`; the use of `notify` says that it is for a program or the system, and that of `message` that a person has written, in `events.json` and in the guide, and a test names the two when they are swapped. Done when: the tests of §5 for a loudness, a missing row, a stroke too many and a sound in the place of another take the new ones too. Cheaper substitute: numbers in the code alone.
- [x] Hold the turn of the alarm in `source/check.py`: exactly 172,800 frames in the master and 79,380 in the OS format, 3.6 s each, written in `docs/quality.md`. Done when: a test names an alarm that is one frame shorter and one that is one frame longer, in each quality, and finds in two copies laid end to end the 16 strokes of the list, each within 20 ms, and nothing sudden where they meet. Cheaper substitute: a length that is only a limit.
- [x] Look for a pop in the last quarter of a sound also when a stroke is there: a pop stands alone, with far less 6 ms before it and 6 ms after it, and a stroke dies away, so it is told by itself and needs no list; and the last twentieth has to be quiet altogether. Done when: a pop planted in the beginning of the last stroke, one 30 ms after it and one near the end of the alarm are each named in both qualities, and the alarms as they are pass; and both verdicts stay the same when the list of strokes is right, wrong or has no entry. Cheaper substitute: no look at the end of an alarm.
- [x] Hold what each says apart from its own list. Done when: a test over every set and both qualities finds, in the sounds as measured, the message going up a step and back to its first note, the reminder with one note and 500 ms between its strokes to 20 ms, and the alarm on its beat of 0.3 s; and names a message turned upside down and a reminder of 300 ms, also when their lists in `source/check.py` are changed with them. Cheaper substitute: the lists alone.
- [x] Make them in Four notes with `message`, `reminder` and `alarm` of `source/four.py`: si, the im above it, si; POS twice; the name im-POS-si-ble twice, the second time with voices. Done when: they pass `python3 source/check.py sounds` with their strokes and notes in both qualities, and a test finds the second name at least 2 dB stronger than the first in the band of the voices (200 to 500 Hz) and fails when the voices are left out. Cheaper substitute: one sound at another pitch or speed.
- [x] Make them in The endless rise with the same three functions of `source/rise.py`: F sharp, A, F sharp; A twice; D, F sharp, A, B, C sharp, E, F sharp, A. Done when: the same holds for that set, and a test of this section finds each of the eight steps of a turn going up by less than half an octave, the last one being that from its end to its beginning, 24 semitones in all, and names a step turned round and a last note that does not lead back. Cheaper substitute: the sound of another set.
- [x] Make them in Silk with the same three functions of `source/silk.py`: C, D, C; A twice; F, C, A, C and F, C, D, C. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Say in `docs/use.md` how a program repeats the alarm and stops it, with an example for a website that has a button to start and one to stop, one alarm at a time, and a sentence when it cannot play. Done when: the text of the example itself is run in Chromium and Firefox, goes round twice with its beats in step to 20 ms at the turn, and stops; and a stop while the file is still loading, a second start, a file that is not there, a connection that hangs before or in the file, a browser that refuses to play and a new start after each of these do what the guide says; and in a running browser the second turn is heard on its beat to 20 ms, and one that is 60 ms late is named. Cheaper substitute: a sentence that nobody ran.
- [x] Bring the three events in by the order in `docs/making.md`. Done when: `source/verify.py` counts 90 files, the 72 older files are held by `tests/older.sha256` with the digests of the commit before this section, and a changed bit in a power sound breaks it also after `source/verify.py --write`, `tests/test_events.py` finds the three playable, the part of the downloads in `tools/browser/product.mjs` finds 15 sounds in the archive of a set and a quality and 90 files in that of all, the approved page has its six, and every count in `README.md`, the guides and the website is right. Cheaper substitute: files that the manifest does not name.
- [x] Publish them, once they are committed and pushed, on the operator's page "Impossible Sounds progress", which stays the one page and private. Done when: the page is read back as private to its owner with the new sounds first and large, in all three sets, with their commit, the older ones below, and its new files are those of the commit; and it is looked at in light and dark. The alarm of each set was played there past its turn and ended with Stop, in a browser, from the page's own files. Cheaper substitute: a list of names.
- [x] Commit: `sounds: messages, reminders and the alarm`

**Test checkpoint:** `python3 source/check.py sounds`, `bosun run -- python3 source/verify.py --remake`, `python3 -m unittest tests.test_sounds tests.test_events tests.test_source` and the parts of the downloads and of the example in `tools/browser/product.mjs` exit 0, and an alarm that is one frame longer makes the first fail. `source/verify.py` names sounds and manifest that do not agree, `tools/drift.py` also the pictures, the guides and the counts, and a test ends the order of `docs/making.md` in the middle and begins it again.

> **Verified:** 2026-12-24 | §7 | dd5f07403d18ae71fb2acf5b93c0c014b940581e
> **Review:** `docs/reviews/d01-t01-s7.json`

## 8. Sounds for answers: question, permission, screenshot and volume

> **Started:** 2026-12-24T10:33:22Z

A question that waits, a program that asks for permission, a picture of the screen, and the short sound that says how loud it now is. The older sounds stay as they are, to the byte.

**Decided 2026-12-24:** the question climbs to the note just below home and stays there, open; permission is two low knocks and a higher note that stands, so nobody takes one for the other; the screenshot is two short clicks and no tune, at most 0.4 s; the volume is one short note in the middle of the loudness of the other sounds, because a very soft or very loud one would say something wrong about the rest. A question also stands for a warning (`docs/events.md`).

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** as §5: Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes. A run can end at any point; each file is then the old one or the new one, `source/verify.py` names what does not agree, and the same commands again put it right. People who may push here are trusted, but slip.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`, in a copy of the repository that has the four events. Done when: `source/check.py` has measured all 24 new files and each passes.
2. Bring them in by the order of a new event (§5). Done when: `source/verify.py` counts 114 files.

- [x] Give `question`, `permission`, `screenshot` and `volume` a loudness and a length in `docs/quality.md`, a use in `events.json`, their strokes and, but for the screenshot, notes in `source/check.py`, and a row in each table of `docs/sets.md`. Done when: the tests of §5 for a loudness, a missing row, a stroke too many and a sound in the place of another take the new ones too. Cheaper substitute: numbers in the code alone.
- [x] Hold what each says apart from its own list. Done when: a test over every set and both qualities finds, in the sounds as measured, the question going up and ending on the note one below the home note of its set, and still ringing 0.3 s later; permission with two equal knocks and a higher note; the screenshot between 0.2 and 0.4 s with two strokes at most 120 ms apart, each 20 dB down 90 ms after it began, so no tune is held; and one stroke of the volume; and it names each of them turned upside down, a screenshot of 0.1 s, one of 0.6 s and one of two held notes, also when the list in `source/check.py` is changed with it. Cheaper substitute: the lists alone.
- [x] Make them in Four notes with `question`, `permission`, `screenshot` and `volume` of `source/four.py`: si and the A below the high im; im-im-si; two pieces of wood; si alone. Done when: they pass `python3 source/check.py sounds` with their strokes and notes in both qualities. Cheaper substitute: one sound at another pitch or speed.
- [x] Make them in The endless rise with the same four functions of `source/rise.py`: A and C sharp; D, D, F sharp; two touches of glass; A alone. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Make them in Silk with the same four functions of `source/silk.py`: C and E; F, F, C; two touches of the thread; C alone. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [x] Prove that no two of the 19 sounds of a set are taken for each other. Done when: a test measures the strokes and the note after each of all 19 sounds in both qualities, finds for each of the 171 pairs of a set another number of strokes, another note, or a stroke at least 40 ms from its counterpart, and names a pair once that difference is taken away; no sound of one set has the spectrum of the same sound of another; and the volume lies within 6 LUFS of the middle one of the other 18 of its set, in each quality by itself, and 7 LUFS above and below are both named. Cheaper substitute: the word of the maker.
- [x] Bring the four events in by the order in `docs/making.md`. Done when: `source/verify.py` counts 114 files, the 90 older files are held by `tests/older.sha256` with the digests of the last commit of §7, taken before anything is made again, and a changed bit in the alarm breaks it also after `source/verify.py --write`, `tests/test_events.py` finds nothing planned any more, the part of the downloads in `tools/browser/product.mjs` finds 19 sounds in the archive of a set and a quality and 114 files in that of all, the approved page has its six, and every count in `README.md`, the guides and the website is right. Cheaper substitute: files that the manifest does not name.
- [x] Publish them for listening, once they are committed and pushed, on the operator's page "Impossible Sounds progress", which stays the one page and private. Done when: the page is read back as private to its owner with the new sounds first and large, in all three sets, with their commit, the older ones below, and its new files are those of the commit; and it is looked at in light and dark; each new sound was played there in a browser to its end; and the page asks the operator in one sentence to say what does not sound right, because no program can judge that (`docs/quality.md`). Cheaper substitute: a list of names.
- [x] Release 1.1.0 with all 13 new sounds, as `docs/making.md` says: `CHANGELOG.md`, `version` in `family.json`, the tag. Done when: the archives of the public release, taken without signing in, have right checksums and the sounds of the tagged commit; `tests/older.sha256` holds all 114 files as they are in it; and the website and `README.md` name it. Cheaper substitute: new sounds that only a clone has.
- [x] Commit: `sounds: questions, permission, screenshot and volume`

**Test checkpoint:** `python3 source/check.py sounds`, `bosun run -- python3 source/verify.py --remake`, `python3 -m unittest tests.test_sounds tests.test_events tests.test_source` and the part of the downloads in `tools/browser/product.mjs` exit 0, and `question` in the place of `permission` makes the first fail.

> **Verified:** 2026-12-24 | §8 | 919c62821764942dd477d0246db867bb9d8b7910
> **Review:** `docs/reviews/d01-t01-s8.json`

## 9. Page for every event

> **Started:** 2026-12-24T15:48Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T12:47:57Z; its review chain is kept as `docs/reviews/01-sounds/D01-T01-s9-chain1.md`.

The approved page was made for six sounds. It has to hold all 19 without becoming a long list, and stay the page the operator likes.

**Decided 2026-12-24:** the page opens as today, to the pixel, down to "Startup, side by side". Below it stand four closed groups (devices, power, people and time, answers), each one line with the names of its sounds; a press opens it, and inside each sound has the row that the six have: its use, three pictures, a sentence for each set, "Compare all three". Each set has a page of its own with all its sounds. The words of all sounds move from `site/sounds.js` into one file that the build reads, so a sound without its words stops the build. The pictures of the 13 new sounds are fetched when a group opens, so the page weighs at its opening what it weighs today.

**Two steps, decided 2026-12-24:** a press plays a sound, and a link that then stands in the row of controls, "Take this WAV", gives that very file in the quality that is chosen. So nothing is added to the page as it opens. **What a press does:** on a sound that plays or is still on its way it ends it; on another one it ends the first and begins the other; a group that is closed ends what plays in it. **On the page of a set** an address is `/sets/<set>/#<event>`, the keys 1 to 3 are not offered, because the other sets are not there, and each sound has a link to its row on the first page.

**Read 2026-12-24:** `site/pictures.js` holds all pictures and grows with every sound (0.4 MB with six in a set, some 1.5 MB with 19), and the page loads it whole. `site/sounds.js` holds the names, uses and sentences of six sounds, and a press on a sound that did not load asks for it again already. Keys of one letter or digit may only work where the focus is, or a person who speaks to the computer sets them off by accident (WCAG 2.1.4).

**Corrected 2026-12-24:** the round had gone out without the lens for the design, and the section without its design check. Both are made up for: the check named faults in the newer parts, which have a box of their own below, and plan, round and completion are read again. What the check found in the approved page (the word of the loudness and the contrast of the introduction at 390 pixels, the grid of the three texts) is the operator's to decide and stays as it is.

**Phase:** 2
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** hear any sound of any set and take it away in two steps.
**Treatment:** the approved page (operator, 2026-12-23): dark or light ground, one picture of the sound, quiet controls
**Chrome:** family header, three sets side by side, one row of controls, one event over three sets, downloads
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer; Chromium, Firefox and WebKit of today. One run writes at a time; a run killed at any point leaves the old files whole. The part of an address after `#` is input from anybody: only a set and a sound that the page has are taken from it, and it plays nothing. A picture or a sound may come late, broken or not at all. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Write the groups, the addresses, the keys and the pages of the sets into `design/SPEC.md`, for 390 and 1280 pixels. Done when: the six first ones stay in front.
2. Move the words into `site/words.json` with the page unchanged. Done when: the page of before and after are the same picture at 390 and 1280, light and dark.
3. Build the groups, then the addresses and keys, then the pages of the sets. Done when: the browser check passes.

- [x] Move the words into `site/words.json`: the groups, and for each sound its name, its use and a sentence for each set, Startup too; `tools/website.py` reads it, and `site/sounds.js` gets it, with the length of each sound, from the page. Done when: `tests/test_website.py` finds a build refused with exit 2, which is the status of the site kit for a refusal, the name of the field and the old website whole, for a file that is no JSON, a name that is there twice, a sound of the manifest without a group, in two, or without its name, its use or a sentence, an empty or a wrong kind of value, and words of a sound that the manifest does not have; a tag in a text is shown and not taken as one; a full disk and a refused replacement leave the old website whole as well; and the page before and after is the same picture, pixel by pixel, at 390 and 1280, light and dark. Cheaper substitute: 13 more rows in the script.
- [x] Show the groups under the six with `site/index.html`, `site/sounds.css` and `site/sounds.js`. Done when: the page opens with all four closed and, above them, as the approved one, pixel by pixel; one press, Enter or Space opens and closes one, and a screen reader is told which it is; what is in a closed one is not reached with Tab, the focus stays on its line, and what played in it ends; and nothing overflows at 390 pixels. Cheaper substitute: one list of all.
- [x] Let the page do its work without its pictures. `tools/website.py` puts those of the six in one file for each set, `/pictures/<set>-first.json`, the others in one file for each set and group, fetched when they are needed. Done when: before a group opens none of them is asked for, and the page's own scripts weigh no more than 0.6 MB; with a picture file that is missing, late or broken, the first one too, every sound plays, the place of the picture says that it is not there, and the next opening asks again; an answer that comes after a newer one changes nothing; and each picture on the page is that of its set and its sound, compared with `site/pictures.js`. Cheaper substitute: 1.5 MB for everybody.
- [x] Play every sound. Done when: each of the 57 plays in both qualities by a press in Chromium, Firefox and WebKit, the file that was played being the right one; "Compare all three" plays each event over the three sets in their order; a second press, also of the same key, ends a sound that plays or is still on its way, and nothing begins afterwards; a sound that is slow says so after a second, and one of which nothing or only half arrives is given up after a minute; a sound that did not load, and a browser that has no way to play or refuses, say so, leave the controls at rest, and the next press works; and touch and keyboard each play one of every group. Cheaper substitute: sounds that only the download has.
- [x] Give the sound that was played last as a WAV of its own, "Take this WAV" in the row of controls. Done when: it is not there before the first press; the file that a browser saves has the digest of the manifest for that set, sound and quality, also after the quality was changed; its name says set and sound; the row of controls names that sound beside it, also when it has ended, was stopped or did not load; this holds for all 57 in both qualities and after a comparison; and it is there also when the browser cannot play. Cheaper substitute: a ZIP with 19 of them.
- [x] Let the keys 1, 2 and 3 play the same event of the first, second and third set while the focus is on a sound, and move the focus with it. Done when: they do so in the six and in a group, do nothing anywhere else or with Ctrl, Alt or Meta held, and an open group says in one line that they are there, on a screen that is used with a mouse or keys. Cheaper substitute: the mouse alone.
- [x] Let the alarm go round in `site/sounds.js` until it is stopped, and once per set in "Compare all three". Done when: what the player gives out in three turns is, in both qualities and all three sets, the file itself three times, sample by sample, with nothing between; Stop, Escape, a second press, another sound and closing the group each lead to silence; the line in its picture begins again with each turn, and stands still with reduced motion; and the page says that it goes on until it is stopped. Cheaper substitute: a loop with a pause.
- [x] Give each sound an address, `/#<set>/<event>`. Done when: opening it, or changing it on the open page, opens its group, brings the sound into view and not under the row of controls, with the focus on it, says that a press plays it and plays nothing; after a press the address is that of the sound, without a new entry in the history; an address that names nothing here leaves the page as it opens; and Back and Forward go where they went. Cheaper substitute: one address for all.
- [x] Give each set a page of its own, `/sets/<set>/`, made by `tools/website.py`: its picture and idea, all 19 sounds in their groups with use, picture and sentence, its downloads, and the way to the other two. Done when: it plays, stops, takes a WAV and fails as the first page does; its words and downloads are there also without a script; the first page links to it; it has a title and a description of its own; and the sitemap names all three. Cheaper substitute: a filter on the first page.
- [x] Let every newer picture say what it is without its colour, as the design check of 2026-12-24 asks. Done when: in the groups and on the pages of the sets each picture shows its own set or sound and its own length on a dark ground, compared with the lists they come from, at 390 and 1280; the triangle is a square for as long as the sound plays; the loudness has its word on the pages of the sets at 390; the words beside the large picture stand below the wallpaper and lead to the downloads; a line above the groups says how many more sounds there are, counted; and `node tools/browser/approved.mjs build/site`, which builds the approved commit beside this one, finds the page above that line the same, pixel by pixel, at both widths in light and dark. Cheaper substitute: colours that one has to remember.
- [x] Prove it with `tools/browser/product.mjs` and `tools/common/browser/check.mjs --every`. Done when: all of the above is tested in Chromium, Firefox and WebKit on the first page and on all three pages of the sets; axe finds no fault in light and dark, at 390 and 1280, with the groups closed and open; and each new part names its fault when what it tests is taken away. Cheaper substitute: Chromium alone.
- [x] Show the page to the operator on "Impossible Sounds progress", once it is committed and pushed. Done when: the page is read back as private to its owner, with this work first and large, a group closed and open and the page of a set, in light and dark, the commit, and the older work below. Cheaper substitute: a link.
- [x] Commit: `site: every event of a desktop can be heard`

**Test checkpoint:** after a new build of the commit, `bosun run -- node tools/common/browser/check.mjs build/site --all --every` with two workers at most exits 0, with WebKit on GitHub, `node tools/browser/approved.mjs build/site` exits 0, `python3 -m unittest tests.test_website tests.test_site` exits 0, and the first fails when one sound file or one picture file is missing.

> **Verified:** 2026-12-24 | §9 | f2a717df778c0818ad22b63c1e3064546cb5da81
> **Review:** `docs/reviews/d01-t01-s9.json`

## 10. Sound scheme for Windows 11

> **Started:** 2026-12-24T20:16:56Z

Anyone can use the sounds in Windows today: one script puts a set into the list of sound schemes of the user, and takes it out again.

**Decided 2026-12-24:** the scheme has the same files as the Linux theme, 48 kHz, 16-bit and stereo, because every sound of Windows itself is 16-bit. All three sets go into the list, and `-Set` chooses one. The two names of the click stay empty, because Windows has no switch for them: the guide says how a person gives them the file. What `events.json` marks as `left`, such as a call, keeps the sound that the person has, and so does every event of another program: each of the three schemes carries the value that the person had, so that choosing another of them in the window of Windows loses nothing either. The files come from `tools/linux_theme.py` (§11), which reads and proves the conversion, so this section comes after that one. The script needs no administrator and never touches the execution policy: the guide starts it with the parameter that Windows has for a single run, and says what that means.

**Phase:** 3
**Needs:** windows-host
**Surface:** no
**Threat model:** Windows 11 with Windows PowerShell 5.1 and PowerShell 7, without administrator rights. The user's own scheme is input: it is kept and comes back. A run stopped at any point can be run again.

**Build order:**

1. Write `install/windows.ps1`. Done when: the scheme stands in the Sound settings of Windows.
2. Prove it in a registry copy, and for real on GitHub's Windows. Done when: the earlier scheme comes back exactly.

- [x] Write `install/windows.ps1 -Set <four-notes|endless-rise|silk>`: the files of all three sets to `%LOCALAPPDATA%\Impossible Sounds`, a scheme for each under `HKCU\AppEvents\Schemes`, the events from `events.json`, and `.Current` of each event for the set that was chosen. Done when: a test that works the events out of `events.json` by itself finds, in each scheme, each playable event with its file, each silent one and the two of the click empty, each that is `left` and each of another program with the value that the person had, also when that was empty or not there, and no event that this Windows does not have; each installed WAV is held against its master by the measure of §11; Windows lists the three schemes by their names and has the chosen one; and the test names an event left out, two that changed places and a call that is muted. Cheaper substitute: files that the user has to choose one by one.
- [x] Remember the scheme and every `.Current` value it replaces, with its kind and whether it was there, in a file that is whole on the disk before the first change, and put them back with `-Remove`. Done when: an export of the branch before the first install and after the removal is equal in a test, also after a second and a third install with another set; the file with the old values goes last, once every value was read back; and a second `-Remove` says that there is nothing and ends with 0. Cheaper substitute: setting the Windows default back.
- [x] Keep what is the person's own. Done when: tests show that a scheme or a folder of the same name that is not from here is refused and kept; a sound, a scheme and a copy of the scheme under another name that the person made since stay; files that any of them still names stay too, are named in the answer and still open, while all others go; and a file that the person put into the folder stays. Cheaper substitute: a folder that is emptied.
- [x] Refuse without a change, and leave no half scheme. Done when: tests show the branch and the folder untouched for a missing file, a changed one, a folder that cannot be written, a full disk, a WAV that Windows holds open and a key that may not be written, for `-Set` and for `-Remove`; a run that is killed at each step is put right by the same command again, or by `-Remove`, with the values from before still known; and no word, a wrong set, both commands at once and a word too many each answer with a sentence that says what to write, end with 1 and change nothing. Cheaper substitute: half a scheme.
- [x] Test it in `tests/test_windows.py` against a registry branch, a folder and a store of its own, never those of the person, in Windows PowerShell 5.1 and in PowerShell 7. Done when: `HKCU\AppEvents` and `%LOCALAPPDATA%\Impossible Sounds` are the same before and after a run that succeeds, one that fails and one that is killed; the script has no way to them when it is called by a test; and the test for real refuses to start anywhere but on GitHub. Cheaper substitute: a test that changes the sounds of this computer.
- [x] Prove it for real on GitHub's Windows 11, whose account is nobody's, without administrator rights and in both PowerShells. Done when: in and out again leaves `HKCU\AppEvents` equal; each of the three schemes is chosen once in the sound window of Windows itself, after which the `.Current` of every event that the window shows is the one that the script would have set, with calls, speech and other programs as they were, and the events that Windows leaves out of the window are the ones that the page names (Corrected 2026-12-24: Windows marks signing in and out and the alarms with `ExcludeFromCPL`, and its window does not change them); Windows opens and plays each file that is named; and a missing runner or window is a failure. Cheaper substitute: the registry read back alone.
- [x] Put `impossible-sounds-windows-<version>.zip` into the release: `tools/release.py` builds it, `SHA256SUMS` has it, and `tests/test_release.py` holds what is in it. Done when: a release without it and one with a file changed are named, the public ZIP is read back with its checksum, and it passes the proof on GitHub's Windows 11. Cheaper substitute: the ZIPs of the sets, which are for programs.
- [x] Write `docs/windows.md`, from the download to the first sound and out again, with the click for both of its events and how to take it back, and with what the parameter for a single run of a script means; lead to it from `docs/use.md`, the README and the release. Done when: a test takes the commands out of the page itself and runs them on GitHub's Windows 11 in both PowerShells from the ZIP, marked as a download; the lasting execution policy is the same before and after; and every way to the page and to the ZIP answers. Cheaper substitute: a script without a page.
- [x] Commit: `install: sound scheme for Windows 11`

**Test checkpoint:** `python3 -m unittest tests.test_windows` exits 0 on Windows, locally and on GitHub, and fails when `-Remove` leaves one value behind or a call is muted.

> **Verified:** 2026-12-25 | §10 | 65cb793e4d190eaa4348226b07825c15fe86dff7
> **Review:** `docs/reviews/d01-t01-s10.json`

## 11. Sound theme for Linux desktops

> **Started:** 2026-12-24T17:33:08Z

Linux desktops share one form for sound themes. A set becomes a theme there, with the names of the freedesktop sound naming specification.

**Decided 2026-12-24:** libcanberra, which plays the sounds of GNOME and KDE, refuses a WAV of 24 bits ("Operation not supported", tried in Ubuntu 26.04 and Fedora 43). The theme therefore has files of its own, 48 kHz, 16-bit and stereo, made from the masters by arithmetic. Its `null` driver opens no file and says yes to every sound, so the proof uses the ALSA driver, which writes what it plays into a file. All three sets come in one archive, and each is a theme of its own that a person chooses by name. `install.sh` in the archive puts them in, chooses one in the settings of GNOME (`org.gnome.desktop.sound theme-name`) and KDE (`kdeglobals`, `Sounds`, `Theme`), remembers what was chosen before, and takes everything out again. It never switches event sounds or the click on: it says where that is.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** GNOME and KDE on a current Ubuntu and Fedora, installed for one user without root. File names come from `events.json` only.

**Build order:**

1. Build the themes and their archive with `tools/linux_theme.py`. Done when: `index.theme` is valid and every file is one that libcanberra reads.
2. Write `install/linux.sh`. Done when: what was there before stands there again after `--remove`.
3. Play the events in containers of Ubuntu and Fedora, through the settings of GNOME and KDE. Done when: each named event plays its file.

- [x] Write `tools/linux_theme.py`, which makes `impossible-<set>/` with `index.theme` (`Inherits=freedesktop`) and `stereo/<name>.wav`, names from `events.json`. Done when: a test that works the names out of `events.json` by itself finds every playable event with a freedesktop name as a file, every silent one as an empty `<name>.disabled`, a planned one as neither, one that `events.json` leaves to the system (a call, speech, the test of the loudspeakers, the camera, games) as neither, because a theme may not mute a call, and nothing else, in each set; names that share a sound are links to one file inside the same folder; and it names a missing file, a link that leads nowhere or out of the theme, a missing `.disabled`, a file too many and two names that changed places. Cheaper substitute: our own file names.
- [x] Give the theme files that libcanberra reads: 48 kHz, 16-bit, stereo, from the masters. Done when: a test that reads master and file by itself finds the same number of frames, left as left and right as right, and no sample more than half a step of 16 bits away; it names a file that is one frame short, one with the sides changed and one that is a step too loud; and GitHub makes the same bytes on Linux and on Windows. Cheaper substitute: the masters as they are, which stay silent.
- [x] Write `install/linux.sh`, `install.sh` in the archive: `sh install.sh <set>` and `sh install.sh --remove`. Done when: tests in a home of their own show that it checks every file by its checksum before anything is changed, copies beside the old theme, checks the copy and only then changes the two; a damaged file, a folder it may not write, a full disk and an end by a signal leave the theme that worked and its setting, and the same command then succeeds; a folder of the same name that is not ours is refused and kept; an older version of ours is replaced; the setting from before is kept over a second and a third install; `--remove` gives back each setting that is still ours, leaves one that the person chose since, and takes away nothing that it did not bring; files and settings before the first install and after the last removal are equal. Cheaper substitute: commands to copy from a page.
- [x] Prove in containers of Ubuntu 26.04 and Fedora 43 (`tests/linux/`) that every name plays our sound. Done when: `canberra-gtk-play -i <name>` for each name of each set gives, through the ALSA driver that writes into a new file each time, the samples of our file for that name; a disabled name answers "Sound disabled" and writes nothing; a name that is left to the system plays the file of the freedesktop theme; a name that we have not plays the file of the freedesktop theme; a file of 24 bits answers "Operation not supported"; and a missing Docker, image or program is a failure and never a test that was left out. Cheaper substitute: the theme only looked at, or the `null` driver, which opens no file.
- [x] Prove the choice with programs of the desktops, in both containers. Done when: after `install.sh <set>` for each set in turn, a new session reads the setting back, a GTK program that gets it from the settings service of GNOME and `kdialog --error` of KDE each play the file of that set and not of another, with no theme named on the command line; both are silent when the person has switched event sounds off; and a GTK button makes no click until the person has switched `input-feedback-sounds` on, and then ours. Cheaper substitute: any sound that is heard.
- [x] Put `impossible-sounds-linux-<version>.tar.gz` into the release: `tools/release.py` builds it with its links, `SHA256SUMS` has it, and the look at the public files opens it. Done when: `tests/test_release.py` names a release without it, with a link that leads out and with a file changed, and the archive taken from the public release passes the proof in both containers. Cheaper substitute: the theme in the archives of the sets, which are for programs.
- [x] Write `docs/linux.md` for GNOME and KDE, from the download to the first sound and out again, with where event sounds and the click are switched on, and lead to it from `docs/use.md`, the README and the release. Done when: a test takes the commands out of the page itself and runs them in both containers, and after the last one no file and no setting of ours is left. Cheaper substitute: a link to the specification.
- [x] Commit: `install: sound theme for Linux`

**Test checkpoint:** `python3 -m unittest tests.test_linux` exits 0 on Linux and Windows, `bosun run -- python3 tests/linux/prove.py` exits 0 for both containers, and each fails when one name of `events.json` has no file.

> **Verified:** 2026-12-24 | §11 | 05ce039f0eeaa411d8db149b522b3561184f8882
> **Review:** `docs/reviews/d01-t01-s11.json`

## 12. Alert sounds for the Mac

> **Started:** 2026-12-24T21:00:59Z

macOS lets a person choose one alert sound from `~/Library/Sounds`. The short sounds are offered in the form it takes.

**Decided 2026-12-24:** a Mac has one alert sound for the whole system, no theme, so nine files are enough: notification, error and message of each set, named as a person reads them in the list, such as `Impossible Silk Message.aiff`. They have the 16 bits of `tools/linux_theme.py` (§11), so this section comes after that one. The section also faces what stands outside its threat model above: macOS as GitHub has it, where a person may have files of their own in that folder, a copy that breaks off, no room and no right to write. The names begin with "Impossible", the page copies with `rsync --ignore-existing`, which never writes over a file and leaves no half one under its name (Corrected 2026-12-24: it was `cp -n`, which leaves half a file when it breaks off), and a second run of the same command finishes a copy that broke off. Apple's guide says how the alert is chosen, and Apple's description of `NSSound` says that `~/Library/Sounds` is looked through. **Corrected 2026-12-24: the page copies into a folder of its own among the caches and then moves whole files with `mv -n`, because rsync leaves a hidden half when it breaks off.**

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Make AIFF files with `tools/mac_sounds.py`. Done when: their samples equal those of the 16-bit files.
2. Write `docs/mac.md`. Done when: it says where the files go.

- [x] Write `tools/mac_sounds.py`: 16-bit AIFF, 48 kHz and stereo, of the notification, error and message sound of each set. Done when: a test that reads AIFF by itself finds each of the nine with the samples of the 16-bit file of the same sound, left as left, with its number of frames and its rate; no other file is there but the licence; the ZIP is held by a list of its nine names and their sounds that the test has itself, and one that is missing, too many, twice, wrongly named or outside its folder is named; `file` names each AIFF; and it names a sample that differs, sides that changed, a wrong rate and two sounds that changed places. Cheaper substitute: WAV files with another ending.
- [x] Prove them on GitHub's Mac (`tests/mac/`). Done when: `afinfo` reads each file with its rate, sides and frames, `afconvert` gives back its samples, and from `~/Library/Sounds` the system finds each by its name with `NSSound` and plays it to its end; it stands in the list of System Settings and can be chosen there, is read back as the alert of the system after a new sign-in or restart of the service, and is what the system then plays as its alert; the samples are held against the masters on the Mac itself, where one changed sample and two sounds that changed places are named; a file that is not AIFF inside is named; and a missing runner is a failure. Cheaper substitute: the word of `file` on Linux.
- [x] Put `impossible-sounds-mac-<version>.zip` into the release: `tools/release.py` builds it, `SHA256SUMS` has it, and `tests/test_release.py` names a release without it or with a file changed. Done when: the proof on the Mac stands before the publishing step in `release.yml`, and a test of the workflow names a release that does not wait for it; `CHANGELOG.md`, `version` and the tag make the release; and the public ZIP, taken without signing in, has its checksum and passes the same proof. Cheaper substitute: files that only a clone has.
- [x] Write `docs/mac.md`: the download, the folder, choosing one, taking them out, and what a Mac does not offer (a sound for each event); lead to it from `docs/use.md`, the README and the release. Done when: the steps agree with Apple's own pages, which are linked and answer; the commands to copy and to take out, which the page has beside the way with the mouse, are taken out of it by the proof, which fails when it finds none; run on the Mac, they put all nine into a folder that was not there and into one that has files, keep a file of the same name, finish a copy that broke off, and afterwards the folder is as it was; the page says to choose another alert first and that the Mac is silent otherwise, and the proof shows that silence, and that the command to take them out gives the Mac its own alert back. Corrected 2026-12-24: the plan thought that macOS has an alert without the chosen file, and the first run on a Mac showed that it has none. Cheaper substitute: steps from memory.
- [x] Commit: `install: alert sounds for the Mac`

**Test checkpoint:** `python3 -m unittest tests.test_mac` exits 0 on Linux and Windows and fails when one sample differs, and the proof on the Mac exits 0.

> **Verified:** 2026-12-25 | §12 | d0cfe54fef15534778c8b9583703718d6e8232b8
> **Review:** `docs/reviews/d01-t01-s12.json`

## 13. Rows of the family list and proof of every importer

Impossible SDK keeps the list of what every repository of the family takes from the others (`tools/family_sync.py`, `site/family.json`). This repository has its rows there, and here the website says who uses it and at which commit. Nothing imported these sounds before: it waits until Impossible OS has taken its first set.

**Phase:** 1
**Needs:** third-party
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Read the rows of this repository in Impossible SDK's `site/family.json`. Done when: each row is answered here.
2. Show the importers on the website. Done when: the page names each with its commit.

- [ ] Compare the rows of `../SDK/site/family.json` about this repository with `family.json` here. Done when: a row that names a file which is not here is a fault of `tools/drift.py`. Cheaper substitute: a list kept twice by hand.
- [ ] Read in each importer which commit of the sounds it has, and compare its files with that commit in `tools/drift.py`. Done when: a changed copy in an importer is found in a test and sent to its owner with `helio ask`. Cheaper substitute: trusting the commit it names.
- [ ] Write the page `docs/who-uses-them.md` with the importers, made by `tools/readme.py`. Done when: each stands there with its commit and how far it is behind. Cheaper substitute: a list written once.
- [ ] Read which of these sounds Impossible OS has imported first, and prove each file against its pinned commit. Done when: `docs/who-uses-them.md` names the set, the commit and the six files, all equal. Cheaper substitute: the promise of a plan.
- [ ] Commit: `family: every importer named and proven`

**Test checkpoint:** `python3 tools/drift.py` exits 0 and names each importer; a planted change in a copy makes it fail.

## 14. Picture for shared links on GitHub

GitHub has no way for a program to set the picture that is shown when somebody shares the repository. The operator uploads it once.

**Phase:** 99
**Needs:** operator
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Open Settings, General, Social preview of the repository on GitHub and upload `identity/social-preview.png`. Done when: a shared link shows it.

- [ ] Upload `identity/social-preview.png` under Settings, General, Social preview. Done when: `https://github.com/rizonesoft/ImpossibleSounds` shows it as `og:image`.
- [ ] Commit: `notes: picture for shared links set`

**Test checkpoint:** `curl -s https://github.com/rizonesoft/ImpossibleSounds | grep -c 'repository-images'` prints 1 or more.

## 15. Site kit that writes whole files and survives bad answers

> **Started:** 2026-12-25T16:05Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T04:21:02Z; its review chain is kept as `docs/reviews/01-sounds/D01-T01-s15-chain1.md`.

`tools/common/` belongs to Impossible Icons and stands here as a copy. It wrote `README.md` and `family.json` in place, and an answer of GitHub that is not JSON ended the whole drift check in place of making its row unreachable. The owner repaired that at `2f8b51568537e76608cd8152c4629fa549bde933`, `ac15655e716ea3ff76dedbe07aae3d60cee29d3a` and `3e10919f9f014798f5051920fe85dfb0821852c6`; this section takes the repaired kit, joins it to the workflows here and proves it here.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk or a refused replacement leaves each old file whole. Files of other repositories and answers of GitHub are input from outside, may be cut off, malformed or missing, and are checked before use.

**Corrected 2026-12-25:** Impossible Icons closed the four requests of this repository (1798078785818285-a05278, 1798079822149108-db1341, 1798088641796309-bc03b7, 1798128430702616-6df4a3) and asked for the copy (1798171552837422-9a8e52). The kit has parts that the workflows and programs here have to use, so items for them are added. The Need stays: at `2f8b515` an answer that is right JSON and incomplete still makes a row "changed" and not "unreachable" (`about` with topics that are null or no list of words, `values` without its values, `family` with one member that is not whole), which the second item asks for. That is asked of Impossible Icons again; everything else is built.

**Corrected 2026-12-25 (after the answer of the owner):** Impossible Icons answered 1798173269430168-405e4b with the kit at `ac15655e716ea3ff76dedbe07aae3d60cee29d3a` and asked for it (1798176656045251-536953), so step 1 names that commit and the Need, `third-party` until now, is gone. The second item asked for "unreachable" in each of the five kinds for a malformed, cut off or incomplete answer. Its owner decided two of those cases otherwise, and the item says so now: a file of `values` or `family` that is whole JSON and lacks something was committed like that, so waiting mends nothing and a person has to look, which "changed" brings about and "unreachable" would hide for a day. A website that serves another page has answered: it is not the built one and is published again. In every one of these cases no file changes here, as before.

**Corrected 2026-12-25 (the final kit):** the build began before at 2026-12-25T05:37Z. Impossible Icons stamped the kit and asked for it (1798212191908673-9d78cb), so step 1 names `3e10919f9f014798f5051920fe85dfb0821852c6` in place of `ac15655e716ea3ff76dedbe07aae3d60cee29d3a`. A repair looks at each file once more right before it is replaced, and a generator runs in a copy of the folder, so a made file is written only when git has the old one as it is. No item changed; the folder of `test_the_row_of_family_json` had to become a repository.

**Corrected 2026-12-25 (after the plan review):** three items ask for more than they did: a draft whose time is no time, a list of test runs that is not whole, and what a red check leaves on GitHub. The two faults that the review found in the kit itself are asked of its owner (1798215072848040-cc2ca7) and stand in §16. The round found three more there (1798215344905280-bf5e98): a list of files that contradicts itself, a type that is a list, and the word `null`, which the second item called JSON of another kind; it names a list now and leaves `null` to §16.

> **Resolved:** ambiguous answers, `null` and names that cannot be written, in the kit of Impossible Icons -> XREF: D01 T01 §16, stamped 2026-12-27

**Build order:**

1. Take `tools/common/` of Impossible Icons at exactly `3e10919f9f014798f5051920fe85dfb0821852c6`, and no other row with it. Done when: `git ls-tree -r` names the same modes, digests and paths in both repositories.
2. Join it to `tools/release.py`, `.github/workflows/` and `tools/browser/product.mjs`. Done when: the tests of `tests/test_release.py` and `tests/test_drift.py` named below pass.
3. Prove it with the kit's own tests in `tests/test_site.py` and with the real `tools/drift.py` in `tests/test_drift.py`. Done when: each test below runs here.

- [x] Take the kit whose `tools/common/readme.py` and `tools/common/drift.py` replace whole files. Done when: a test lets the write of `README.md`, `family.json` and a copied file fail and finds the old one whole, with its mode and no part left beside it; writing in place in any of the three makes a test fail. Cheaper substitute: the message of the owner that it is done.
- [x] Take the kit whose `tools/common/drift.py` calls a row unreachable when nobody can say, and "changed" with nothing repaired when the owner committed something that lacks a part. Done when: tests in `tests/test_drift.py` run `drift.py --repair --built <folder> --report <file>` on a repository with a row of each kind. No answer, HTML, an empty one, JSON that is cut off, a list where an object belongs and bytes that are no text make `copy`, `values`, `family` and `about` unreachable, and no answer makes `live` unreachable; so does an answer of GitHub about its box with topics or words of another type or without one of them. `values` without its values and `family` with a member that is not whole are "changed", with a sentence and nothing repaired. In all of them every local file is as it was and a row that is in step is still looked at. Cheaper substitute: one test for one row.
- [x] Take the kit whose `tools/common/shell.py` leaves the website at its place when a build is killed. Done when: a test ends the process at each step that changes a file and finds the old website or the new one whole under its own name, and the next build works. Cheaper substitute: the old one whole in a folder beside it.
- [x] Take the kit's repairs of the other findings that `docs/reviews/01-sounds/first-version.md` sent to its owner. Done when: a table in `docs/reviews/01-sounds/D01-T01-s15.md` names for each its commit in Impossible Icons and its test, and what is not repaired is asked of its owner again or has a section. Cheaper substitute: a kit that is only newer.
- [x] Let `newest()` in `tools/release.py` refuse a release whose fields have the wrong type, and `renew()` end with 75 (`os.EX_TEMPFAIL`) when nobody can say which release is the newest. Done when: `test_the_row_of_family_json`, begun with a known release, finds the row `release` unreachable for no answer, no JSON, an object, a release without flags, one whose `tag_name` is a list and a draft whose time is a list, `release.json` as it was and the row `readme` in step; an empty list stays the right answer before the first release. Cheaper substitute: a sentence beside the exit code 0, as today.
- [x] Read the answers that decide what is published with `tools/strict.py`: the list of releases in `tools/release.py` and `site.json` in `.github/workflows/pages.yml`. Done when: tests refuse two documents, a name that stands twice, a number that JSON does not have and deep nesting; `newest()` refuses one release or one tag that is two things, the same page twice and a list without an end; and `renew()` never goes back from a version that was public. Cheaper substitute: `json.loads` and `jq`, which take the last of two.
- [x] Let the job `propose` in `.github/workflows/drift.yml` ask `tools/common/repairs.py` of the commit it started from, with the patch in the index only. Done when: tests in `tests/test_drift.py` run the step against a repository: a repair of a row is proposed; one that touches a workflow or changes the rows of `family.json` ends with a fault and no branch, also when it brings a `repairs.py` that allows it. The kit itself is a row, so a newer `repairs.py` of the owner is a right repair (operator: repairs of the kit land by themselves after the tests). Cheaper substitute: a test that looks for the words in the file.
- [x] Let `.github/workflows/pages.yml` say `proven` when the commit was read back, and give the job `issue` of `.github/workflows/drift.yml` `actions: read`. Done when: a test in `tests/test_drift.py` finds the output along its way from the step to the job `issue`, and runs the step with a reading back that fails and one that passes: only the second writes the word. Cheaper substitute: the output without a test.
- [x] Let the job `which` in `.github/workflows/pages.yml`, started by hand, refuse a commit whose last tests have not passed. Done when: tests in `tests/test_drift.py` refuse no tests, failed ones, running ones and a failed run after a good one, with a sentence that says what to start first, and a list in which one run lacks its time, its number or its end or has it in another type, and still publish a commit that `drift.yml` or its tests name. Cheaper substitute: any good run of the commit counts.
- [x] Let the job `which` ask what is online only for a commit that is not the newest of `main`, and take nothing but a 404 for "nothing is online". Done when: tests in `tests/test_drift.py` find a fault for another status, no answer and a `site.json` that names no commit, and the newest commit published in all three cases, so a damaged website is replaced. Cheaper substitute: every fault taken for an empty website, as today.
- [x] Let `.github/workflows/pages.yml` run `tools/common/browser/check.test.mjs` in three browsers and keep `build/trace-*.zip` of a red check. Done when: the run of the commit on GitHub shows the step green, and a run of the same job with a planted fault ends red, publishes nothing, names the fault in its summary and keeps an archive whose traces open and hold the failing step. Cheaper substitute: the kit's test on one computer.
- [x] Let each part of `tools/browser/product.mjs` name its own context when it tells a fault. Done when: `tests/product.test.mjs` runs the module with a made-up browser, and an error of a page, a part that breaks off and a fault that a part tells each come with the context of their own part while two run at once. Cheaper substitute: the last context that was opened.
- [x] Commit: `site kit: whole files, and an answer that is no answer`

**Test checkpoint:** `python3 -m unittest tests.test_site tests.test_drift tests.test_release` and `node --test tests/product.test.mjs` exit 0, and `tests.test_site` fails when `tools/common/drift.py` writes `family.json` in place. The Site run of the pushed commit on GitHub is green in Chromium, Firefox and WebKit.

> **Verified:** 2026-12-25 | §15 | 3362ce777b00efb1191b6921e9823c74b5dcee1c
> **Review:** `docs/reviews/d01-t01-s15.json`

## 16. Site kit that takes no answer that says two things

> **Started:** 2026-12-25T17:42Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T17:39Z; its review chain is kept as `docs/reviews/01-sounds/D01-T01-s16-chain1.md`.

`tools/common/drift.py` reads the answers of other repositories with `json.loads`, which takes the last of two values of one name, so an ambiguous list of the family is "in step" or is taken. A name with half a pair of surrogates breaks the report off, and all rows lose their result. Both were seen here on 2026-12-25 with the kit at `3e10919f9f014798f5051920fe85dfb0821852c6` and are asked of Impossible Icons, whose kit it is (1798215072848040-cc2ca7). So are three more (1798215344905280-bf5e98): a list of files that has a file under a file breaks off a repair that is half done, an entry whose type is a list makes its row "changed", and the word `null` is taken for a file that is gone. This section takes the repaired kit.

**Corrected 2026-12-25:** Impossible Icons repaired all five in one commit, `34c5347` (its answers 1798218762827474-c7c8ea and 1798218763228410-536f5c), so the Need `third-party` is gone and step 1 names the commit. After the first plan review the threat model names a full disk and a refused replacement again, as §15 does, and each test gives every address its own right answer and spoils one of them, so that no row is refused for another reason. After the second one an item is added for `.github/workflows/drift.yml`, which gave the names of repaired files to git as patterns, one in a line; two lists that contradict each other are tried in both orders; a long name is named by its first 60 characters; and what is left for the owner of the kit stands in §17.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk or a refused replacement leaves each old file whole. Files of other repositories and answers of GitHub are input from outside, may be cut off, malformed, ambiguous or missing, and are checked before use.

**Build order:**

1. Take `tools/common/` of Impossible Icons at exactly `34c5347`, and no other row with it. Done when: `git ls-tree -r` names the same modes, digests and paths in both repositories.
2. Prove it with the real `tools/drift.py` in `tests/test_drift.py`. Done when: each test below fails with the kit at `3e10919` and passes with the new one.

- [x] Take the kit whose `tools/common/drift.py` calls an answer with a name that stands twice, or a number that JSON does not have, unreachable. Done when: a test in `tests/test_drift.py` gives every row its right answer and finds all in step, then spoils the answer of `copy`, `values`, `family` and `about` one at a time with a name twice at the top, a name twice further in, NaN and Infinity, and finds only that row unreachable and every local file as it was; with the kit at `3e10919` each spoiled row is in step. Two different lists of `copy` and of `family`, in both orders, change or delete no file and end with 0. Cheaper substitute: a test of the owner alone.
- [x] Take the kit whose `tools/common/drift.py` writes its report whatever a name holds. Done when: a test in `tests/test_drift.py` gives a member whose name holds half a pair of surrogates, runs `drift.py --repair --report <file>` and reads a report in which the row `family` stands once, is changed, has nothing repaired the member stands in `left` with the first 60 characters of its name and a half pair there written as an escape, the program ends with 1, every other row is in step, and `family.json` is as it was. Cheaper substitute: a report that leaves the row out.
- [x] Take the kit whose `tools/common/drift.py` calls a list of files unreachable when a path lies under a file of the same list or a type is no word. Done when: a test in `tests/test_drift.py` offers a newer file and a file under it, with the right bytes for each address, and another list whose type is a list or an object; the row `copy` is unreachable, no file is asked for and every local file is as it was, where the kit at `3e10919` writes the first file. Cheaper substitute: a list that is refused after its first file was written.
- [x] Take the kit whose `tools/common/drift.py` tells the word `null` from a file that is not there. Done when: a test in `tests/test_drift.py` finds `values`, `family` and `about` unreachable for `null` and for no answer, and `values` changed with "its source is gone" and nothing repaired for a 404. Cheaper substitute: one sentence for both.
- [x] Let the step `sources` in `.github/workflows/drift.yml` stage each file of the report by its own name. Done when: a test in `tests/test_drift.py` runs the step with names that are a pattern, a git word, two lines and a quotation, and finds exactly the named file staged beside others that were changed. Cheaper substitute: refusing such names.
- [x] Commit: `site kit: an answer that says two things is no answer`

**Test checkpoint:** `python3 -m unittest tests.test_site tests.test_drift` exits 0, with the tests of a full disk and a refused replacement among them (`test_a_copy_that_cannot_be_written_leaves_the_old_file`, `test_a_list_of_members_that_is_not_whole_is_not_taken`), and the tests of the first four items fail with `tools/common/drift.py` of 3e10919.

> **Verified:** 2026-12-27 | §16 | e3cdf5841ba95c7cf31893fb52c1db933681fde5
> **Review:** `docs/reviews/d01-t01-s16.json`

## 17. Site kit that takes no part of an answer and says why

> **Started:** 2026-12-27T07:48Z

Smaller things of `tools/common/drift.py`, named by the plan review and the round of §16 and asked of Impossible Icons, whose kit it is (1798220883365210-2c1f02 and 1798222397934369-a70b6e): it took status 206, a part of an answer; a refused answer did not say which name stood twice; a repair of several files that broke off said that nothing was written; a name longer than the file system allows did the same; and a very deep path took much memory.

**Corrected 2026-12-27:** Impossible Icons repaired all of it (its answers 1798252598142625-adcb48 and 1798252599315910-8f776d) and asked to take the kit at `74dc2e0` (1798356026007588-70fc03), so the Need `third-party` is gone. The kit is in this repository since e3cdf58, as the repair of the round of §16, so this section takes no kit: it proves it with the real program and does what the request asks beside it, a step in `.github/workflows/drift.yml` that keeps what a look had fetched when it broke off. The item about `made()` measures the copies of the folder alone, because the generators take their time with one copy or with four. After the plan review the test of the status tries 203 beside 206 and shows that the same answer with 200 does change something; a break-off is tried from the first look to the whole repair, with a file in the cache that is cut off; a deep tree is measured; the kit of 34c5347 is named by its commit here, 21858f9; and a half that cannot be taken back stands in §19.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk or a refused replacement leaves each old file whole. Files of other repositories, answers of GitHub and a cache that an older run left are input from outside, may be cut off, malformed, ambiguous, partial or missing, and are checked before use.

**Build order:**

1. Prove the kit in `tests/test_drift.py`. Done when: each test of the first six items fails with `tools/common/` of 21858f9, which is the kit at 34c5347, for the reason that its item names, and passes with the one here.
2. Add the steps of the cache to `.github/workflows/drift.yml`, each with its test. Done when: a run of Drift on GitHub is green with them.

- [x] Prove that `fetch()` in `tools/common/drift.py` takes no status but 200. Done when: a test in `tests/test_drift.py` lets a server of its own give another answer for `copy`, `values`, `family` and `about`, one at a time: with 203 and with 206 only that row is unreachable, the status stands in `left` and every local file is as it was; with 200 the same bytes make the row changed, and those of `copy` and `family` change a file here. Cheaper substitute: a look at the length alone, or a guard against 206 alone.
- [x] Prove that `told()` in `tools/common/drift.py` names what stood twice or was no JSON. Done when: a test in `tests/test_drift.py` finds in `left`, for each of the four rows, a name that stands twice, the first 60 characters of a long one, half a pair of surrogates as an escape, NaN and an answer that is cut off, and no `left` is longer than 400 characters. Cheaper substitute: one sentence for all.
- [x] Prove that `copy()` in `tools/common/drift.py` takes its half back when a later file cannot be put in its place. Done when: a test in `tests/test_drift.py` refuses the second replacement after it saw the first file in its place, and finds `repaired` empty, the reason in `left` and every local file as it was. Cheaper substitute: the test with one file.
- [x] Prove that `tree()` in `tools/common/drift.py` refuses a path that no file system here can hold before a file is asked for. Done when: a test in `tests/test_drift.py` offers a newer file beside a name of 256 bytes and beside a path of 5000, and finds the row unreachable, no file asked for and every local file as it was. Cheaper substitute: an error in the middle of the repair.
- [x] Prove that `tree()` in `tools/common/drift.py` reads a very deep list in little memory. Done when: a test in `tests/test_drift.py` offers 20 paths that are 2,000 folders deep and under 4096 bytes, gets all 20 back, and the peak stays under 20 MB. Cheaper substitute: the path of 5000, which is refused before its folders are looked at.
- [x] Prove that a repair which broke off goes on where it stopped. Done when: a test in `tests/test_drift.py` breaks a look off at the third of three files, takes `build/drift/kept` into a fresh checkout with one of its two files cut off, and finds that the next look asks for the cut-off and the missing file alone, repairs all three and leaves no `build/drift/kept`. Cheaper substitute: a cache that is saved and never read.
- [x] Read that `tools/common/issue.py` and `.github/workflows/drift.yml` do not contradict each other about `--repaired`. Done when: the first lines of `tools/common/issue.py` name no user of `--repaired`, and `drift.yml` hands the names over by itself, as the test of `Sources` proves. Cheaper substitute: a note here.
- [x] Keep in `.github/workflows/drift.yml` what a look had fetched when it broke off: `actions/cache/restore@v6` of `build/drift/kept` before the step `sources`, a bound of 25 minutes on that step, and after it, always, a step that puts a file there when nothing is left and `actions/cache/save@v6`. Done when: a test in `tests/test_drift.py` reads the order, the same path in both, a key that no other run or attempt has, the prefix that finds the newest one, `always()` and the bound, and runs the step between them with no folder, an empty one and one that holds a file, which stays; and a run of Drift on GitHub at the pushed commit saves the cache and the next one restores that one and saves its own. Cheaper substitute: the two cache steps alone, which give the next look the files of an older one again.
- [x] Leave `build/drift/kept` out of the artifact `drift` in `.github/workflows/drift.yml`. Done when: the same test finds `!build/drift/kept` in the paths of the upload, and the artifact of that run on GitHub holds reports and no `kept`. Cheaper substitute: an artifact with every file that was fetched.
- [x] Measure the copies of the folder that `made()` in `tools/common/drift.py` makes for the four rows that can be made again. Done when: `docs/reviews/01-sounds/D01-T01-s17.md` names the commit, the command, and the seconds and bytes of four calls of `twin()`, and Impossible Icons, which keeps one copy for each row on purpose (1798218763228410-536f5c), was asked again if the four together take more than a minute. Cheaper substitute: a guess.
- [x] Commit: `site kit: a part of an answer is no answer`

**Test checkpoint:** `python3 -m unittest tests.test_site tests.test_drift` exits 0, and the tests of the first six items fail with `tools/common/` of 21858f9.

> **Verified:** 2026-12-27 | §17 | d367579b78a59205b5756b9632d286fbfa387e27
> **Review:** `docs/reviews/d01-t01-s17.json`

## 18. Older website online again in one step

A wrong website is taken back today with `git revert`, the tests and a new build, about half an hour. The completion review of §15 named hosts that put an older one back in one step. The operator decides whether that is wanted here: it needs a second way to publish, beside the rule that only the newest tested commit goes online.

**Phase:** 99
**Needs:** owner-decision
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run publishes at a time. Answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Write the decision of the operator into this section. Done when: it says yes or no, with its date.
2. With a yes, put an older proven website back by hand. Done when: the test checkpoint passes.

- [ ] Let `.github/workflows/pages.yml`, started by hand with a commit, publish the kept artifact of its last good run. Done when: a run puts an older commit online without a build and reads every file of it back, and a commit that was never proven is refused with a sentence. Cheaper substitute: a new build of the old commit.
- [ ] Keep it online until a newer commit is tested. Done when: tests in `tests/test_drift.py` find that `drift.yml` does not take the older website for drift until then. Cheaper substitute: a website that is undone within six hours.
- [ ] Commit: `site: an older website goes online again in one step`

**Test checkpoint:** `python3 -m unittest tests.test_drift` exits 0, and `python3 tools/drift.py --built build/site --live-only` with a build of the older commit exits 0 after the run.

> **Withdrawn:** 2026-12-27 | Decided by Oliver Grant, who decides the order of work for all projects, not in the words of Derick: no. A wrong website is undone with git revert in about half an hour, and that is enough for a page of sounds; a second way to publish would break the rule that only the newest tested commit goes online. Put it back with unwithdraw when a wrong page has once done harm in that half hour.

## 19. Site kit that names what it could not take back

When `copy()` or `made()` in `tools/common/drift.py` breaks off at a later file and an earlier one cannot be put back either, `back()` says so on the error stream alone, and the report names no changed file. The plan review of §17 found it and it is asked of Impossible Icons, whose kit it is (1798357657549979-c0a91e). It takes a file system that refuses two things in a row; on GitHub's runner nothing of it is staged, and git has the old file. This section waits for the answer and takes the kit.

**Phase:** 1
**Needs:** third-party
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk, a refused replacement and a refused way back leave each old file whole or named in the report. Files of other repositories and answers of GitHub are input from outside, may be cut off, malformed, ambiguous, partial or missing, and are checked before use.

**Build order:**

1. Take `tools/common/` of Impossible Icons at the commit of its answer. Done when: `git ls-tree -r` names the same modes, digests and paths in both repositories.

- [ ] Take the kit whose `back()` in `tools/common/drift.py` brings each file that it could not put back into the report. Done when: a test in `tests/test_drift.py` refuses the second replacement and the way back of the first, and finds the first file named in `left` or `repaired`; with the kit at 74dc2e0 it is in neither. Cheaper substitute: the line on the error stream.
- [ ] Commit: `site kit: a half that stays is named`

**Test checkpoint:** `python3 -m unittest tests.test_site tests.test_drift` exits 0.

## 20. Drift run that sums up what it went on with

A run of Drift that goes on with what an older one had fetched says so in the log of its steps alone. The completion review of §17 named one summary on the page of the run as better. The operator decides whether that is wanted here: every drift that needs a person has its issue already, and a repair works the same without it.

**Phase:** 99
**Needs:** owner-decision
**Surface:** no
**Threat model:** GitHub's runner, Python 3.13 or newer. Names in a report come from other repositories and are input from outside: none may become markup or a link in the summary.

**Build order:**

1. Write the decision of the operator into this section. Done when: it says yes or no, with its date.
2. With a yes, write the summary. Done when: the test checkpoint passes.

- [ ] Let `.github/workflows/drift.yml` write to `$GITHUB_STEP_SUMMARY` how many files came from the cache, were refused there and were fetched, and whether the cache was saved. Done when: a test in `tests/test_drift.py` runs the step on a look that went on with one good and one cut-off file and finds the three counts, and a run of Drift on GitHub shows them on its page. Cheaper substitute: the lines in the log.
- [ ] Commit: `drift: a run sums up what it went on with`

**Test checkpoint:** `python3 -m unittest tests.test_drift` exits 0.

> **Withdrawn:** 2026-12-27 | Decided by Oliver Grant, who decides the order of work for all projects, not in the words of Derick: no. The three counts stand in the log of the run, every drift that needs a person opens its issue, and nobody reads the page of a run that repaired itself. Put it back with unwithdraw when somebody looked for the counts and did not find them.

## Verification

- Every sound of `events.json` can be heard on the live page in all three sets, none is planned any more, and every other event has its reason.
- The live website equals a build of `main`, file by file (`python3 tools/drift.py --built build/site --live-only`).
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
