# Which sound belongs to which event?

A desktop has many more events than sounds. This page says which sound each event gets, and which events stay silent on purpose. A program that follows it never surprises anybody with the wrong sound. The same map for programs is [`events.json`](../events.json).

## When does a program play a sound?

1. **Name the event, never a file.** The person chooses the set, and the desktop finds the file.
2. **One happening, one sound.** Ten files that are copied together end with one sound.
3. **Stay silent for what the person just did and sees.** A window that opens is its own answer.
4. **Never let a sound be the only sign.** Show the same thing on the screen, for people who hear badly or have the sound off.
5. **Leave clicks off.** `control-pressed` sounds only when the person has switched it on.
6. **Play nothing for an event without a sound.** The reason stands below. Never borrow the sound of another event for it.

### Three examples of right

<!-- right -->
| What happens | Event |
| --- | --- |
| A download of ten minutes ends while the person writes a letter | `task-done` |
| A file cannot be saved, and a window says why | `failure` |
| A folder with 200 files goes into the Recycle Bin | `file-binned`, once |
<!-- /right -->

### Three examples of wrong

<!-- wrong -->
| What a program did | Event | Rule |
| --- | --- | --- |
| It played the notification each time its window opened | `window` | 3 |
| It played the error once for each of 40 files that failed together | `failure` | 2 |
| It only made a sound when the battery was low, and showed nothing | `battery-low` | 4 |
<!-- /wrong -->

## Which events have a sound?

<!-- made:heard -->
| Event | When | Sound |
| --- | --- | --- |
| `desktop-open` | The desktop opens after signing in | `startup` |
| `desktop-close` | The person signs out, or the computer shuts down | `shutdown` |
| `notification` | A program tells something that the person did not wait for | `notify` |
| `task-done` | Something that ran in the background has ended well | `notify` |
| `mail` | Mail arrives | `notify` |
| `update-ready` | An update can be installed | `notify` |
| `window-calls` | A window that is not in front needs the person | `notify` |
| `failure` | Something the person wanted did not work, and a window says why | `error` |
| `refused` | What the person just tried is not possible here | `error` |
| `program-crashed` | A program stopped by itself | `error` |
| `network-failed` | The person asked for a connection and got none | `error` |
| `sleep-failed` | The computer could not go to sleep | `error` |
| `file-binned` | A file goes into the Recycle Bin | `recycle` |
| `bin-emptied` | The Recycle Bin is emptied | `recycle` |
| `control-pressed` | A control is pressed; off until the person switches it on | `click` |
| `device-connected` | A device is plugged in or comes near, and can be used | `device-in` |
| `device-removed` | A device is gone | `device-out` |
| `device-failed` | A device is plugged in and does not work | `device-failed` |
| `battery-low` | The battery will soon be empty | `battery-low` |
| `battery-critical` | The computer will switch off within minutes | `battery-critical` |
| `power-connected` | The power cable is plugged in | `charging` |
| `message` | Somebody wrote to the person | `message` |
| `reminder` | Something in the calendar begins soon | `reminder` |
| `alarm` | An alarm or a timer is due; it goes on until it is stopped | `alarm` |
| `question` | A program cannot go on without an answer | `question` |
| `warning` | Something may be lost if the person goes on, and a window asks first | `question` |
| `permission` | A program asks for the rights of an administrator | `permission` |
| `picture-taken` | A picture of the screen or a photo was taken | `screenshot` |
| `volume-changed` | The loudness is changed, and the sound shows how loud it is now | `volume` |
<!-- /made:heard -->

## Which events are silent, and why?

**Left to the system** means that another program owns the sound, such as the ring of a call. A theme or a scheme never switches such a sound off. In `events.json` these rows have `"left": true`.

<!-- made:silent -->
- `computer-on`: The computer starts, before anybody has signed in. The desktop has its own sound a few seconds later, and one is enough.
- `session-locked`: The screen is locked or unlocked. The person did it and sees it, many times a day.
- `sleep`: The computer goes to sleep or wakes, or its lid is moved. Whoever closes a lid wants quiet, and whoever opens it sees that it is awake.
- `network-changed`: The connection is lost or is there again. With a weak signal this happens again and again. What fails because of it has its own sound.
- `battery-fine`: The battery is half empty or full, or the cable was pulled out. Nothing has to be done yet, and the sound for a low battery comes in time.
- `call`: Somebody calls. A call needs a ring tone that the person knows from afar, and the program that takes calls brings it. Left to the system.
- `call-tones`: A call is dialled, engaged, lost or ended. These are tones of the telephone, and the program that calls brings them. Left to the system.
- `message-sent`: A message or a mail is sent. The person just did it and sees it leave. When it fails, that is a failure and has its sound.
- `window-in-front-calls`: The window in front needs the person. The person is looking at it.
- `deleted`: Something is deleted for good. The question before it had its sound, and what follows was asked for.
- `control-released`: A control is let go. One press has one sound.
- `menu`: A menu or a hint opens, changes or closes. It follows the pointer, and would sound all day.
- `window`: A window opens, closes, moves or changes its size, or another one comes to the front. The person did it and sees it, hundreds of times a day.
- `scrolling`: A page is scrolled or reaches its end. It never stops, and a sound would not either.
- `dragging`: Something is picked up or put down. The person sees it in the hand. Only a place that does not take it has a sound.
- `typing-help`: A word is completed while typing. It happens with every word.
- `search`: A search ends, with or without a result. The person waits for it and reads the answer.
- `service`: A program signs in to a service or out of it. It happens by itself, and nothing has to be done.
- `theme-changed`: The look or the set of sounds is changed. The person sees it, and hears the new set with the next event.
- `web-page`: A page of the web is opened, or something on it is held back. These names are left over from a browser of long ago, and today's show it in their window.
- `speech`: The computer listens, stops listening or did not understand. The microphone would hear it, so the program that listens decides. Left to the system.
- `camera`: A camera finds its focus or counts down. The camera program counts in its own way. The picture itself has a sound. Left to the system.
- `speaker-test`: A loudspeaker is tested. It needs a voice that names the loudspeaker, or a tone made for measuring. Left to the system.
- `game`: Something happens in a game. Each game has its own sounds. Left to the system.
<!-- /made:silent -->

## What do other systems call these events?

The names of Windows 11 are those of its sound settings in the registry, and the names of Linux are those of the [freedesktop sound naming specification](https://specifications.freedesktop.org/sound-naming-spec/latest/) 0.2. Each stands once, spelled as its owner spells it; `Explorer/` and `sapisvr/` name the program that Windows lists it under, and names without one stand under `.Default`. A Mac has one alert sound that the person chooses, so it has no such names.

<!-- made:names -->
- `desktop-open`: Windows `WindowsLogon`; Linux `desktop-login`
- `desktop-close`: Windows `WindowsLogoff`, `SystemExit`; Linux `desktop-logout`, `system-shutdown`
- `notification`: Windows `Notification.Default`, `SystemNotification`, `SystemAsterisk`, `FaxBeep`; Linux `dialog-information`, `bell-terminal`
- `task-done`: Windows `PrintComplete`, `Notification.Proximity`; Linux `complete-download`, `complete-copy`, `complete-scan`, `complete-media-burn`, `complete-media-rip`
- `mail`: Windows `MailBeep`, `Notification.Mail`; Linux `message-new-email`
- `update-ready`: Linux `software-update-available`, `software-update-urgent`
- `window-calls`: Linux `window-attention-inactive`
- `failure`: Windows `SystemHand`; Linux `dialog-error`
- `refused`: Windows `.Default`; Linux `bell-window-system`, `drag-fail`
- `program-crashed`: Windows `AppGPFault`
- `network-failed`: Linux `network-connectivity-error`
- `sleep-failed`: Linux `suspend-error`
- `file-binned`: Linux `file-trash`
- `bin-emptied`: Windows `Explorer/EmptyRecycleBin`; Linux `trash-empty`
- `control-pressed`: Windows `CCSelect`, `MenuCommand`; Linux `button-pressed`, `button-toggle-on`, `button-toggle-off`, `menu-click`, `link-pressed`, `item-selected`, `notebook-tab-changed`, `dialog-ok`, `dialog-cancel`, `expander-toggle-on`, `expander-toggle-off`
- `device-connected`: Windows `DeviceConnect`, `ProximityConnection`; Linux `device-added`
- `device-removed`: Windows `DeviceDisconnect`; Linux `device-removed`
- `device-failed`: Windows `DeviceFail`
- `battery-low`: Windows `LowBatteryAlarm`; Linux `battery-low`, `power-unplug-battery-low`
- `battery-critical`: Windows `CriticalBatteryAlarm`
- `power-connected`: Linux `power-plug`
- `message`: Windows `Notification.IM`, `Notification.SMS`, `MessageNudge`; Linux `message-new-instant`
- `reminder`: Windows `Notification.Reminder`
- `alarm`: Windows `Notification.Looping.Alarm`, `Notification.Looping.Alarm2`, `Notification.Looping.Alarm3`, `Notification.Looping.Alarm4`, `Notification.Looping.Alarm5`, `Notification.Looping.Alarm6`, `Notification.Looping.Alarm7`, `Notification.Looping.Alarm8`, `Notification.Looping.Alarm9`, `Notification.Looping.Alarm10`; Linux `alarm-clock-elapsed`
- `question`: Windows `SystemQuestion`; Linux `dialog-question`
- `warning`: Windows `SystemExclamation`; Linux `dialog-warning`
- `permission`: Windows `WindowsUAC`
- `picture-taken`: Linux `screen-capture`, `camera-shutter`
- `volume-changed`: Linux `audio-volume-change`
- `computer-on`: Linux `system-bootup`, `system-ready`
- `session-locked`: Windows `WindowsUnlock`; Linux `desktop-screen-lock`
- `sleep`: Linux `suspend-start`, `suspend-resume`, `lid-open`, `lid-close`
- `network-changed`: Linux `network-connectivity-lost`, `network-connectivity-established`
- `battery-fine`: Linux `battery-caution`, `battery-full`, `power-unplug`
- `call`: Windows `Notification.Looping.Call`, `Notification.Looping.Call2`, `Notification.Looping.Call3`, `Notification.Looping.Call4`, `Notification.Looping.Call5`, `Notification.Looping.Call6`, `Notification.Looping.Call7`, `Notification.Looping.Call8`, `Notification.Looping.Call9`, `Notification.Looping.Call10`; Linux `phone-incoming-call`
- `call-tones`: Linux `phone-outgoing-calling`, `phone-outgoing-busy`, `phone-hangup`, `phone-failure`
- `message-sent`: Linux `message-sent-instant`, `message-sent-email`
- `window-in-front-calls`: Linux `window-attention-active`
- `deleted`: Linux `item-deleted`
- `control-released`: Linux `button-released`, `link-released`
- `menu`: Windows `MenuPopup`, `Explorer/MoveMenuItem`; Linux `menu-popup`, `menu-popdown`, `menu-replace`, `tooltip-popup`, `tooltip-popdown`
- `window`: Windows `Open`, `Close`, `Minimize`, `Maximize`, `RestoreDown`, `RestoreUp`; Linux `window-new`, `window-close`, `window-slide-in`, `window-slide-out`, `window-minimized`, `window-unminimized`, `window-maximized`, `window-unmaximized`, `window-inactive-click`, `window-move-start`, `window-move-end`, `window-resize-start`, `window-resize-end`, `window-switch`, `desktop-switch-left`, `desktop-switch-right`
- `scrolling`: Linux `scroll-up`, `scroll-down`, `scroll-left`, `scroll-right`, `scroll-up-end`, `scroll-down-end`, `scroll-left-end`, `scroll-right-end`
- `dragging`: Linux `drag-start`, `drag-accept`
- `typing-help`: Linux `completion-sucess`, `completion-fail`, `completion-partial`, `completion-rotation`
- `search`: Linux `search-results`, `search-results-empty`
- `service`: Linux `service-login`, `service-logout`
- `theme-changed`: Windows `ChangeTheme`
- `web-page`: Windows `ShowBand`, `Explorer/ActivatingDocument`, `Explorer/BlockedPopup`, `Explorer/FeedDiscovered`, `Explorer/Navigating`, `Explorer/SecurityBand`
- `speech`: Windows `sapisvr/DisNumbersSound`, `sapisvr/HubOffSound`, `sapisvr/HubOnSound`, `sapisvr/HubSleepSound`, `sapisvr/MisrecoSound`, `sapisvr/PanelSound`
- `camera`: Linux `camera-focus`, `count-down`
- `speaker-test`: Linux `audio-channel-left`, `audio-channel-right`, `audio-channel-front-left`, `audio-channel-front-right`, `audio-channel-front-center`, `audio-channel-rear-left`, `audio-channel-rear-right`, `audio-channel-rear-center`, `audio-channel-lfe`, `audio-channel-side-left`, `audio-channel-side-right`, `audio-test-signal`
- `game`: Linux `game-over-winner`, `game-over-loser`, `game-card-shuffle`, `game-human-move`, `game-computer-move`
<!-- /made:names -->

## How does Impossible OS use the map?

The name of a sound is `SOUND_` and its name here in capitals, with `_` for `-`: `notify` is `SOUND_NOTIFY`, and `device-in` is `SOUND_DEVICE_IN`. An importer reads [`events.json`](../events.json) for the event and [`manifest.json`](../manifest.json) for the file. When the event has a reason in place of a sound, it plays nothing.
