-- Chooses an alert sound in System Settings, as a person does: osascript settings.applescript <name of the sound>
-- What it sees on the way goes to the log, so that a run that ends without a choice says where it stood.
on run {wanted}
	do shell script "open 'x-apple.systempreferences:com.apple.Sound-Settings.extension'"
	log "asked for the page"
	tell application "System Events"
		repeat 60 times
			if exists window 1 of process "System Settings" then exit repeat
			delay 0.5
		end repeat
		log "the window is there: " & (name of window 1 of process "System Settings")
		tell process "System Settings"
			set frontmost to true
			delay 3
			set popups to {}
			repeat 5 times
				set parts to entire contents of window 1
				log "parts: " & (count of parts)
				repeat with one in parts
					set what to ""
					try
						set what to role of one
					end try
					if what is "AXPopUpButton" then set end of popups to contents of one
				end repeat
				if (count of popups) > 0 then exit repeat
				delay 2
			end repeat
			log "lists to press: " & (count of popups)
			repeat with one in popups
				log "a list with " & (value of one as text)
				perform action "AXPress" of one
				delay 1
				set names to name of every menu item of menu 1 of one
				if names contains wanted then
					click menu item wanted of menu 1 of one
					delay 1
					set shown to value of one as text
					if shown is not wanted then error "the list shows " & shown
					tell application "System Settings" to quit
					return "chosen in System Settings: " & shown
				end if
				set AppleScript's text item delimiters to ", "
				log "it has " & (names as text)
				key code 53
				delay 0.5
			end repeat
			error "no list has " & wanted
		end tell
	end tell
end run
