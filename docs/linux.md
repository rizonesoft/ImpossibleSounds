# Impossible Sounds on Linux

One script puts the three sets into the sound settings of GNOME and KDE. It needs no administrator, changes only your own account, and takes everything out again.

## How do I put them in?

1. Take `impossible-sounds-linux-<version>.tar.gz` from [the newest release](https://github.com/rizonesoft/ImpossibleSounds/releases/latest). The other archives there hold plain WAV files for programs; a desktop does not find those by itself.
2. Unpack it:

<!-- run:unpack -->
```
cd ~/Downloads
tar -xzf impossible-sounds-linux-*.tar.gz
cd impossible-sounds-linux-*/
```

3. Put the sounds in and choose a set: `four-notes`, `endless-rise` or `silk`.

<!-- run:install -->
```
sh install.sh four-notes
```

4. Sign out and in again, so that every program takes the new sounds.

To change to another set, run the third step with its name, or choose it in System Settings of KDE, under Sounds.

## I hear nothing. What is wrong?

Desktops play sounds only while their event sounds are switched on. In GNOME:

<!-- run:events-on -->
```
gsettings set org.gnome.desktop.sound event-sounds true
```

In KDE, open System Settings, Sounds, and switch the notification sounds on.

GNOME plays the sounds of programs that ask for one by its name. The four alert sounds that GNOME Settings shows are its own, and choosing one of them replaces this theme.

## Can buttons click?

Yes, when you ask for it. The desktop leaves this off, and so does the script. In GNOME, for programs that use GTK 3:

<!-- run:click-on -->
```
gsettings set org.gnome.desktop.sound input-feedback-sounds true
```

## Which sound plays when?

[The list of events](events.md) says it, with the Linux name of each. Names that are silent on purpose stay silent. A call, the test of the loudspeakers, games and the camera keep the sounds of your system. KDE plays `battery-caution` for a low battery, which the list has as silent, and the sound for a low battery when it is almost empty.

## How do I take them out?

In the same folder:

<!-- run:remove -->
```
sh install.sh --remove
```

The sounds that you had before are chosen again. A theme that you chose yourself in the meantime stays. When you use both GNOME and KDE and one of them does not answer, the script says so, and you run it once more there.

## What does the script change?

- The folders `impossible-four-notes`, `impossible-endless-rise` and `impossible-silk` in `~/.local/share/sounds`.
- `theme-name` in `org.gnome.desktop.sound`, when GNOME is there.
- `Theme` under `[Sounds]` in `~/.config/kdeglobals`, when KDE is there.

It checks every file before it changes anything, and a folder of the same name that is not from here stays as it is. A file that you put into one of these folders is never replaced or deleted: the script names it, and you decide.

Proven with the programs of GNOME and KDE in Ubuntu 26.04 and Fedora 43.
