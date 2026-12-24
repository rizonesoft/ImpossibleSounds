# Impossible Sounds on a Mac

A Mac has one alert sound for the whole system. Nine files give you that choice: the notification, the error and the message of each set.

## How do I put them in?

1. Take `impossible-sounds-mac-<version>.zip` from [the newest release](https://github.com/rizonesoft/ImpossibleSounds/releases/latest). Safari unpacks it by itself; otherwise open it once in Downloads.
2. In the Finder choose Go, Go to Folder, and write `~/Library/Sounds`.
3. Drag the nine files whose names begin with "Impossible" into that folder.

The same in Terminal, which also makes the folder when there is none and keeps every file that is there already:

<!-- run:put -->
```
newest=$(ls -d ~/Downloads/impossible-sounds-mac-*/ | sort -V | tail -1)
mkdir -p ~/Library/Sounds
half=~/Library/Caches/co.impossibleos.sounds
mkdir -p "$half"
cp "$newest"/Impossible*.aiff "$half"/ && mv -n "$half"/*.aiff ~/Library/Sounds/ && rm -r "$half"
```

With more than one download it takes the newest. If it was interrupted, run it again: it brings what is missing. The files are copied to `~/Library/Caches/co.impossibleos.sounds` first and moved when they are whole, so no half of one ever stands among your sounds.

## How do I choose one?

Open System Settings, Sound, and choose it at "Alert sound", for example "Impossible Silk Message". If System Settings was open, close it first. Apple describes the choice in [Change the alert sounds on Mac](https://support.apple.com/guide/mac-help/change-the-alert-sounds-mchlp2207/mac).

## What does a Mac not offer?

A sound for each event. macOS has no theme of sounds: the alert is one sound, and the sounds of mail, messages, the bin and the start of the Mac are not yours to change there. A program may offer sounds of its own; many list what is in `~/Library/Sounds`. To use the other sounds in a program of your own, take [the archive of a set](use.md).

## How do I take them out?

Choose another alert sound in System Settings first: a Mac whose chosen file is gone gives no alert at all until you choose one. Then drag the nine files from `~/Library/Sounds` to the Bin. In Terminal, with the folder still in Downloads:

<!-- run:out -->
```
newest=$(ls -d ~/Downloads/impossible-sounds-mac-*/ | sort -V | tail -1)
for file in "$newest"/Impossible*.aiff; do there=~/Library/Sounds/${file##*/}; cmp -s "$file" "$there" && rm "$there"; done
rm -rf ~/Library/Caches/co.impossibleos.sounds
sound=$(defaults read -g com.apple.sound.beep.sound 2>/dev/null)
case $sound in */Library/Sounds/Impossible\ *) [ -e "$sound" ] || defaults delete -g com.apple.sound.beep.sound ;; esac
```

It takes out only files that are the same as these, to the byte. A file of your own with the same name is another sound, and stays. If the alert that you had chosen went with them, the last two lines give the Mac its own alert back.
