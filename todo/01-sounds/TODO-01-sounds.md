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
| 1 | §1 | Outside review of the first version | -- | [ ] |
| 2 | §2 | Every sound remade from its generator and compared | §1 | [ ] |
| 3 | §3 | Releases with a version and checksums | §1 | [ ] |
| 4 | §4 | Map of all events a desktop has | §1 | [ ] |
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

## 1. Outside review of the first version

The first version (2026-12-23) was built in one go: the website, the guides, the drift check, the workflows and the copy of the site kit in `tools/common/`. This section has it read by the pinned reviewer and repairs what it finds, before anything is built on it. Codex read all four new repositories once on 2026-12-23 (40 findings); the true ones about the code were repaired the same day and those about the plan are in the sections below, so this section reads the state after that.

**Corrected 2026-12-24:** `tools/common/` is a copy that `tools/drift.py` keeps equal to the one of Impossible Icons, so a fault there is asked of `impossible/icons` and never repaired here, where the next drift check would undo it. The proof of `drift.yml` needs no planted drift: run 51441930481 met a real one. The threat model promises whole files after a kill, and `tools/readme.py`, `tools/pictures.py` and `source/verify.py` write in place, so that has an item of its own. The repairs had a build step and no item.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Review `tools/`, `site/`, `source/`, `tests/` and `.github/workflows/` with `scripts/review-dispatch.py`. Done when: the findings stand in `docs/reviews/01-sounds/first-version.md`.
2. Repair each true finding at its source. Done when: every blocking finding has a test that failed first.

- [ ] Give the reviewer the whole of `tools/`, `source/`, `tests/`, `site/sounds.js` and `.github/workflows/` with the promises of `README.md` and `docs/quality.md`, by `scripts/review-dispatch.py --kind round --record docs/reviews/01-sounds/first-version.md`. Done when: each finding is recorded there as true or false with its evidence. Cheaper substitute: a review of the last diff alone.
- [ ] Look at every page of `build/site` in a browser at 390 and 1280 pixels, light and dark, with `node tools/common/browser/check.mjs build/site --every --pictures build/pictures`. Done when: the pictures of all pages are looked at and each visible fault is a finding in `docs/reviews/01-sounds/first-version.md`. Cheaper substitute: the check alone, without looking.
- [ ] Break each promise of `family.json` on purpose in a scratch clone, one after the other: a changed copy, a deleted copy, an old `README.md`, a sound that `manifest.json` does not know, an old picture and an old page of the website. Done when: `tools/drift.py` names each, `--repair` repairs those with a source or a `make`, and the output of each stands in `docs/reviews/01-sounds/first-version.md`. Cheaper substitute: reading the code.
- [ ] Write whole files only in `source/verify.py --write`, `tools/pictures.py --write` and what `tools/readme.py --write` calls: beside the place first, then replaced. Done when: a test stops each write halfway and finds the old file whole (`tools/common/readme.py` and `tools/common/drift.py` through a request to `impossible/icons`). Cheaper substitute: a write that is only short.
- [ ] Repair every finding of `docs/reviews/01-sounds/first-version.md` that is true at its source, and ask `impossible/icons` for those in `tools/common/` with `helio ask`. Done when: each true finding names its commit and its test that failed before, or its message. Cheaper substitute: a list of faults for later.
- [ ] Prove `.github/workflows/drift.yml` on GitHub by run 51441930481. Done when: the record names the run, the real drift it met (the family list), and its jobs from `look` to `proven`. Cheaper substitute: a run on this computer.
- [ ] Prove that a red test holds the site back in `.github/workflows/pages.yml`: push one test that fails on purpose to `main`, and its revert as soon as the run of Site has ended. Done when: the record names the red run of Tests, the run of Site that published nothing, the green run after the revert, and the live website served the older commit in between. Cheaper substitute: reading the condition of the job.
- [ ] Commit: `review: faults of the first version repaired`

**Test checkpoint:** `bosun run -- python3 -m unittest discover -s tests` exits 0, and each new test fails when its production change is reverted.

## 2. Every sound remade from its generator and compared

Nothing yet proves that the published WAV files are what `source/` makes. A generator that drifts from its files is found here, on every push.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Remake all sounds in a scratch folder with `source/impossible_sounds.py`. Done when: their samples are compared.
2. Run it with the measurements in `.github/workflows/tests.yml`. Done when: a drift makes the run red.

- [ ] Compare the samples (not the tag in the file) of a remade sound with the published one in `source/verify.py --remade <folder>`. Done when: all sounds agree, and a changed constant in `source/four.py` is named in a test. Cheaper substitute: comparing lengths.
- [ ] Keep numpy and pillow pinned in `requirements.txt`, which the generators use too. Done when: the remade samples are the same on this computer and on GitHub. Cheaper substitute: the newest version of the day.
- [ ] Run the remake and `python3 source/check.py sounds` (it exits 1 on a fault since 2026-12-23) in `.github/workflows/tests.yml`, sets at the same time. Done when: the job ends within 10 minutes and a planted pop makes it red. Cheaper substitute: measurements run by hand.
- [ ] Commit: `source: published sounds are what their generators make`

**Test checkpoint:** `python3 source/verify.py --remade build/remade` exits 0 after a remake and fails when one generator constant is changed.

## 3. Releases with a version and checksums

Who installs or imports the sounds by hand needs one file with a version. A release on GitHub holds the archives, `SHA256SUMS` and the notes; the website offers the newest one. Importers go on naming a commit.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Build the archives with `tools/release.py`. Done when: two builds give the same bytes.
2. Publish with `.github/workflows/release.yml` on a version tag. Done when: the release and the website offer the same files.

- [ ] Write `tools/release.py --out build/release`: one archive for all sets and one for each, each with the licences, and `SHA256SUMS` over all. Done when: two builds of one commit are equal byte by byte and every archive opens on Windows, Mac and Linux. Cheaper substitute: an archive GitHub makes of the whole repository.
- [ ] Keep the version in `family.json` and the notes in `CHANGELOG.md`; refuse a tag that differs from it in `tools/release.py --check`. Done when: a wrong tag stops the release in a test. Cheaper substitute: a version typed by hand in three places.
- [ ] Publish from `.github/workflows/release.yml` on a tag, after the tests, and read every file back. Done when: the digests of the published files equal `SHA256SUMS`. Cheaper substitute: an upload that is not read back.
- [ ] Show version, date and downloads on the front page and in `README.md` through `tools/readme.py`. Done when: the page and the README name the newest release and a stale one is a fault of `tools/drift.py`. Cheaper substitute: a link to the list of releases.
- [ ] Publish 1.0.0. Done when: it can be downloaded and `sha256sum -c SHA256SUMS` passes on it. Cheaper substitute: a draft.
- [ ] Commit: `release: archives with a version and checksums`

**Test checkpoint:** `python3 -m unittest tests.test_release` exits 0 and fails when one byte of an archive is changed.

## 4. Map of all events a desktop has

Windows, Mac and Linux play sounds for more than six events. This section writes down which of them Impossible OS has, which sound each gets, and which stay silent on purpose, so that no program ever uses a sound for the wrong thing.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Read the events of Windows 11 (`HKCU\AppEvents\EventLabels`), of the freedesktop sound naming specification and of Impossible OS's plan. Done when: each has a row.
2. Write `events.json` and `docs/events.md`. Done when: both agree by a test.

- [ ] Write `events.json`: each event with its meaning, its names on Windows, Linux and Impossible OS, its sound here or `null` with the reason. Done when: a test refuses an event without a sound or a reason. Cheaper substitute: a table in the text alone.
- [ ] Make `docs/events.md` from it with `tools/readme.py`. Done when: the page is remade in the test and equal. Cheaper substitute: a second list by hand.
- [ ] Say for programs which event to use for which moment, with three examples each of right and wrong, in `docs/events.md`. Done when: the SDK's sound call can name an event and never a file. Cheaper substitute: a list without advice.
- [ ] Commit: `events: every event of a desktop has its sound or its silence`

**Test checkpoint:** `python3 -m unittest tests.test_events` exits 0 and fails when an event loses its reason.

## 5. Sounds for devices: connected, removed and failed

A drive or a phone that is plugged in, taken out or not recognised. The six first sounds stay as they are, to the byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
2. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Add `device-in`, `device-out`, `device-failed` to the list of events in `manifest.json`, and let `source/impossible_sounds.py`, `source/check.py`, `source/verify.py --write`, `tests/test_sounds.py` and the player in `site/sounds.js` read the events there in place of a list of their own. Done when: an event without its files in a set is a fault, and a new one needs no other list changed. Cheaper substitute: six places to change by hand.
- [ ] Give the sounds `device-in`, `device-out`, `device-failed` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`. Done when: `tests/test_sounds.py` passes with the new events and names a missing one. Cheaper substitute: files that the manifest does not name.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable. Done when: the page plays each in all three sets. Cheaper substitute: a list of names.
- [ ] Commit: `sounds: devices`

**Test checkpoint:** `python3 source/check.py sounds` and `python3 -m unittest tests.test_sounds` exit 0, and a sound 3 dB too loud makes the first fail.

## 6. Sounds for power: low, critical and charging

The battery is low, almost empty, or begins to charge. Low and critical have to be told apart without looking. The six first sounds stay as they are, to the byte.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux and Windows; Python 3.13 with numpy. The generators read only files of this repository. One run at a time writes `sounds/`; a run killed at any point is found by `source/verify.py`.

**Build order:**

1. Compose the sounds in `source/four.py`, `source/rise.py` and `source/silk.py`. Done when: each passes `source/check.py`.
2. Put them into `manifest.json` and on the page. Done when: all can be heard there.

- [ ] Add `battery-low`, `battery-critical`, `charging` to the list of events in `manifest.json`, and let `source/impossible_sounds.py`, `source/check.py`, `source/verify.py --write`, `tests/test_sounds.py` and the player in `site/sounds.js` read the events there in place of a list of their own. Done when: an event without its files in a set is a fault, and a new one needs no other list changed. Cheaper substitute: six places to change by hand.
- [ ] Give the sounds `battery-low`, `battery-critical`, `charging` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`. Done when: `tests/test_sounds.py` passes with the new events and names a missing one. Cheaper substitute: files that the manifest does not name.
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

- [ ] Add `message`, `reminder`, `alarm` to the list of events in `manifest.json`, and let `source/impossible_sounds.py`, `source/check.py`, `source/verify.py --write`, `tests/test_sounds.py` and the player in `site/sounds.js` read the events there in place of a list of their own. Done when: an event without its files in a set is a fault, and a new one needs no other list changed. Cheaper substitute: six places to change by hand.
- [ ] Give the sounds `message`, `reminder`, `alarm` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`. Done when: `tests/test_sounds.py` passes with the new events and names a missing one. Cheaper substitute: files that the manifest does not name.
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

- [ ] Add `question`, `permission`, `screenshot`, `volume` to the list of events in `manifest.json`, and let `source/impossible_sounds.py`, `source/check.py`, `source/verify.py --write`, `tests/test_sounds.py` and the player in `site/sounds.js` read the events there in place of a list of their own. Done when: an event without its files in a set is a fault, and a new one needs no other list changed. Cheaper substitute: six places to change by hand.
- [ ] Give the sounds `question`, `permission`, `screenshot`, `volume` a loudness, a length and a sentence each in `docs/quality.md`. Done when: `source/check.py` reads the same numbers and refuses a sound outside them. Cheaper substitute: numbers in the code alone.
- [ ] Make them in Four notes with `source/four.py`, from the same notes and the same room. Done when: they are heard as one family with the startup sound and pass `python3 source/check.py sounds`. Cheaper substitute: one sound at another pitch or speed.
- [ ] Make them in The endless rise with `source/rise.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Make them in Silk with `source/silk.py`. Done when: the same holds for that set. Cheaper substitute: the sound of another set.
- [ ] Write both qualities, `manifest.json` and `site/pictures.js` with `source/verify.py --write` and `tools/pictures.py --write`. Done when: `tests/test_sounds.py` passes with the new events and names a missing one. Cheaper substitute: files that the manifest does not name.
- [ ] Publish them on the operator's page "Impossible Sounds progress" beside the older sounds, playable. Done when: the page plays each in all three sets. Cheaper substitute: a list of names.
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

- [ ] Write `tools/linux_theme.py`: `index.theme`, `stereo/<name>.oga` or `.wav` and `inherits=freedesktop`, names from `events.json`. Done when: every event with a freedesktop name has its file and no other file is in it. Cheaper substitute: our own file names.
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

## Verification

- Every event of `events.json` can be heard on the live page in all three sets.
- The live website equals a build of `main`, file by file (`python3 tools/drift.py --built build/site --live-only`).
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
