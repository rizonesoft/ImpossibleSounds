#!/bin/sh
# Impossible Sounds for GNOME and KDE, for one person and without root.
#
#   sh install.sh four-notes      puts the three sets in and chooses this one (or endless-rise, or silk)
#   sh install.sh --remove        takes them out and gives back what was chosen before
#
# Everything is checked and copied first; what was there before is changed at the very end, and comes back when that fails.
# A file is ours only when it is one of those that a theme lists with its checksum. Every other file stays where it is.
set -eu
umask 022

here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
case ${XDG_DATA_HOME:-} in /*) data=$XDG_DATA_HOME ;; *) data=$HOME/.local/share ;; esac     # a path that is not absolute does not count
case ${XDG_CONFIG_HOME:-} in /*) config=$XDG_CONFIG_HOME/kdeglobals ;; *) config=$HOME/.config/kdeglobals ;; esac
place=$data/sounds
before=$place/.impossible-before     # the names of our themes, what was chosen before, and the folders that were made for this
work=$place/.impossible-work         # where a change is made ready; it has a file "impossible-sounds", or it is not ours
gnome=org.gnome.desktop.sound
put='' first='' made=''              # what undo has to put right

fail() { echo "install.sh: $*" >&2; exit 1; }
there() { [ -e "$1" ] || [ -L "$1" ]; }
said() { [ ! -f "$before" ] || sed -n "s/^$1 //p" "$before"; }     # one kind of line of that file
themes() { { said theme; sed -n 's|^[0-9a-f]*  sounds/\([^/]*\)/index\.theme$|\1|p' "$here/SHA256SUMS" 2>/dev/null; } | sort -u; }
ours() { [ -d "$1" ] && [ ! -L "$1" ] && [ -f "$1/SHA256SUMS" ] && grep -q '^X-Impossible-Sounds=' "$1/index.theme" 2>/dev/null; }
as_given() { (cd "$1" && LC_ALL=C sha256sum --check SHA256SUMS 2>/dev/null | sed -n 's/: OK$//p'); }     # the files that are as we gave them
theirs() { (cd "$1" && find . ! -type d | sed 's|^\./||' | grep -vxF -e SHA256SUMS -e "$(as_given .)") || true; }     # every other file
whole() { (cd "$1" && sha256sum --check --strict --quiet SHA256SUMS >/dev/null 2>&1) && ! theirs "$1" | grep -q '^sounds/'; }

# ---- the settings: "set <value>", or "default" where it is known that nobody chose anything. No program that they start may hold the lock (9).
gs() { gsettings "$@" 9<&-; }
has_gnome() { command -v gsettings >/dev/null && gs get $gnome theme-name >/dev/null 2>&1; }
kde() { command -v "k${1}config6" || command -v "k${1}config5"; }
has_kde() { kde write >/dev/null; }
nobody_chose() {     # has the store of GNOME no theme of this person? The value does not say it: the default can also be chosen
    # So gsettings looks at the same place through a list of settings of our own, in which the default is "nobody chose". When that comes back, nothing is there. install/asked.gschema.xml is the list, made by glib-compile-schemas.
    mkdir -p "$work/new/asked" && echo R1ZhcmlhbnQAAAAAAAAAABgAAABYAAAAAAAAKAIAAAAAAAAAAQAAAJ7gGioBAAAAWAAAABwASAB0AAAA0AAAAAUVAAD/////GQEAAAAATAAcAQAAIAEAAGNvLmltcG9zc2libGVvcy5zb3VuZHMuYXNrZWQAAAAoAwAAAAAAAAAAAAAAAQAAAMB9fgv/////0AAAAAUAdgDYAAAA9AAAAAUVAAD/////9AAAAAAATAD0AAAA+AAAAIa4j0gBAAAA+AAAAAoAdgAIAQAAGQEAAC5wYXRoAAAAL29yZy9nbm9tZS9kZXNrdG9wL3NvdW5kLwAAcwIAAAB0aGVtZS1uYW1lAAAAAAAAbm9ib2R5IGNob3NlAAAocykAAAAAAAAA | base64 -d >"$work/new/asked/gschemas.compiled"
    [ "$(GSETTINGS_SCHEMA_DIR=$work/new/asked gs get co.impossibleos.sounds.asked theme-name 2>/dev/null)" != "'nobody chose'" ] || return 0
    # a theme is there, and only the library of GNOME can say that it is the administrator's and not the person's
    [ "$(python3 -c 'from gi.repository import Gio
if "Memory" not in type(Gio.SettingsBackend.get_default()).__name__: print(Gio.Settings.new("org.gnome.desktop.sound").get_user_value("theme-name"))' 2>/dev/null 9<&-)" = None ]
}
# get_: the theme that is set now, which says whether it is ours. was_: what has to come back one day.
get_gnome() { echo "set $(gs get $gnome theme-name)"; }
was_gnome() { if nobody_chose; then echo default; else get_gnome; fi; }
was_kde() { get_kde; }
get_kde() {
    now=$([ ! -f "$config" ] || awk '/^\[/ { on = ($0 == "[Sounds]") } on && sub(/^Theme=/, "set ") { print; exit }' "$config")
    echo "${now:-default}"
}
set_gnome() { if [ "$1" = default ]; then gs reset $gnome theme-name; else gs set $gnome theme-name "${1#set }"; fi; }
set_kde() {
    if [ "$1" = default ]; then set -- --delete ''; else set -- "${1#set }"; fi
    "$(kde write)" --file kdeglobals --group Sounds --key Theme "$@" 9<&-
}
mine() {
    case $1 in 'set '*) name=${1#set } ;; *) return 1 ;; esac
    name=${name#\'}
    themes | grep -qxF -e "${name%\'}"
}

lock() {     # one run at a time; the lock goes with the run, however it ends
    exec 9<"$place"
    flock -n 9 || { tidy "$made"; fail 'another run of this script is still going. Nothing was changed.'; }
}

begin() { mkdir "$work" && : >"$work/impossible-sounds" && mkdir "$work/new" "$work/old" "$work/gone"; }
clean() { rm -rf "$work/new" "$work/old" "$work/gone" && rm -f "$work/impossible-sounds" && rmdir "$work"; }

heal() {     # a run that was ended in the middle of the change left the old themes aside
    there "$work" || return 0
    if [ ! -f "$work/impossible-sounds" ]; then rmdir "$work" 2>/dev/null || fail "$work is not from here. Move it somewhere else first. Nothing was changed."; return 0; fi
    for theme in "$work"/old/*; do ! ours "$theme" || there "$place/${theme##*/}" || mv "$theme" "$place/"; done
    clean
}

undo() {
    for theme in $put; do rm -rf "${place:?}/$theme"; done
    if [ -f "$work/impossible-sounds" ]; then heal; else rmdir "$work" 2>/dev/null || true; fi
    if [ -n "$first" ]; then rm -f "$before"; fi
    tidy "$made"
    put='' first='' made=''
}

tidy() { printf '%s\n' "$1" | sed -n 's/^made //p' | while IFS= read -r folder; do rmdir -- "$folder" 2>/dev/null || true; done; }

absent() {     # says which folders of this path are not there, the innermost first
    at=$1
    while [ ! -d "$at" ]; do
        echo "made $at"
        at=$(dirname -- "$at")
    done
}

install() {
    themes | grep -qxF -e "impossible-$1" && [ -d "$here/sounds/impossible-$1" ] || fail "there is no set $1. Choose one: $(themes | sed 's/^impossible-//' | tr '\n' ' ')"
    whole "$here" || fail 'a file of the download is missing or damaged, or one is there that does not belong to it. Unpack the archive again, into a new folder. Nothing was changed.'
    made=$(absent "$place")
    mkdir -p -- "$place" || { tidy "$made"; fail "$place cannot be made. Nothing was changed."; }
    lock
    trap undo EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM
    heal
    for theme in $(themes); do
        theme=$place/$theme
        there "$theme" || continue
        ours "$theme" || fail "$theme is there already and is not from here. Nothing was changed."
        own=$(theirs "$theme")
        [ -z "$own" ] || fail "$theme has files of your own. Move them somewhere else first. Nothing was changed. They are: $own"
    done

    [ -f "$before" ] || first=yes
    begin || fail "$place cannot be written. Nothing was changed."
    new=$work/new
    { cp -RP "$here/sounds" "$here/SHA256SUMS" "$new/" && cp "$here/install.sh" "$here/LICENSE.txt" "$new/" && whole "$new"; } 2>/dev/null ||
        fail "the sounds could not be copied to $place. Is the disk full? What was there before is as it was."

    # what was chosen before, unless that was one of these already or the desktop does not answer now
    {
        themes | sed 's/^/theme /'
        for desktop in gnome kde; do
            if "has_$desktop" && ! mine "$("get_$desktop")"; then now=$("was_$desktop"); else now=$(said $desktop); fi
            [ -z "$now" ] || echo "$desktop $now"
        done
        said made | sed 's/^/made /'
        [ -z "$made" ] || printf '%s\n' "$made"
        if has_kde; then absent "$(dirname -- "$config")"; fi
        if has_kde && [ ! -e "$config" ] || [ -n "$(said config)" ]; then echo "config none"; fi
    } >"$work/new/before"
    mv "$new/before" "$before"

    for theme in "$new"/sounds/*; do
        theme=${theme##*/}
        ! there "$place/$theme" || mv "$place/$theme" "$work/old/"
        put="$put $theme"
        mv "$new/sounds/$theme" "$place/"
    done
    trap '' HUP INT TERM     # from here on it is a moment, and it is finished
    trap - EXIT
    clean

    chosen=''
    for desktop in gnome kde; do
        "has_$desktop" || continue
        "set_$desktop" "set impossible-$1" || true
        case $("get_$desktop") in "set impossible-$1" | "set 'impossible-$1'") chosen="$chosen $desktop" ;; *) echo "The settings of $desktop did not take it: choose it there by its name." >&2 ;; esac
    done
    echo "The sounds are in $place."
    if [ -n "$chosen" ]; then echo "Chosen: $1. Sign out and in again, so that every program plays it."; else echo 'Choose a set in the sound settings of your desktop.'; fi
    if has_gnome && [ "$(gs get $gnome event-sounds)" = false ]; then echo "GNOME has its event sounds switched off. This switches them on: gsettings set $gnome event-sounds true"; fi
    if has_kde && [ "$("$(kde read)" --file kdeglobals --group Sounds --key Enable --default true 9<&-)" = false ]; then echo 'KDE has its notification sounds switched off: System Settings, Sounds.'; fi
}

take_out() {     # a theme as we gave it goes at once; from one with files of the person only ours go
    if [ -z "$(theirs "$1")" ]; then mv "$1" "$work/gone/"; return; fi
    as_given "$1" | grep -vx index.theme | while IFS= read -r file; do rm -f -- "$1/$file"; done
    if as_given "$1" | grep -qx index.theme; then rm -f "$1/index.theme"; fi
    rm -f "$1/SHA256SUMS"
    rmdir "$1/stereo" 2>/dev/null || true
    echo "Files of your own stay in $1."
}

remove() {
    some=''
    for theme in $(themes); do ! ours "$place/$theme" || some=yes; done
    if [ -z "$some" ] && ! there "$before" && ! there "$work"; then echo 'There is nothing to take out.'; return; fi
    lock
    heal
    later=''
    for desktop in gnome kde; do
        if ! "has_$desktop"; then
            [ -z "$(said $desktop)" ] || later="$later $desktop"
        elif mine "$("get_$desktop")"; then
            was=$(said $desktop)
            "set_$desktop" "${was:-default}" || true
            ! mine "$("get_$desktop")" || fail "the settings of $desktop did not take back what was chosen before. The sounds are still there; run this again in the desktop itself."
        fi
    done
    if [ -n "$(said config)" ] && [ -f "$config" ] && ! grep -q '[^[:space:]]' "$config"; then rm "$config"; fi
    begin
    for theme in $(themes); do ! ours "$place/$theme" || take_out "$place/$theme"; done
    if [ -n "$later" ]; then
        for desktop in gnome kde; do case $later in *$desktop*) ;; *) sed "/^$desktop /d" "$before" >"$work/new/before" && mv "$work/new/before" "$before" ;; esac; done
        clean
        echo "The sounds are gone. The settings of$later do not answer here: run this once more in that desktop, and it chooses again what was chosen before. Until then $before remembers it."
        return
    fi
    clean
    made=$(sed -n '/^made /p' "$before" 2>/dev/null || true)
    rm -f "$before"
    tidy "$made"
    echo 'The sounds are gone, and what was chosen before is chosen again.'
}

[ $# = 1 ] || fail 'say which set: sh install.sh four-notes, or endless-rise, or silk. To take them out: sh install.sh --remove'
for needed in sha256sum:coreutils flock:util-linux find:findutils awk:gawk; do command -v "${needed%:*}" >/dev/null || fail "${needed%:*} is needed (package ${needed#*:})."; done
case $1 in --remove) remove ;; -* | */* | '') fail "$1 is no set" ;; *) install "$1" ;; esac
