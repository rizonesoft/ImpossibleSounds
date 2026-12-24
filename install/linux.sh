#!/bin/sh
# Impossible Sounds for GNOME and KDE, for one person and without root.
#
#   sh install.sh four-notes      puts the three sets in and chooses this one (or endless-rise, or silk)
#   sh install.sh --remove        takes them out and gives back what was chosen before
#
# Everything is checked and copied first; what was there before is changed at the very end, and comes back when that fails.
set -eu
umask 022

here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
data=${XDG_DATA_HOME:-$HOME/.local/share}
place=$data/sounds
before=$place/.impossible-before     # what was chosen before, and the folders that were made for this
config=${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals
mark='^X-Impossible-Sounds='
gnome=org.gnome.desktop.sound
old='' new='' put='' first=''     # what undo has to put right

fail() { echo "install.sh: $*" >&2; exit 1; }
ours() { [ -d "$1" ] && [ ! -L "$1" ] && grep -q "$mark" "$1/index.theme" 2>/dev/null; }
there() { [ -e "$1" ] || [ -L "$1" ]; }
said() { [ ! -f "$before" ] || sed -n "s/^$1 //p" "$before"; }     # one kind of line of that file

# ---- the settings: "-" stands for "nothing chosen, the default counts"
has_gnome() { command -v gsettings >/dev/null && gsettings get $gnome theme-name >/dev/null 2>&1; }
kde() { command -v "k${1}config6" || command -v "k${1}config5"; }
has_kde() { kde write >/dev/null; }
get_gnome() {
    now=$(gsettings get $gnome theme-name)
    [ "$now" != "$(GSETTINGS_BACKEND=memory gsettings get $gnome theme-name)" ] || now=-
    echo "$now"
}
get_kde() {
    now=$([ ! -f "$config" ] || awk '/^\[/ { on = ($0 == "[Sounds]") } on && sub(/^Theme=/, "") { print; exit }' "$config")
    echo "${now:--}"
}
set_gnome() { if [ "$1" = - ]; then gsettings reset $gnome theme-name; else gsettings set $gnome theme-name "$1"; fi; }
set_kde() {
    if [ "$1" = - ]; then set -- --delete ''; else set -- "$1"; fi
    "$(kde write)" --file kdeglobals --group Sounds --key Theme "$@"
}
mine() { case $1 in impossible-* | "'impossible-"*) true ;; *) false ;; esac; }

heal() {     # a run that was ended in the middle of the change left the old themes aside
    for left in "$place"/.impossible-old.*; do
        for theme in "$left"/*; do
            ! ours "$theme" || there "$place/${theme##*/}" || mv "$theme" "$place/"
        done
    done
    rm -rf "$place"/.impossible-old.* "$place"/.impossible-new.*
}

undo() {
    for theme in $put; do rm -rf "${place:?}/$theme"; done
    [ -z "$old" ] || for theme in "$old"/*; do ! there "$theme" || mv "$theme" "$place/"; done
    [ -z "$old$new" ] || rm -rf "$old" "$new"
    if [ -n "$first" ]; then rm -f "$before"; tidy "$made"; fi
    old='' new='' put='' first=''
}

tidy() { printf '%s\n' "$1" | sed -n 's/^made //p' | while IFS= read -r folder; do rmdir -- "$folder" 2>/dev/null || true; done; }

folders() {     # makes a folder and says which ones were not there, the innermost first
    missing='' at=$1
    while [ ! -d "$at" ]; do
        missing="${missing}made $at
"
        at=$(dirname -- "$at")
    done
    mkdir -p -- "$1"
    printf %s "$missing"
}

check() { (cd "$1" && sha256sum --check --strict --quiet SHA256SUMS >/dev/null 2>&1); }

install() {
    [ -d "$here/sounds/impossible-$1" ] || fail "there is no set $1. Choose one: $(cd "$here/sounds" && echo impossible-* | sed 's/impossible-//g')"
    check "$here" || fail 'a file of the download is missing or damaged. Take the archive again. Nothing was changed.'
    for theme in "$here"/sounds/*; do
        theme=$place/${theme##*/}
        ! there "$theme" || ours "$theme" || fail "$theme is there already and is not from here. Nothing was changed."
    done
    trap undo EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM

    [ -f "$before" ] || first=yes
    made=$(folders "$place") || fail "$place cannot be made. Nothing was changed."
    heal
    new=$(mktemp -d "$place/.impossible-new.XXXXXX") || fail "$place cannot be written. Nothing was changed."
    { cp -RP "$here/sounds" "$here/SHA256SUMS" "$new/" && cp "$here/install.sh" "$here/LICENSE.txt" "$new/" && check "$new"; } 2>/dev/null ||
        fail "the sounds could not be copied to $place. Is the disk full? What was there before is as it was."

    # what was chosen before, unless that was one of these already
    {
        for desktop in gnome kde; do
            now=$("has_$desktop" && "get_$desktop" || true)
            if mine "$now"; then now=$(said $desktop); fi
            [ -z "$now" ] || echo "$desktop $now"
        done
        said made | sed 's/^/made /'
        [ -z "$made" ] || printf '%s\n' "$made"
        if has_kde && [ ! -e "$config" ] || [ -n "$(said config)" ]; then echo "config none"; fi
    } >"$new/before"
    mv "$new/before" "$before"

    old=$(mktemp -d "$place/.impossible-old.XXXXXX")
    for theme in "$new"/sounds/*; do
        theme=${theme##*/}
        ! there "$place/$theme" || mv "$place/$theme" "$old/"
        put="$put $theme"
        mv "$new/sounds/$theme" "$place/"
    done
    trap '' HUP INT TERM     # from here on it is a moment, and it is finished
    put='' first=''
    rm -rf "${old:?}"/* && undo

    chosen=''
    for desktop in gnome kde; do
        "has_$desktop" || continue
        "set_$desktop" "impossible-$1" || true
        case $("get_$desktop") in "impossible-$1" | "'impossible-$1'") chosen="$chosen $desktop" ;; *) echo "The settings of $desktop did not take it: choose it there by its name." >&2 ;; esac
    done
    echo "The sounds are in $place."
    if [ -n "$chosen" ]; then echo "Chosen: $1. Sign out and in again, so that every program plays it."; else echo 'Choose a set in the sound settings of your desktop.'; fi
    if has_gnome && [ "$(gsettings get $gnome event-sounds)" = false ]; then echo "GNOME has its event sounds switched off. This switches them on: gsettings set $gnome event-sounds true"; fi
    if has_kde && [ "$("$(kde read)" --file kdeglobals --group Sounds --key Enable --default true)" = false ]; then echo 'KDE has its notification sounds switched off: System Settings, Sounds.'; fi
}

remove() {
    if ! there "$before" && ! ls -d "$place"/impossible-* >/dev/null 2>&1; then echo 'There is nothing to take out.'; return; fi
    heal
    for desktop in gnome kde; do
        if "has_$desktop" && mine "$("get_$desktop")"; then
            was=$(said $desktop)
            "set_$desktop" "${was:--}" || true
            ! mine "$("get_$desktop")" || fail "the settings of $desktop did not take back what was chosen before. Nothing else was changed; run this again in the desktop itself."
        fi
    done
    if [ -n "$(said config)" ] && [ -f "$config" ] && ! grep -q '[^[:space:]]' "$config"; then rm "$config"; fi
    for theme in "$place"/impossible-*; do ! ours "$theme" || rm -rf "$theme"; done
    made=$(said made | sed 's/^/made /')
    rm -f "$before"
    tidy "$made"
    echo 'The sounds are gone, and what was chosen before is chosen again.'
}

[ $# = 1 ] || fail 'say which set: sh install.sh four-notes, or endless-rise, or silk. To take them out: sh install.sh --remove'
command -v sha256sum >/dev/null || fail 'sha256sum is needed (package coreutils).'
case $1 in --remove) remove ;; -* | */* | '') fail "$1 is no set" ;; *) install "$1" ;; esac
