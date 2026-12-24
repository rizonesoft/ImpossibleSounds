# What the page and the sounds have to be

## The page

The operator chose this page after hearing the three sets on it (2026-12-23) and wants it kept almost exactly. A change of its look is theirs to make; repairs, access and more sounds are not.

| Part | What it does |
| --- | --- |
| Family header | The name, the links of this website, light and dark, the same on all family websites |
| Three sets side by side | The endless rise, Silk, and Four notes with the word Default; each with its picture, its idea in a sentence, "Play all six in a row" and its sounds with their length |
| Picture of a sound | Drawn from the sound itself by `tools/pictures.py`, low notes at the bottom; a press plays, a line follows, and the triangle is a square until it ends |
| Stop, quality, loudness | One row that stays in reach; full quality or the format of the system |
| One event, three sets | For each of the first six events what it is for, the three sounds with a sentence each, and "Compare all three" |
| Groups | Below "13 more sounds in every set": devices, power, people and time, answers: each a closed line with the names of its sounds; open, it has the same rows |
| Downloads | Each set and all of them, with size, and the way to the page of each set |
| Family footer | Every other website of the family |

- The page opens with the six first sounds, as the operator approved it, down to "Startup, side by side". Everything newer stands below that line, closed. `node tools/browser/approved.mjs build/site` compares it with the approved commit, pixel by pixel.
- Nothing plays before a press. Escape stops. A second press ends a sound that plays or is still on its way. "Compare all three", "Play all six in a row" and the staircase are one press each: a second one, Escape, Stop or closing the group ends the whole row, also in the pause between two sounds.
- The alarm goes on until it is stopped, and the page says so. In "Compare all three" it plays once in each set.
- Every picture of a newer sound shows its set and its length at every width, the length on a dark ground. The keys are explained only where there is a keyboard or a mouse.
- After the first press the row of controls offers "Take this WAV": the sound that was asked for last, in the quality that is chosen. The row names that sound beside it, also when it has ended, was stopped or did not load.
- A sound that is slow says so after a second, and is given up after a minute.
- On a sound, the keys 1, 2 and 3 play it in the first, second and third set. The same key again ends it. Nowhere else, so that nobody sets them off by accident.
- `/#<set>/<event>` shows a sound, opens its group and waits for a press. The next address closes what an address had opened, with the sound that plays in it, and leaves what the person opened. "Take this WAV" goes when an address names another sound.
- The page does its work without its pictures. One that did not load within 20 seconds says so in its place, and the next opening asks again.
- Widths: 390 and 1280 pixels are drawn on purpose; everything between flows.
- Light and dark both, from the system first, then from the switch.
- Every control works by keyboard and by touch, and has a name for a screen reader.
- With "reduce motion" the picture does not move.
- Colours and type come from the site kit in `tools/common/site/`.

## The page of one set

`/sets/<set>/` is for somebody who has chosen: the name and the idea, the startup sound large, "Play all six in a row" and the way to the downloads beside it and never on the wallpaper, the same row of controls, all sounds in their groups, the two downloads, and the other two sets.

| Width | A group on the first page | A group on the page of a set |
| --- | --- | --- |
| 1280 | One line; open, three pictures side by side for each sound | Three sounds in a row: picture, name, use, sentence |
| 390 | Two lines; open, three pictures below each other with their sentence beside them | One sound below the other, the picture on the left |

Every word of a sound comes from `site/words.json`, and is in the page of its set without a script too.

## The sounds

A sound says one thing, once, and gets out of the way. [What a sound has to pass](../docs/quality.md) holds the numbers. Nothing here is a sample or a recording, and nothing is taken from anybody else.
