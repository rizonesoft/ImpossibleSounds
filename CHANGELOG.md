# What changed

A sound that is replaced, added or taken away gets a line here. Each version is [a release](https://github.com/rizonesoft/ImpossibleSounds/releases) with its archives and checksums.

## 1.3.1 (2026-12-24)

The script for Windows never reads or deletes a file in a folder that is not its own, also when you moved the folder of the sounds away. What you had before is not known then, so Windows plays its own sounds again. The sounds are the same as in 1.3.0. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/windows.md).

## 1.3.0 (2026-12-24)

The three sets for Windows 11, and alert sounds for the Mac. The sounds are the same as in 1.2.4, to the byte.

- **Windows 11:** `impossible-sounds-windows-1.3.0.zip` makes the three sets sound schemes of Windows. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/windows.md).
- **Mac:** `impossible-sounds-mac-1.3.0.zip` has nine alert sounds to choose from. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/mac.md).

Each guide also says how to take them out again.

## 1.2.4 (2026-12-24)

The script for Linux asks GNOME itself, on every desktop and with nothing else to install, whether you ever chose a sound theme. When you take the sounds out, a setting that was not there before is gone again. The sounds and the themes are the same as in 1.2.3. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/linux.md).

## 1.2.3 (2026-12-24)

The script for Linux chooses the set in GNOME on every desktop, with nothing else to install first, and gives back the theme that played before. The sounds and the themes are the same as in 1.2.2. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/linux.md).

## 1.2.2 (2026-12-24)

The script for Linux gives back what GNOME had before also when it is taken out in a place where nothing can tell whether that was chosen by hand, and an answer that fails is no longer taken for "nobody chose". The sounds and the themes are the same as in 1.2.1. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/linux.md).

## 1.2.1 (2026-12-24)

The script for Linux asks GNOME itself whether you ever chose a sound theme, and gives back exactly that. Where nothing can tell, it leaves the choice of GNOME alone and says so, instead of ending. The sounds and the themes are the same as in 1.2.0. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/linux.md).

## 1.2.0 (2026-12-24)

The three sets for Linux desktops. The sounds are the same as in 1.1.0, to the byte.

`impossible-sounds-linux-1.2.0.tar.gz` puts them into the sound settings of GNOME and KDE, without root, and takes them out again. [How to put them in](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/linux.md).

## 1.1.0 (2026-12-24)

Thirteen new sounds in each set, for what a desktop says besides the first six. The six of 1.0.0 are the same, to the byte.

- **Devices:** connected, removed, and one that could not be used.
- **Power:** battery low, battery almost empty, charging.
- **People and time:** a message, a reminder, and an alarm that goes round without a gap until it is stopped.
- **Answers:** a question, a permission, a screenshot and the volume.

Each set now has 19 sounds, in both qualities. [How to use them](https://github.com/rizonesoft/ImpossibleSounds/blob/main/docs/use.md) says how a program repeats the alarm and stops it.

## 1.0.0 (2026-12-24)

The first release: three complete sets of system sounds, each with startup, shutdown, notification, error, Recycle Bin and click.

- **Four notes**, the default: felt piano, wood and humming.
- **The endless rise**: glass, on a staircase that climbs and lands where it began.
- **Silk**: cloth and silk strings, read from the Silk wallpaper.

Every sound comes as a master (48 kHz, 24-bit, stereo) and in the OS format (22,050 Hz, 16-bit, mono). Each archive has its own `manifest.json`, and `SHA256SUMS` has the checksum of every archive.
