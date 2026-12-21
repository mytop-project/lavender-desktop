# Lavender's copies of the plasma-desktop pieces that use the Rainbow libraries.
#
# The Rainbow libraries (lavender-workspace) have their own QML names, so a stock applet that imports
# org.kde.taskmanager or org.kde.plasma.private.kicker gets KDE's module, not Lavender's. These are
# KDE's applets and shell package with their imports pointed at the Rainbow modules and their own
# Lavender ids (tracker #1013). Nothing else changes.
#
#   com.oniimediaworks.lavender.desktop       shell package          desktoppackage/
#   com.oniimediaworks.lavender.kickoff       application launcher   applets/kickoff/
#   com.oniimediaworks.lavender.kicker        application menu       applets/kicker/
#   com.oniimediaworks.lavender.taskmanager   task manager           applets/taskmanager/
#   com.oniimediaworks.lavender.icontasks     icons-only variant     applets/icontasks/
#   com.oniimediaworks.lavender.windowlist    window list            applets/window-list/
#   com.oniimediaworks.lavender.showdesktop   peek at desktop        applets/showdesktop/
#   com.oniimediaworks.lavender.minimizeall   minimize all variant   applets/minimizeall/
#
# Everything is installed under %%{lavender_prefix}: KDE never lists these, and Lavender finds them
# through its own XDG_DATA_DIRS and plugin path. The build keeps CMAKE_INSTALL_PREFIX=/usr and then
# moves the files, like lavender-workspace.

%global lavender_prefix /usr/lib/lavender
%global debug_package %{nil}
%global _build_id_links none
%global __provides_exclude_from ^%{lavender_prefix}/.*$

Name:           lavender-desktop
Summary:        Lavender's applets and shell package, forked from KDE Plasma Desktop
Version:        6.8.4
Release:        1.lavender.%{?lavender_build}%{!?lavender_build:1}%{?dist}
License:        GPL-2.0-or-later AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND GPL-3.0-or-later
URL:            %{?lavender_desktop_url}%{!?lavender_desktop_url:https://example.invalid/lavender-desktop}

Source0:        plasma-desktop-%{version}.tar.gz
Patch1:         lavender-desktop-mytop.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  kf6-rpm-macros

# The Rainbow QML modules these import, and the stock Plasma they run on.
Requires:       lavender-libtaskmanager%{?_isa} >= %{version}
Requires:       lavender-libkworkspace%{?_isa} >= %{version}
Requires:       lavender-kicker-plugin%{?_isa} >= %{version}
Requires:       lavender-shell%{?_isa} >= %{version}
Requires:       plasma-desktop = %{version}
Requires:       plasma-workspace = %{version}

%description
KDE Plasma Desktop's application launcher, application menu, task manager, window list, peek at
desktop applets and desktop shell package, as Lavender's own copies: they import the Rainbow QML
modules from lavender-workspace and carry com.oniimediaworks.lavender ids. Installed under
%{lavender_prefix}, used only by Lavender's shell. KDE Plasma Desktop retains its upstream credits
and licensing.

%prep
%autosetup -p1 -n plasma-desktop-%{version}

%build
%cmake_kf6 -DBUILD_TESTING:BOOL=OFF
%cmake_build

%install
%cmake_install
stage=%{_builddir}/lavender-stage
rm -rf "$stage"
mv %{buildroot} "$stage"
mkdir -p %{buildroot}
lav=%{buildroot}%{lavender_prefix}
take() { # take SOURCE-RELATIVE-TO-/usr DEST-RELATIVE-TO-PREFIX
    test -e "$stage/usr/$1"
    install -d "$lav/$(dirname "$2")"
    cp -a "$stage/usr/$1" "$lav/$2"
}
for id in kickoff kicker taskmanager windowlist showdesktop; do
    take lib64/qt6/plugins/plasma/applets/com.oniimediaworks.lavender.$id.so \
         lib64/qt6/plugins/plasma/applets/com.oniimediaworks.lavender.$id.so
done
for id in icontasks minimizeall; do
    take share/plasma/plasmoids/com.oniimediaworks.lavender.$id share/plasma/plasmoids/com.oniimediaworks.lavender.$id
done
take share/plasma/shells/com.oniimediaworks.lavender.desktop share/plasma/shells/com.oniimediaworks.lavender.desktop

%check
for id in kickoff kicker taskmanager windowlist showdesktop; do
    test -s %{buildroot}%{lavender_prefix}/lib64/qt6/plugins/plasma/applets/com.oniimediaworks.lavender.$id.so
done
test -s %{buildroot}%{lavender_prefix}/share/plasma/shells/com.oniimediaworks.lavender.desktop/metadata.json
grep -q '"com.oniimediaworks.lavender.desktop"' %{buildroot}%{lavender_prefix}/share/plasma/shells/com.oniimediaworks.lavender.desktop/metadata.json
# No shipped file may import a KDE module that Rainbow replaces, or name a stock applet id.
if grep -rnE '^\s*import\s+(org\.kde\.taskmanager|org\.kde\.plasma\.private\.kicker|org\.kde\.plasma\.shell|org\.kde\.plasma\.private\.sessions)([[:space:];]|$)' \
        %{buildroot}%{lavender_prefix}; then
    echo 'a Lavender file still imports a KDE module that Rainbow replaces' >&2; exit 1
fi
for so in %{buildroot}%{lavender_prefix}/lib64/qt6/plugins/plasma/applets/*.so; do
    if strings "$so" | grep -E '^import (org\.kde\.taskmanager|org\.kde\.plasma\.private\.kicker|org\.kde\.plasma\.shell|org\.kde\.plasma\.private\.sessions)'; then
        echo "$so embeds QML that imports a KDE module that Rainbow replaces" >&2; exit 1
    fi
done
bad=$(find %{buildroot} ! -type d | grep -v '^%{buildroot}%{lavender_prefix}/' || :)
test -z "$bad" || { printf 'Outside the Lavender prefix:\n%s\n' "$bad" >&2; exit 1; }

%files
%license LICENSES
%dir %{lavender_prefix}
%dir %{lavender_prefix}/lib64
%dir %{lavender_prefix}/lib64/qt6
%dir %{lavender_prefix}/lib64/qt6/plugins
%dir %{lavender_prefix}/lib64/qt6/plugins/plasma
%dir %{lavender_prefix}/lib64/qt6/plugins/plasma/applets
%{lavender_prefix}/lib64/qt6/plugins/plasma/applets/com.oniimediaworks.lavender.*.so
%dir %{lavender_prefix}/share
%dir %{lavender_prefix}/share/plasma
%dir %{lavender_prefix}/share/plasma/plasmoids
%{lavender_prefix}/share/plasma/plasmoids/com.oniimediaworks.lavender.icontasks
%{lavender_prefix}/share/plasma/plasmoids/com.oniimediaworks.lavender.minimizeall
%dir %{lavender_prefix}/share/plasma/shells
%{lavender_prefix}/share/plasma/shells/com.oniimediaworks.lavender.desktop

%changelog
* Mon Dec 21 2026 Droidtop development <droidtop-development@users.noreply.github.com> - 6.8.4-1.lavender.1
- First build: Lavender's copies of the launcher, menu, task manager, window list and peek applets
  and the desktop shell package, importing the Rainbow modules (tracker #1013).
