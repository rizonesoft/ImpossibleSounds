# Which sound belongs to which event?

A desktop has many more events than sounds. This page says which sound each event gets, and which events stay silent on purpose. A program that follows it never surprises anybody with the wrong sound. The same map for programs is [`events.json`](../events.json).

## When does a program play a sound?

1. **Name the event, never a file.** The person chooses the set, and the desktop finds the file.
2. **One happening, one sound.** Ten files that are copied together end with one sound.
3. **Stay silent for what the person just did and sees.** A window that opens is its own answer.
4. **Never let a sound be the only sign.** Show the same thing on the screen, for people who hear badly or have the sound off.
5. **Leave clicks off.** `control-pressed` sounds only when the person has switched it on.
6. **Play nothing for an event without a sound.** An event marked "not made yet" stays silent until its set has the sound, and never borrows another one.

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
| `control-pressed` | A button, a menu entry or another control is pressed; off until the person switches it on | `click` |
| `device-connected` | A device is plugged in or comes near, and can be used | `device-in`, not made yet |
| `device-removed` | A device is gone | `device-out`, not made yet |
| `device-failed` | A device is plugged in and does not work | `device-failed`, not made yet |
| `battery-low` | The battery will soon be empty | `battery-low`, not made yet |
| `battery-critical` | The computer will switch off within minutes | `battery-critical`, not made yet |
| `charging` | The power cable is in, and the battery charges | `charging`, not made yet |
| `message` | Somebody wrote to the person | `message`, not made yet |
| `reminder` | Something in the calendar begins soon | `reminder`, not made yet |
| `alarm` | An alarm or a timer that the person set is due; it goes on until it is stopped | `alarm`, not made yet |
| `question` | A program cannot go on without an answer | `question`, not made yet |
| `warning` | Something may be lost if the person goes on, and a window asks first | `question`, not made yet |
| `permission` | A program asks for the rights of an administrator | `permission`, not made yet |
| `picture-taken` | A picture of the screen or a photo was taken | `screenshot`, not made yet |
| `volume-changed` | The loudness is changed, and the sound shows how loud it is now | `volume`, not made yet |
<!-- /made:heard -->

## Which events are silent, and why?

<!-- made:silent -->
| Event | When | Why it is silent |
| --- | --- | --- |
| `computer-on` | The computer starts, before anybody has signed in | The desktop has its own sound a few seconds later, and one is enough. |
| `session-locked` | The screen is locked or unlocked | The person did it and sees it, many times a day. |
| `sleep` | The computer goes to sleep or wakes, or its lid is moved | Whoever closes a lid wants quiet, and whoever opens it sees that it is awake. |
| `network-changed` | The connection is lost or is there again | With a weak signal this happens again and again. What fails because of it has its own sound. |
| `battery-fine` | The battery is half empty or full, or the cable was pulled out | Nothing has to be done yet, and the sound for a low battery comes in time. |
| `call` | Somebody calls | A call needs a ring tone that the person knows from afar, and the program that takes calls brings it. |
| `call-tones` | A call is dialled, engaged, lost or ended | These are tones of the telephone, and the program that calls brings them. |
| `message-sent` | A message or a mail is sent | The person just did it and sees it leave. When it fails, that is a failure and has its sound. |
| `window-in-front-calls` | The window in front needs the person | The person is looking at it. |
| `deleted` | Something is deleted for good | The question before it had its sound, and what follows was asked for. |
| `control-released` | A control is let go | One press has one sound. |
| `menu` | A menu or a hint opens, changes or closes | It follows the pointer, and would sound all day. |
| `window` | A window opens, closes, moves or changes its size, or another one comes to the front | The person did it and sees it, hundreds of times a day. |
| `scrolling` | A page is scrolled or reaches its end | It never stops, and a sound would not either. |
| `dragging` | Something is picked up or put down | The person sees it in the hand. Only a place that does not take it has a sound. |
| `typing-help` | A word is completed while typing | It happens with every word. |
| `search` | A search ends, with or without a result | The person waits for it and reads the answer. |
| `service` | A program signs in to a service or out of it | It happens by itself, and nothing has to be done. |
| `theme-changed` | The look or the set of sounds is changed | The person sees it, and hears the new set with the next event. |
| `web-page` | A page of the web is opened, or something on it is held back | These names are left over from a browser of long ago, and today's show it in their window. |
| `speech` | The computer listens, stops listening or did not understand | The microphone would hear it, so the program that listens decides. |
| `camera` | A camera finds its focus or counts down | The camera program counts in its own way. The picture itself has a sound. |
| `speaker-test` | A loudspeaker is tested | It needs a voice that names the loudspeaker, or a tone made for measuring. |
| `game` | Something happens in a game | Each game has its own sounds. |
<!-- /made:silent -->

## What do other systems call these events?

The names of Windows 11 are those of its sound settings in the registry, and the names of Linux are those of the [freedesktop sound naming specification](https://specifications.freedesktop.org/sound-naming-spec/latest/) 0.2. Each stands in one row, spelled as its owner spells it. A Mac has one alert sound that the person chooses, so it has no such names.

<!-- made:names -->
| Event | Windows | Linux |
| --- | --- | --- |
| `desktop-open` | `WindowsLogon` | `desktop-login` |
| `desktop-close` | `WindowsLogoff`, `SystemExit` | `desktop-logout`, `system-shutdown` |
| `notification` | `Notification.Default`, `SystemNotification`, `SystemAsterisk`, `FaxBeep` | `dialog-information`, `bell-terminal` |
| `task-done` | `PrintComplete`, `Notification.Proximity` | `complete-download`, `complete-copy`, `complete-scan`, `complete-media-burn`, `complete-media-rip` |
| `mail` | `MailBeep`, `Notification.Mail` | `message-new-email` |
| `update-ready` | none | `software-update-available`, `software-update-urgent` |
| `window-calls` | none | `window-attention-inactive` |
| `failure` | `SystemHand` | `dialog-error` |
| `refused` | `.Default` | `bell-window-system`, `drag-fail` |
| `program-crashed` | `AppGPFault` | none |
| `network-failed` | none | `network-connectivity-error` |
| `sleep-failed` | none | `suspend-error` |
| `file-binned` | none | `file-trash` |
| `bin-emptied` | `Explorer/EmptyRecycleBin` | `trash-empty` |
| `control-pressed` | `CCSelect`, `MenuCommand` | `button-pressed`, `button-toggle-on`, `button-toggle-off`, `menu-click`, `link-pressed`, `item-selected`, `notebook-tab-changed`, `dialog-ok`, `dialog-cancel`, `expander-toggle-on`, `expander-toggle-off` |
| `device-connected` | `DeviceConnect`, `ProximityConnection` | `device-added` |
| `device-removed` | `DeviceDisconnect` | `device-removed` |
| `device-failed` | `DeviceFail` | none |
| `battery-low` | `LowBatteryAlarm` | `battery-low`, `power-unplug-battery-low` |
| `battery-critical` | `CriticalBatteryAlarm` | none |
| `charging` | none | `power-plug` |
| `message` | `Notification.IM`, `Notification.SMS`, `MessageNudge` | `message-new-instant` |
| `reminder` | `Notification.Reminder` | none |
| `alarm` | `Notification.Looping.Alarm`, `Notification.Looping.Alarm2`, `Notification.Looping.Alarm3`, `Notification.Looping.Alarm4`, `Notification.Looping.Alarm5`, `Notification.Looping.Alarm6`, `Notification.Looping.Alarm7`, `Notification.Looping.Alarm8`, `Notification.Looping.Alarm9`, `Notification.Looping.Alarm10` | `alarm-clock-elapsed` |
| `question` | `SystemQuestion` | `dialog-question` |
| `warning` | `SystemExclamation` | `dialog-warning` |
| `permission` | `WindowsUAC` | none |
| `picture-taken` | none | `screen-capture`, `camera-shutter` |
| `volume-changed` | none | `audio-volume-change` |
| `computer-on` | none | `system-bootup`, `system-ready` |
| `session-locked` | `WindowsUnlock` | `desktop-screen-lock` |
| `sleep` | none | `suspend-start`, `suspend-resume`, `lid-open`, `lid-close` |
| `network-changed` | none | `network-connectivity-lost`, `network-connectivity-established` |
| `battery-fine` | none | `battery-caution`, `battery-full`, `power-unplug` |
| `call` | `Notification.Looping.Call`, `Notification.Looping.Call2`, `Notification.Looping.Call3`, `Notification.Looping.Call4`, `Notification.Looping.Call5`, `Notification.Looping.Call6`, `Notification.Looping.Call7`, `Notification.Looping.Call8`, `Notification.Looping.Call9`, `Notification.Looping.Call10` | `phone-incoming-call` |
| `call-tones` | none | `phone-outgoing-calling`, `phone-outgoing-busy`, `phone-hangup`, `phone-failure` |
| `message-sent` | none | `message-sent-instant`, `message-sent-email` |
| `window-in-front-calls` | none | `window-attention-active` |
| `deleted` | none | `item-deleted` |
| `control-released` | none | `button-released`, `link-released` |
| `menu` | `MenuPopup`, `Explorer/MoveMenuItem` | `menu-popup`, `menu-popdown`, `menu-replace`, `tooltip-popup`, `tooltip-popdown` |
| `window` | `Open`, `Close`, `Minimize`, `Maximize`, `RestoreDown`, `RestoreUp` | `window-new`, `window-close`, `window-slide-in`, `window-slide-out`, `window-minimized`, `window-unminimized`, `window-maximized`, `window-unmaximized`, `window-inactive-click`, `window-move-start`, `window-move-end`, `window-resize-start`, `window-resize-end`, `window-switch`, `desktop-switch-left`, `desktop-switch-right` |
| `scrolling` | none | `scroll-up`, `scroll-down`, `scroll-left`, `scroll-right`, `scroll-up-end`, `scroll-down-end`, `scroll-left-end`, `scroll-right-end` |
| `dragging` | none | `drag-start`, `drag-accept` |
| `typing-help` | none | `completion-sucess`, `completion-fail`, `completion-partial`, `completion-rotation` |
| `search` | none | `search-results`, `search-results-empty` |
| `service` | none | `service-login`, `service-logout` |
| `theme-changed` | `ChangeTheme` | none |
| `web-page` | `ShowBand`, `Explorer/ActivatingDocument`, `Explorer/BlockedPopup`, `Explorer/FeedDiscovered`, `Explorer/Navigating`, `Explorer/SecurityBand` | none |
| `speech` | `sapisvr/DisNumbersSound`, `sapisvr/HubOffSound`, `sapisvr/HubOnSound`, `sapisvr/HubSleepSound`, `sapisvr/MisrecoSound`, `sapisvr/PanelSound` | none |
| `camera` | none | `camera-focus`, `count-down` |
| `speaker-test` | none | `audio-channel-left`, `audio-channel-right`, `audio-channel-front-left`, `audio-channel-front-right`, `audio-channel-front-center`, `audio-channel-rear-left`, `audio-channel-rear-right`, `audio-channel-rear-center`, `audio-channel-lfe`, `audio-channel-side-left`, `audio-channel-side-right`, `audio-test-signal` |
| `game` | none | `game-over-winner`, `game-over-loser`, `game-card-shuffle`, `game-human-move`, `game-computer-move` |
<!-- /made:names -->

## How does Impossible OS use the map?

The name of a sound is `SOUND_` and its name here in capitals, with `_` for `-`: `notify` is `SOUND_NOTIFY`, and `device-in` will be `SOUND_DEVICE_IN`. An importer reads [`events.json`](../events.json) for the event and [`manifest.json`](../manifest.json) for the file. When a sound is not in the manifest, or the event has a reason in place of a sound, it plays nothing.
