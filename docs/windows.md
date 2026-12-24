# Impossible Sounds on Windows 11

One script makes the three sets sound schemes of Windows. It needs no administrator, changes only your own account, and takes everything out again.

## How do I put them in?

1. Take `impossible-sounds-windows-<version>.zip` from [the newest release](https://github.com/rizonesoft/ImpossibleSounds/releases/latest). The other archives there hold plain WAV files for programs.
2. Open PowerShell from the Start menu, the usual one and not as administrator, and unpack it:

<!-- run:unpack -->
```
cd ~\Downloads
Expand-Archive impossible-sounds-windows-*.zip -DestinationPath sounds-for-windows
cd sounds-for-windows\*
```

3. Put the sounds in and choose a set: `four-notes`, `endless-rise` or `silk`.

<!-- run:install -->
```
powershell -ExecutionPolicy Bypass -File install.ps1 -Set four-notes
```

Windows plays them from now on. To change to another set, run the third step with its name.

You can also choose it in Windows: Settings, System, Sound, More sound settings, Sounds, Sound Scheme. Windows does not list every event there: signing in, signing out, shutting down and the alarms then keep the set that you had before. The script changes them all.

## What does `-ExecutionPolicy Bypass` mean?

Windows does not start scripts from the internet unless you say so. These words allow it for this one run. The setting of your computer stays as it is. Read [the script](../install/windows.ps1) first, if you want to know what you allow. Where an organisation has forbidden scripts, Windows refuses this one as well.

## Can buttons click?

Yes, when you ask for it. Windows has no switch for clicks, so the script leaves them empty. To switch them on:

1. Open Settings, System, Sound, More sound settings, and there the page Sounds.
2. Choose the event Select, then Browse, and take `click.wav` from the folder of your set. This opens the folder:

<!-- run:folder -->
```
explorer (Get-Item "$env:LOCALAPPDATA\Impossible Sounds\*\sounds")
```

3. Do the same for the event Menu command, and press OK.

To take the click back, choose `(None)` for the two events. When you change to another set with the script, the click changes with it.

## Which sound plays when?

[The list of events](events.md) says it, with the Windows name of each. Events that are silent on purpose stay silent. Calls, speech and the sounds of other programs keep what you have.

## How do I take them out?

In the same folder:

<!-- run:remove -->
```
powershell -ExecutionPolicy Bypass -File install.ps1 -Remove
```

The sounds that you had before are chosen again. A sound or a scheme that you chose yourself in the meantime stays, and so does each file that it needs.

## What does the script change?

- The folder `%LOCALAPPDATA%\Impossible Sounds`, with the sounds and a note of what you had before.
- Three schemes, `ImpossibleFourNotes`, `ImpossibleEndlessRise` and `ImpossibleSilk`, and the sound of each event, below `HKEY_CURRENT_USER\AppEvents\Schemes`.

It checks every file before it changes anything. A folder or a scheme of the same name that is not from here stays as it is; an empty folder of that name is used, and is there again when the sounds go.
