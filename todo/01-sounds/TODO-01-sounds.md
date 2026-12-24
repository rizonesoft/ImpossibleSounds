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
| 2 | §2 | Every sound remade from its generator and compared | §1 | [ ] |
| 3 | §3 | Releases with a version and checksums | §1 | [ ] |
| 4 | §4 | Map of all events a desktop has | §1 | [x] |
| 5 | §5 | Sounds for devices: connected, removed and failed | §2, §4 | [ ] |
| 6 | §6 | Sounds for power: low, critical and charging | §2, §4 | [ ] |
| 7 | §7 | Sounds for people and time: message, reminder and alarm | §2, §4 | [ ] |
| 8 | §8 | Sounds for answers: question, permission, screenshot and volume | §2, §4 | [ ] |
| 9 | §9 | Page for every event | §5, §6, §7, §8 | [ ] |
| 10 | §10 | Sound scheme for Windows 11 | §3, §4 | [ ] |
| 11 | §11 | Sound theme for Linux desktops | §3, §4 | [ ] |
| 12 | §12 | Alert sounds for the Mac | §3, §4 | [ ] |
| 13 | §13 | Rows of the family list and proof of every importer | §1 | [ ] |
| 14 | §14 | Picture for shared links on GitHub | -- | [ ] |
| 15 | §15 | Site kit that writes whole files and survives bad answers | §1 | [ ] |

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
- [ ] Commit: `source: published sounds are what their generators make`

**Test checkpoint:** `bosun run -- python3 source/verify.py --remake`, `python3 source/check.py sounds` and `bosun run -- python3 -m unittest discover -s tests` exit 0, and the comparison fails when one generator constant is changed.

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

- [ ] Keep the version in `family.json` (`version`) and the notes in `CHANGELOG.md`, newest first, each as `## 1.0.0 (2026-12-24)` with at least one line. `python3 tools/release.py --check [tag]` ends with exit 1 and a sentence for: a version that is not three plain numbers, a missing or broken file, a tag that is not `v` and the version, and an entry anywhere in the notes that has another form, no text, no real date, or a number that is not lower than the one above it. Done when: a test has each of them, and notes with three entries pass. Cheaper substitute: a version typed by hand in three places.
- [ ] Write `python3 tools/release.py --out <new folder>`: `impossible-sounds-<version>.zip` with the whole `manifest.json`, `impossible-sounds-<set>-<version>.zip` for each set with a manifest of that set alone, which is then its default, each with `LICENSE.txt` and the paths of the repository; `SHA256SUMS` over all; and `notes.md`. It builds beside the folder and renames at the end, so a run that is stopped leaves nothing under that name, and a folder that exists is refused. Done when: two builds of one commit are equal byte by byte; a test unpacks every archive and finds each path of its manifest with its size and digest, no other sound, no absolute path and no `..`; and a full disk in the middle leaves no folder and the next run works. Cheaper substitute: an archive GitHub makes of the whole repository.
- [ ] Publish with `python3 tools/release.py --publish <tag> --from <folder>`: the names a release must have come from the manifest; a draft is made, every file is read back and compared with the one in the folder, the tag still names the commit that was built, and only then is it public. A draft of that tag by the workflow itself is taken away first, one by anybody else is refused, and a release that is public is read back and never changed. Done when: tests with an invented GitHub see that nothing becomes public after a failed upload, a missing, an unexpected and a changed file, a moved and a deleted tag, a foreign draft; and that a second run after a lost answer ends well with one release. Cheaper substitute: an upload that is not read back.
- [ ] Run it from `.github/workflows/release.yml` when a tag `v*` is pushed, one run at a time: `--check` and that the commit is on `main`, then `tests.yml` at that commit, then build and publish at the same commit, then `drift.yml`. Only the job that publishes may write. Done when: a test holds the order, the rights and the commit of each job, and on GitHub a tag with a wrong version ends before the tests and leaves no draft. Cheaper substitute: publishing from this computer.
- [ ] Keep the newest public release in `release.json` (version, date, address) with `python3 tools/release.py --newest [--write]`, as a row `release` of `family.json` before `readme`; show it in `README.md` through `tools/readme.py`, and on the front page as one sentence below the ZIPs, both from that file alone; without a release both say nothing. Done when: tests see the row in step, changed and repaired with the README, and passed with a sentence without an answer or with a broken one; and `tools/browser/product.mjs` finds the sentence with its version, date and address, reached by keyboard and as wide as the page at 390 pixels, in light and dark. Cheaper substitute: a link to the list of releases.
- [ ] Say in `docs/making.md` how a release is made and what to do when one fails (raise the version, never move a tag), and in `docs/use.md` how to check one ZIP or all of them on Linux, Mac and Windows. Done when: the commands for Linux and Windows were run on files of the release, with a whole and a changed ZIP, and the one for the Mac is the documented one of `shasum`. Cheaper substitute: steps that only this section knows.
- [ ] Commit: `release: archives with a version and checksums`

After the commit the tag `v1.0.0` is pushed. Published is: it can be downloaded without an account, `sha256sum -c SHA256SUMS` passes, its sounds are those of its commit, `Expand-Archive` of Windows unpacks each ZIP with the same digests, and page and README name it. `docs/reviews/01-sounds/D01-T01-s3.md` names the tag, commit and run.

**Test checkpoint:** `python3 -m unittest tests.test_release` exits 0 and fails when one byte of an archive is changed.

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

A drive or a phone that is plugged in, taken out or not recognised. The six first sounds stay as they are, to the byte.

**Read 2026-12-24:** the events stand in lists of their own in `EVENTS` and `LEVEL` of `source/impossible_sounds.py`, `EVENTS` of `tests/test_sounds.py`, the table of `docs/use.md` that `source/verify.py` compares with `manifest.json`, and `EV` and `ORDER` of `site/sounds.js`. `source/verify.py --write` renews numbers and adds no event. `source/check.py` and `tools/pictures.py` read the manifest already, and `source/check.py` reads loudness and length from `docs/quality.md`.

**Decided 2026-12-24:** `manifest.json` lists the events and `docs/quality.md` their loudness and length, and the generator reads both; `source/check.py` keeps a reader of its own, since it is there to see with other eyes. Connected is one step up, removed the same step down and softer, and failed begins the step three times and does not arrive; so the three are told apart by their shape and not by their loudness, and none has the three rising notes of `notify` or the two of `error`. A set needs no word of its own for that: im-POS in Four notes, a step of the staircase in The endless rise, a thread through the cloth in Silk. On the approved page (`design/SPEC.md`: more sounds are no change of its look) the sets keep their six and "Play all six in a row"; a new sound gets its row in "One event, three sets", until §9 groups them. The build begins after the tag `v1.0.0` of §3, because that release is the first 18 sounds; the 13 new ones come out together as 1.1.0 (§8).

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Let every tool read the events of `manifest.json`. Done when: the 36 files of today come out the same, sample for sample.
2. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
3. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Read the events in `manifest.json` and their loudness and length in `docs/quality.md` from `source/impossible_sounds.py` and `tests/test_sounds.py`, and let `source/verify.py --write` add the files of a new event and take out those of a removed one. Done when: `python3 source/verify.py --remake` passes with the old 36 files; a test in a copy adds an event and finds named, one at a time, a set without its generator, its files, its row in `docs/quality.md` and its name on the page; and a removed event leaves no file unnamed. Cheaper substitute: lists changed by hand in five places.
- [ ] Make the table of files and names in `docs/use.md` with `tools/events.py --write` from the events of `manifest.json`, with `SOUND_` and the name in capitals. Done when: a test in a copy adds an event and the table follows, and a name in the manifest that is not formed that way is refused. Cheaper substitute: a row by hand.
- [ ] Give `device-in`, `device-out` and `device-failed` a loudness and a length in `docs/quality.md` and a row in each table of `docs/sets.md`. Done when: `source/check.py` measures against those numbers, a test names a set of `docs/sets.md` that lacks a sound of the manifest, and a sound 3 dB too loud is refused. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `device_in`, `device_out` and `device_failed` of `source/four.py`: im-POS, POS-im, and im three times. Done when: they pass `python3 source/check.py sounds`, and `TUNES` of `source/check.py` finds their notes within a tenth of a semitone in both qualities. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with the same three functions of `source/rise.py`: D-A, A-D, and D three times. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with the same three functions of `source/silk.py`: F-C, C-F, and F three times. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Prove that nobody mistakes one for another: a test compares the notes and their number of all sounds of a set as `source/check.py` measures them. Done when: `device-in`, `device-out`, `device-failed`, `notify` and `error` of a set are five different shapes, and a copy of one in the place of another is named. Cheaper substitute: the word of the maker.
- [ ] Hold the six first sounds: `tests/test_sounds.py` has one digest over the 36 files of release 1.0.0. Done when: one changed bit in one of them fails it. Cheaper substitute: trust in the manifest, which a rebuild renews.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`, take the sounds out of `planned` in `events.json` and renew `docs/events.md` with `tools/events.py --write`. Done when: `tests/test_sounds.py` and `tests/test_events.py` pass with the new events and name a missing one, and every count of sounds and files in `README.md` and the guides is right. Cheaper substitute: files that the manifest does not name.
- [ ] Give each new sound its name, its use and a sentence for each set in `site/sounds.js`, below the six first ones, which keep their place, their order and "Play all six in a row". Done when: `tools/browser/product.mjs` plays each new sound in all three sets by a press and by "Compare all three", the parts of the six first ones pass unchanged, and `tools/common/browser/check.mjs` passes at 390 and 1280 pixels, light and dark. Cheaper substitute: sounds that only the download has.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable, new ones first. Done when: the page is read back with the nine new files, and each plays. Cheaper substitute: a list of names.
- [ ] Commit: `sounds: devices`

**Test checkpoint:** `python3 source/check.py sounds`, `bosun run -- python3 source/verify.py --remake` and `python3 -m unittest tests.test_sounds tests.test_events` exit 0, and a sound 3 dB too loud makes the first fail.

## 6. Sounds for power: low, critical and charging

The battery is low, almost empty, or begins to charge. Low and critical have to be told apart without looking. The six first sounds stay as they are, to the byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
2. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Add `battery-low`, `battery-critical`, `charging` to the list of events in `manifest.json`, which every tool reads since §5. Done when: `source/verify.py` names each of them until its files are there. Cheaper substitute: a list of its own.
- [ ] Give the sounds `battery-low`, `battery-critical`, `charging` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`, take the sounds out of `planned` in `events.json` and renew `docs/events.md` with `tools/events.py --write`. Done when: `tests/test_sounds.py` and `tests/test_events.py` pass with the new events and name a missing one. Cheaper substitute: files that the manifest does not name.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable. Done when: the page plays each in all three sets. Cheaper substitute: a list of names.
- [ ] Commit: `sounds: power`

**Test checkpoint:** `python3 source/check.py sounds` and `python3 -m unittest tests.test_sounds` exit 0, and a sound 3 dB too loud makes the first fail.

## 7. Sounds for people and time: message, reminder and alarm

A message, a reminder of the calendar, and an alarm or timer that goes on until it is stopped, so its end has to meet its beginning without a gap. The six first sounds stay as they are, to the byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
2. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Add `message`, `reminder`, `alarm` to the list of events in `manifest.json`, which every tool reads since §5. Done when: `source/verify.py` names each of them until its files are there. Cheaper substitute: a list of its own.
- [ ] Give the sounds `message`, `reminder`, `alarm` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`, take the sounds out of `planned` in `events.json` and renew `docs/events.md` with `tools/events.py --write`. Done when: `tests/test_sounds.py` and `tests/test_events.py` pass with the new events and name a missing one. Cheaper substitute: files that the manifest does not name.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable. Done when: the page plays each in all three sets. Cheaper substitute: a list of names.
- [ ] Commit: `sounds: messages, reminders and the alarm`

**Test checkpoint:** `python3 source/check.py sounds` and `python3 -m unittest tests.test_sounds` exit 0, and a sound 3 dB too loud makes the first fail.

## 8. Sounds for answers: question, permission, screenshot and volume

A question that waits, a program that asks for permission, a picture of the screen, and the short sound that says how loud it now is. The six first sounds stay as they are, to the byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
2. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Add `question`, `permission`, `screenshot`, `volume` to the list of events in `manifest.json`, which every tool reads since §5. Done when: `source/verify.py` names each of them until its files are there. Cheaper substitute: a list of its own.
- [ ] Give the sounds `question`, `permission`, `screenshot`, `volume` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`, take the sounds out of `planned` in `events.json` and renew `docs/events.md` with `tools/events.py --write`. Done when: `tests/test_sounds.py` and `tests/test_events.py` pass with the new events and name a missing one. Cheaper substitute: files that the manifest does not name.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable. Done when: the page plays each in all three sets. Cheaper substitute: a list of names.
- [ ] Release 1.1.0 with all 13 new sounds, as `docs/making.md` says: `CHANGELOG.md`, `version` in `family.json`, the tag. Done when: the public release has the sounds of the commit, and the website and `README.md` name it. Cheaper substitute: new sounds that only a clone has.
- [ ] Commit: `sounds: questions, permission, screenshot and volume`

**Test checkpoint:** `python3 source/check.py sounds` and `python3 -m unittest tests.test_sounds` exit 0, and a sound 3 dB too loud makes the first fail.

## 9. Page for every event

The approved page was made for six sounds. It has to hold all of them without becoming a long list, and stay the page the operator likes.

**Phase:** 2
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** hear any sound of any set and take it away in two steps.
**Treatment:** the approved page (operator, 2026-12-23): dark or light ground, one picture of the sound, quiet controls
**Chrome:** family header, three sets side by side, one row of controls, one event over three sets, downloads
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Draw the page with all events in `design/SPEC.md` at 390 and 1280 pixels. Done when: the six first ones stay in front.
2. Build it in `site/index.html`, `site/sounds.css` and `site/sounds.js`. Done when: the browser check passes.

- [ ] Group the sounds in `site/sounds.js`: the six first ones, devices, power, people and time, answers. Done when: the page opens as today and one press shows a group. Cheaper substitute: one list of all.
- [ ] Compare the same event over the three sets with one key each in `site/sounds.js`. Done when: keys 1, 2 and 3 play the same event of each set, and Escape stops. Cheaper substitute: the mouse alone.
- [ ] Loop the alarm in `site/sounds.js` until it is stopped. Done when: the browser check hears no gap longer than one sample block at the joint. Cheaper substitute: a loop with a pause.
- [ ] Give each sound an address `/#<set>/<event>` and each set a page of its own under `site/`. Done when: a shared address opens and plays after a press, and the sitemap names the sets. Cheaper substitute: one address for all.
- [ ] Prove it with `tools/browser/product.mjs` in Chromium, Firefox and WebKit, by keyboard and by touch. Done when: every sound plays in each, and axe finds no fault in light and dark. Cheaper substitute: Chromium alone.
- [ ] Commit: `site: every event of a desktop can be heard`

**Test checkpoint:** `node tools/common/browser/check.mjs build/site --all` exits 0 and fails when one sound file is missing.

## 10. Sound scheme for Windows 11

Anyone can use the sounds in Windows today: one script puts a set into the list of sound schemes of the user, and takes it out again.

**Phase:** 3
**Needs:** windows-host
**Surface:** no
**Threat model:** Windows 11 with Windows PowerShell 5.1 and PowerShell 7, without administrator rights. The user's own scheme is input: it is kept and comes back. A run stopped at any point can be run again.

**Build order:**

1. Write `install/windows.ps1`. Done when: the scheme stands in the Sound settings of Windows.
2. Prove it in a registry copy and once for real. Done when: the user's earlier scheme comes back exactly.

- [ ] Write `install/windows.ps1 -Set <set>`: files to `%LOCALAPPDATA%\Impossible Sounds`, the scheme under `HKCU\AppEvents\Schemes`, the events from `events.json`. Done when: Windows lists the scheme by its name and plays it. Cheaper substitute: files that the user has to choose one by one.
- [ ] Remember the scheme and every `.Current` value it replaces, and put them back with `-Remove`. Done when: an export of `HKCU\AppEvents` before and after is equal in a test. Cheaper substitute: setting the Windows default back.
- [ ] Refuse without a change when a file is missing, damaged or cannot be written. Done when: the registry is untouched in a test for each. Cheaper substitute: half a scheme.
- [ ] Test it against a registry branch of its own in `tests/test_windows.py`, never against the operator's. Done when: the test leaves `HKCU\AppEvents` as it was, also when it is stopped. Cheaper substitute: a test that changes the sounds of this computer.
- [ ] Put it into the release and write `docs/windows.md`. Done when: a person can follow it from the download to the first sound. Cheaper substitute: a script without a page.
- [ ] Commit: `install: sound scheme for Windows 11`

**Test checkpoint:** `python3 -m unittest tests.test_windows` exits 0 on Windows and fails when `-Remove` leaves one value behind.

## 11. Sound theme for Linux desktops

Linux desktops share one form for sound themes. A set becomes a theme there, with the names of the freedesktop sound naming specification.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** GNOME and KDE on a current Ubuntu and Fedora, installed for one user without root. File names come from `events.json` only.

**Build order:**

1. Build the theme with `tools/linux_theme.py`. Done when: `index.theme` is valid.
2. Play its events with `canberra-gtk-play` in a container. Done when: each named event finds its file.

- [ ] Write `tools/linux_theme.py`: `index.theme`, `stereo/<name>.oga` or `.wav` and `inherits=freedesktop`, names from `events.json`. Done when: every playable event with a freedesktop name has its file, every silent one an empty `<name>.disabled`, a planned one neither, and no other file is in it. Cheaper substitute: our own file names.
- [ ] Prove in a container that `canberra-gtk-play -i <name>` chooses our file for each name. Done when: the log of `CANBERRA_DRIVER=null` names the file, and a name we have not falls back. Cheaper substitute: the theme only looked at.
- [ ] Put it into the release and write `docs/linux.md` for GNOME and KDE, with how to take it away again. Done when: each step was run as written in the container. Cheaper substitute: a link to the specification.
- [ ] Commit: `install: sound theme for Linux`

**Test checkpoint:** `python3 -m unittest tests.test_linux` exits 0 and fails when a name in `index.theme` has no file.

## 12. Alert sounds for the Mac

macOS lets a person choose one alert sound from `~/Library/Sounds`. The short sounds are offered in the form it takes.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Make AIFF files with `tools/mac_sounds.py`. Done when: their samples equal the WAV files.
2. Write `docs/mac.md`. Done when: it says where the files go.

- [ ] Write `tools/mac_sounds.py`: 16-bit AIFF of the notification, error and message sound of each set. Done when: read back, the samples are equal to the WAV files and `file` names them AIFF. Cheaper substitute: WAV files with another ending.
- [ ] Put them into the release and write `docs/mac.md` with how to choose and remove one. Done when: the steps agree with Apple's own page, which is linked. Cheaper substitute: steps from memory.
- [ ] Commit: `install: alert sounds for the Mac`

**Test checkpoint:** `python3 -m unittest tests.test_mac` exits 0 and fails when one sample differs.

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

`tools/common/` belongs to Impossible Icons and stands here as a copy. It writes `README.md` and `family.json` in place, and an answer of GitHub that is not JSON ends the whole drift check in place of making its row unreachable. The owner repairs that; this section takes the repaired kit and proves it here.

**Phase:** 1
**Needs:** third-party
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk or a refused replacement leaves each old file whole. Files of other repositories and answers of GitHub are input from outside, may be cut off, malformed or missing, and are checked before use.

**Build order:**

1. Take the repaired kit with `tools/drift.py --repair`. Done when: the row `site kit` is in step at a commit of Impossible Icons that holds the repair.
2. Prove it with the kit's own tests in `tests/test_site.py`. Done when: each test below runs here.

- [ ] Take the kit whose `tools/common/readme.py` and `tools/common/drift.py` replace whole files. Done when: a test lets the write of `README.md`, `family.json` and a copied file fail and finds the old one whole. Cheaper substitute: the message of the owner that it is done.
- [ ] Take the kit whose `tools/common/drift.py` calls a row unreachable when an answer is malformed, cut off or incomplete. Done when: a test for `copy`, `values`, `family`, `about` and `live` finds every local file unchanged, the other rows still looked at, and the row named in the report. Cheaper substitute: one test for one row.
- [ ] Take the kit's repairs of the other findings that `docs/reviews/01-sounds/first-version.md` sent to its owner. Done when: each names its commit in Impossible Icons and its test. Cheaper substitute: a kit that is only newer.
- [ ] Commit: `site kit: whole files, and an answer that is no answer`

**Test checkpoint:** `python3 -m unittest tests.test_site` exits 0 and fails when `tools/common/drift.py` writes `family.json` in place.

## Verification

- Every sound of `events.json` can be heard on the live page in all three sets, none is planned any more, and every other event has its reason.
- The live website equals a build of `main`, file by file (`python3 tools/drift.py --built build/site --live-only`).
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
