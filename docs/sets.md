# The three sets

Every set has the same sounds, so that one can take the place of another.

## Four notes

The default. Felt piano, wood and a few people humming. The tune says the name, im-POS-si-ble: B flat, E flat, F, D.

| Sound | What it says |
| --- | --- |
| Startup | The whole name |
| Shutdown | The tune backwards, ending on the home note |
| Notification | The tune without its first note: "possible" |
| Error | A hummed "mm-mm", the way a person says no |
| Recycle Bin | The notes fall and bounce like wooden balls |
| Click | One key, barely touched |
| Device connected | im-POS, the first step of the name |
| Device removed | The same step back, softer |
| Device failed | im, im, im: the step never comes |
| Battery low | si, POS, im: the tune runs out of breath |
| Battery almost empty | The same three notes twice, in a hurry |
| Charging | im, si, and the next im above: the breath comes back |
| Message | A quick turn, up and back: somebody clears the throat and speaks |
| Reminder | One key twice, unhurried, like a small clock |
| Alarm | The whole name, alone and then with everybody, until somebody comes |
| Question | "Hm-hm?": two notes up, and the second waits just below home |
| Permission | A knock, a knock, and a fifth that stands in the door |
| Screenshot | Two pieces of wood that close on each other |
| Volume | One short key |

## The endless rise

Glass, and one impossible staircase. The startup sound climbs twelve steps through four chords, one for each side of the logo, and lands on the note it left.

| Sound | What it says |
| --- | --- |
| Startup | Four chords, every voice always moving up |
| Shutdown | Down the stairs again, while the light fades |
| Notification | Three steps up; played again, it seems to carry on climbing |
| Error | Two steps half an octave apart, which some hear rise and others hear fall |
| Recycle Bin | Steps that tumble down and never land |
| Click | One damped step |
| Device connected | One step up |
| Device removed | The same step down |
| Device failed | The foot finds the step it stands on, three times |
| Battery low | Three slow steps down, each darker |
| Battery almost empty | The same steps down, twice in a hurry |
| Charging | Four steps up, back to the note where it began, and the glass starts to sing |
| Message | A quick turn, one step up and back |
| Reminder | The same step twice, unhurried |
| Alarm | Eight steps up, and the ninth is the first again: it climbs and is never any higher |
| Question | One wide step up, to the note just under the last, and there it waits |
| Permission | Two knocks on thick glass, and a step up that stands |
| Screenshot | Two small touches of glass, open and shut |
| Volume | One step that stays where it is |

## Silk

Cloth and silk strings. The Silk wallpaper of Impossible OS is read from left to right like sheet music: height is pitch and light is loudness.

| Sound | What it says |
| --- | --- |
| Startup | The folds swell, and two strings open where they cross |
| Shutdown | The picture from right to left |
| Notification | Two strings a third apart, then two higher ones wide apart to the left and right |
| Error | A thread snags and the strings close in |
| Recycle Bin | The cloth slides off with a swish |
| Click | A fingertip on silk |
| Device connected | A thread goes through the cloth, a fifth up |
| Device removed | The thread is drawn out again |
| Device failed | The needle meets a knot three times |
| Battery low | The cloth hangs lower with each of three strings |
| Battery almost empty | The three strings twice, pulled short |
| Charging | Three strings climb, and the fold fills with light |
| Message | A quick turn on one string |
| Reminder | One string twice, and a little of the fold behind the second |
| Alarm | Two strings take turns, as cloth is shaken out at a window |
| Question | Two strings up, and the second leans further |
| Permission | Two short tugs at one string, and the fifth above it stands |
| Screenshot | A fold pulled tight and let go |
| Volume | One short string |

## How do I change the default set?

Set `default` in [`manifest.json`](../manifest.json) to the `id` of another set. The website takes it from there. Run `python3 tools/readme.py --write` afterwards, and move the word "default" in the table of the [README](../README.md) and on this page; the tests say when one was forgotten.
