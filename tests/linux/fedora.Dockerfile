FROM fedora:43
RUN dnf -qy install --setopt=install_weak_deps=False libcanberra-gtk3 sound-theme-freedesktop alsa-plugins-pulseaudio alsa-lib xorg-x11-server-Xvfb xdotool diffutils \
    python3-gobject gtk3 gnome-settings-daemon gsettings-desktop-schemas dconf dbus-daemon \
    kf6-kconfig kf6-knotifications kf6-frameworkintegration plasma-workspace kdialog && dnf clean all
RUN useradd -m person
USER person
WORKDIR /home/person
