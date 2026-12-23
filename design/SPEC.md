# What the page and the sounds have to be

## The page

The operator chose this page after hearing the three sets on it (2026-12-23) and wants it kept almost exactly. A change of its look is theirs to make; repairs, access and more sounds are not.

| Part | What it does |
| --- | --- |
| Family header | The name, the links of this website, light and dark, the same on all family websites |
| Set picker | Four notes (default), The endless rise, Silk; one press changes the set and keeps the event |
| Picture of the sound | Drawn from the sound itself by `tools/pictures.py`; follows while it plays; a press starts from there |
| Sound list | The events with their moment and length; a press plays; the playing one is marked |
| Quality | Master (48 kHz, 24 bit) and standard (44.1 kHz, 16 bit); what is heard is the file that is downloaded |
| Downloads | The file, the set and all sets, with size |
| Family footer | Every other website of the family |

- Nothing plays before a press. Escape stops.
- Widths: 390 and 1280 pixels are drawn on purpose; everything between flows.
- Light and dark both, from the system first, then from the switch.
- Every control works by keyboard and by touch, and has a name for a screen reader.
- With "reduce motion" the picture does not move.
- Colours and type come from the site kit in `tools/common/site/`.

## The sounds

A sound says one thing, once, and gets out of the way. [What a sound has to pass](../docs/quality.md) holds the numbers. Nothing here is a sample or a recording, and nothing is taken from anybody else.
