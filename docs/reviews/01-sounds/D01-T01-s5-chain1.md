## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T05:50:08Z
- Candidate: 4fc61984945647b25ecb6a03bbf77dbc8666b5cb
- Effort: medium
- Lenses: plan
- Lines: 32
- Digest: fb9fef0462970a73

1. **P1.** The generator cannot dispatch the new event names. §5 lines 196, 199-201. Path: Generating any of the nine device sounds passes a hyphenated event name such as `device-in` to a module defining `device_in`. Evidence: traced `source/impossible_sounds.py:51-54`, which calls `getattr(SETS[s], e)()` directly. Specify the event-to-function mapping and test actual generation of every new event in every set.

2. **P1.** The composition checks can pass without examining a single new sound. §5 lines 192-194, 198-201. Path: The builder runs the prescribed checks before step 3 registers the events in the manifest. Evidence: traced `source/check.py:124-145`, which measures only manifest events and skips missing tune files. Register the events and generate both qualities before checking them. Require explicit coverage of all 18 new WAV files and failure when any is absent.

3. **P1.** The new removal operation can destroy files without a defined ownership boundary. §5 lines 188, 196. Path: A maintainer accidentally removes an event from the editable manifest or leaves an unrelated WAV in `sounds/` before running `--write`. Evidence: traced `source/verify.py:64-97`, which currently reports unlisted files, and §5 line 196, which introduces removal without distinguishing previously managed files from unknown ones. Define how removal is established, preserve unrelated files, refuse ambiguous or invalid paths before mutation, and test accidental omissions, unknown files and recovery.

4. **P1.** The threat model and checkpoint omit common failures during the expanded write operation. §5 lines 188, 196, 204, 209. Path: A disk fills, a Windows sharing violation prevents replacement or deletion, or the generator is killed between writing the two qualities and updating the manifest. Evidence: traced `source/impossible_sounds.py:55-58`, `source/whole.py:6-21` and `source/verify.py:146-173`. Individual whole-file replacements provide no guarantee that the collection agrees. Extend the model and require fault-injection tests proving a named failure, detection of incomplete output, preservation of unaffected files and successful recovery on rerun.

5. **P1.** The existing download test rejects complete device-sound archives. §5 lines 204-205. Path: A visitor downloads either quality of an expanded set. Evidence: traced `tools/website.py:21-34`, which packages every manifest sound, and `tools/browser/product.mjs:6,390-395`, which expects exactly the original six. Separate the six-item playback sequence from the manifest-derived archive expectations. Verify all nine sounds per set in both qualities and all 54 WAV files in the combined archive.

6. **P1.** The proposed distinction test cannot establish the number or shape of the audible notes. §5 lines 183, 199-202. Path: A failed-device sound contains one sustained note instead of three attacks, or an additional unintended note plays between the expected measurement windows. Evidence: traced `source/check.py:21-26,70-75,137-148`. The checker samples pitch at prescribed times, does not count attacks, and lacks several existing notification and error tunes. Specify independent measurements of attacks, pitch sequence and direction in both qualities. Test missing, extra, sustained and reversed notes, alongside substitutions. Include a listening comparison for the perceptual claim required by `docs/quality.md:26-28`.

7. **P2.** The release prerequisite is absent from the executable dependency graph. §5 lines 183, 186, 203 and implementation-order line 40. Path: The runner selects §5 after §2 and §4 while §3 has not published the original release. Evidence: ran `python3 -B scripts/todo-graph.py resolve "D01 T01 §5"`, which returned dependencies §2 and §4 only. `git tag -l v1.0.0` returned no tag in this checkout. Add §3 as a dependency and derive the immutable baseline digest from its verified release.

8. **P2.** Manifest registration and documentation generation have a circular ordering problem. §5 lines 196-197, 204. Path: A maintainer adds the device events and follows the listed write commands while the usage guide and planned-event list still describe the old release. Evidence: traced `source/verify.py:71-77,156-170`, which refuses disagreement with `docs/use.md`, and `tools/events.py:31-35`, which refuses events simultaneously listed as made and planned. Specify a working sequence for updating event declarations, removing planned entries, generating both documentation tables, producing WAV files and refreshing metadata. Exercise that complete transition in a temporary copy.

9. **P2.** The approved six-sound cards conflict with the existing rendering and browser assertions. §5 lines 183, 205. Path: Adding the device entries to `EV` also adds them to every set card while its accessible label still announces five other sounds. Evidence: traced `site/sounds.js:17-18` and `tools/browser/product.mjs:57-62`. The browser currently expects 24 secondary rows after expansion even though the approved layout requires 15. Separate card membership from comparison membership and assert the exact original card contents, order, accessible names and nine new comparison pictures.

10. **P2.** The new controls lack required interaction and failure-state proof. §5 lines 187, 205, 209. Path: A keyboard, touch or screen-reader user selects a device sound, switches quality, stops playback or retries a failed load. Evidence: traced `design/SPEC.md:10-22` and `site/sounds.js:18`. The proposed proof requires a press and comparison only, and the checkpoint omits the browser run. Require accessible names, keyboard and touch activation, correct audio in both qualities, playback indication, reduced motion, Stop and Escape, failure and retry, and comparison order. Include the built-site browser checks in the checkpoint and classify the added public controls as a surface change.

11. **P2.** The loudness proof does not enforce the softer removal sound. §5 lines 183, 198, 209. Path: A maintainer gives connected and removed identical targets, or raises the removal target above connection. Evidence: traced `source/check.py:30-33,124-136` and `docs/quality.md:13-24`. The checker accepts the supplied targets independently. Require the measured removal sound to be softer in every set and test equal and reversed levels. Make the 3 dB regression assert the specific loudness diagnostic so an unrelated peak or format failure cannot satisfy it.

12. **P2.** The generated usage table has no specified source for its third column. §5 line 197. Path: A reader looks up when to use a device sound after regenerating the guide. Evidence: traced `docs/use.md:38-43`, which includes a human-readable purpose, and `manifest.json:5-12`, which supplies only event identifiers and constants. Define how the existing explanations are preserved and new purposes are obtained, including the mapping from `events.json:20-22`. Test the rendered purposes and stale-table refusal.

13. **P2.** The progress-page acceptance condition omits required publication details. §5 lines 206-207. Path: The operator opens the progress page to inspect the finished work and identify its source commit. Evidence: traced `AGENTS.md:17`. The section schedules publication before committing and accepts playback alone. Publish against the finished commit, locate and reuse the private page, and verify the commit, large light and dark presentations, new work first, retained older work and playback.

14. **P3.** The description of the existing notification tunes is inaccurate. §5 line 183. `source/check.py:23-26` records a rising then falling Four notes notification and simultaneous Silk pitches. Correct the description and use each set's actual musical shape when specifying the distinction tests.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

### What was done with the plan review

- Fixed: gap 1, an event calls the function with `_` for `-`, and a test makes every event in every set.
- Fixed: gap 2, the sounds are composed in a copy that has the events, and a sound of the list without its file is a fault.
- Fixed: gap 3, `--write` never deletes; the removal is taken out of the plan.
- Fixed: gap 4, the threat model names a run that ends anywhere, with an item and tests of its own.
- Fixed: gap 5, what an archive holds comes from the manifest, 18 files in that of a set and 54 in that of all.
- Fixed: gap 6, `source/check.py` counts strokes and names the note after each, with the faults named here as tests; whether a sound pleases is for a person who listens, and the plan says so.
- Fixed: gap 7, §5 to §8 depend on §3, and the digests come from the public release.
- Fixed: gap 8, the order of a new event is written down, and a test walks all of it.
- Fixed: gaps 9 and 10, the approved page is not changed here; its controls, with keyboard, touch, both qualities and a failed load, are an item of §9, which is a surface with the approved page as its measure.
- Fixed: gap 11, removed measures softer than connected in every set, and the 3 dB test wants the sentence on loudness.
- Fixed: gap 12, the uses stand in a list `uses` in `events.json`.
- Fixed: gap 13, the progress page is published from the pushed commit and read back.
- Fixed: gap 14, the shape of each notification is described as it is.
