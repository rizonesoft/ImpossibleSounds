FROM ubuntu:26.04
RUN apt-get update -q && DEBIAN_FRONTEND=noninteractive apt-get install -yq --no-install-recommends gnome-session-canberra libcanberra-gtk3-module sound-theme-freedesktop libasound2-plugins xvfb xdotool \
    python3-gi gir1.2-gtk-3.0 gnome-settings-daemon gsettings-desktop-schemas libglib2.0-bin dconf-gsettings-backend dconf-cli dbus-daemon \
    libkf6config-bin libkf6notifications6 frameworkintegration6 plasma-workspace-data kdialog && apt-get clean
RUN useradd -m person
USER person
WORKDIR /home/person
