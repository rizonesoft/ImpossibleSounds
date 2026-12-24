# Use the sounds

Take a ZIP from [the website](https://sounds.impossibleos.co/#take), or the files in [`sounds/`](../sounds/). They are ordinary WAV files.

For the whole desktop there is an archive with a script: [for Windows 11](windows.md), and [for GNOME and KDE on Linux](linux.md). [For the Mac](mac.md) there are alert sounds.

## How do I check a download?

[A release](https://github.com/rizonesoft/ImpossibleSounds/releases) has a version that never changes, and a file `SHA256SUMS` with the checksum of each ZIP. Put that file beside what you downloaded.

On Linux, for the ZIPs that are there:

```
sha256sum --check --ignore-missing SHA256SUMS
```

On a Mac:

```
shasum -a 256 --check --ignore-missing SHA256SUMS
```

In PowerShell on Windows, True for each ZIP that is whole:

```powershell
Get-ChildItem *.zip | ForEach-Object { "$($_.Name) $((Get-Content SHA256SUMS) -contains "$((Get-FileHash $_).Hash.ToLower())  $($_.Name)")" }
```

## Which quality do I need?

| Folder | Format | Take it for |
| --- | --- | --- |
| `masters` | 48 kHz, 24-bit, stereo | Films, websites, programs with stereo, and as the source of any other format |
| `os-format` | 22,050 Hz, 16-bit, mono | Small programs and Impossible OS |

## Which name belongs to which event?

<!-- made:files -->
| File | Name in Impossible OS | Plays when |
| --- | --- | --- |
| `startup.wav` | `SOUND_STARTUP` | The desktop opens |
| `shutdown.wav` | `SOUND_SHUTDOWN` | The desktop closes |
| `notify.wav` | `SOUND_NOTIFY` | A program or the system has something to say |
| `error.wav` | `SOUND_ERROR` | Something went wrong |
| `recycle.wav` | `SOUND_RECYCLE` | A file is thrown away |
| `click.wav` | `SOUND_CLICK` | A control is pressed; best left off by default |
| `device-in.wav` | `SOUND_DEVICE_IN` | A device is plugged in and can be used |
| `device-out.wav` | `SOUND_DEVICE_OUT` | A device is gone |
| `device-failed.wav` | `SOUND_DEVICE_FAILED` | A device is plugged in and does not work |
| `battery-low.wav` | `SOUND_BATTERY_LOW` | The battery will soon be empty |
| `battery-critical.wav` | `SOUND_BATTERY_CRITICAL` | The computer will switch off within minutes |
| `charging.wav` | `SOUND_CHARGING` | The power cable is plugged in |
| `message.wav` | `SOUND_MESSAGE` | A person has written to you |
| `reminder.wav` | `SOUND_REMINDER` | Something in the calendar is due |
| `alarm.wav` | `SOUND_ALARM` | An alarm or a timer goes on until it is stopped |
| `question.wav` | `SOUND_QUESTION` | A program cannot go on without an answer |
| `permission.wav` | `SOUND_PERMISSION` | A program asks for the rights of an administrator |
| `screenshot.wav` | `SOUND_SCREENSHOT` | A picture of the screen was taken |
| `volume.wav` | `SOUND_VOLUME` | The loudness was changed, and this is how loud it is now |
<!-- /made:files -->

A desktop has many more events than these. [The map of all events](events.md) says which of them gets which sound, and which stay silent.

## How do I use them in Windows?

1. Unpack a set into a folder that stays where it is.
2. Open Settings, System, Sound, and choose "More sound settings".
3. On the Sounds tab choose an event, such as "Notification", press Browse and pick the file.
4. Press "Save As" to keep the scheme.

## How do I play one on a website?

```html
<audio id="done" src="notify.wav" preload="auto"></audio>
<button onclick="send()">Send 200 pictures</button>
<p id="state" role="status"></p>
<script>
  async function send() {
    const answer = await fetch("/pictures", {method: "POST"});     // takes a while, and the visitor does something else
    document.getElementById("state").textContent = answer.ok ? "All 200 pictures are sent." : "The pictures were not sent.";
    if (answer.ok) document.getElementById("done").play();
  }
</script>
```

A browser plays a sound only after the visitor has pressed something. [Which sound belongs to which event](events.md) says when a sound helps and when silence is better.

## How do I let the alarm go on until it is stopped?

`alarm.wav` is made to be repeated: one turn is exactly 3.6 seconds, and the next one begins on the beat. On a website let the browser repeat it to the sample, as here:

```html
<button onclick="begin()">Set off the alarm</button> <button onclick="end()">Stop</button>
<p id="alarm" role="status"></p>
<script>
  let on = null;     // one alarm at a time
  const say = text => { document.getElementById("alarm").textContent = text; };
  async function begin() {
    if (on) return;
    say("The alarm is loading.");
    let mine = null;
    try {
      mine = on = {sound: new AudioContext(), load: new AbortController()};
      setTimeout(() => mine.load.abort(), 10000);     // a connection that hangs says nothing
      const answer = await fetch("alarm.wav", {signal: mine.load.signal});
      if (!answer.ok) throw Error(answer.status);
      const buffer = await mine.sound.decodeAudioData(await answer.arrayBuffer());
      await Promise.race([mine.sound.resume(), new Promise((_, no) => setTimeout(no, 2000))]);     // a browser that refuses says nothing either
      if (on !== mine) return;     // stopped while it was loading
      const source = new AudioBufferSourceNode(mine.sound, {buffer, loop: true});
      source.connect(mine.sound.destination);
      source.start();
      say("The alarm goes on until you press Stop.");
    } catch {
      if (on === mine) { end(); say("The alarm cannot be played."); }
    }
  }
  function end() {
    const was = on;
    on = null;
    if (was) { was.load.abort(); was.sound.close(); }
    say("");
  }
</script>
```

In a C program for Windows, `PlaySoundW(L"alarm.wav", NULL, SND_FILENAME | SND_ASYNC | SND_LOOP | SND_NODEFAULT)` begins and `PlaySoundW(NULL, NULL, 0)` stops it. Always show a window with a button to stop it as well.

## How do I play one in a C program?

```c
#include <windows.h>
#include <mmsystem.h>   /* link with winmm.lib */

PlaySoundW(L"notify.wav", NULL, SND_FILENAME | SND_ASYNC | SND_NODEFAULT);
```

## How does Impossible OS take them?

It reads [`manifest.json`](../manifest.json), finds the set that `default` names, and takes the `os` file of each event. An importer needs only that file and the paths in it: each path has its size, format and SHA-256.

- Read the length of a sound from the `data` size in the header. The file is longer, because a small content-credentials tag follows the sound.
- A build that takes the sounds names the commit it took them from. It never edits them.

## What do I have to say about the source?

A line such as "Sounds: Impossible Sounds, CC BY 4.0" with a link to `https://sounds.impossibleos.co` is enough. Say so too when you changed a sound.
