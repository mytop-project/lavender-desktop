# lavender-desktop

Lavender's copies of the KDE Plasma Desktop pieces that use the Rainbow libraries: the shell
package and the launcher, menu, task manager, window list and peek-at-desktop applets.

Why it exists (tracker #1013): KDE and Lavender share one install. Lavender's forked workspace
libraries now have their own names (`com.oniimediaworks.rainbow.*`, from lavender-workspace), so a
stock applet that imports `org.kde.taskmanager` or `org.kde.plasma.private.kicker` would get KDE's
module and not see Carabiner's windows or Lavender's lock action. These copies import the Rainbow
modules and carry Lavender ids, so neither desktop ever loads the other's copy.

Rule (Mech, 2026-12-21): "Our libraries need to namespace differently, even if they're the same code
with only a single line changed." Forks with any patch get their own repository.

| Lavender id | KDE original |
|---|---|
| `com.oniimediaworks.lavender.desktop` (shell package) | `org.kde.plasma.desktop` |
| `com.oniimediaworks.lavender.kickoff` | `org.kde.plasma.kickoff` |
| `com.oniimediaworks.lavender.kicker` | `org.kde.plasma.kicker` |
| `com.oniimediaworks.lavender.taskmanager` | `org.kde.plasma.taskmanager` |
| `com.oniimediaworks.lavender.icontasks` | `org.kde.plasma.icontasks` |
| `com.oniimediaworks.lavender.windowlist` | `org.kde.plasma.windowlist` |
| `com.oniimediaworks.lavender.showdesktop` | `org.kde.plasma.showdesktop` |
| `com.oniimediaworks.lavender.minimizeall` | `org.kde.plasma.minimizeall` |

## Layout
- `packaging/fedora45/lavender-desktop-mytop.patch`: the only change to KDE's sources (ids and imports).
  Made against `KDE/plasma-desktop` `v6.8.4` (`01c1dbab35ac`).
- `packaging/fedora45/lavender-desktop.spec`: builds KDE's sources with the patch and ships only the
  pieces above, under `/usr/lib/lavender`. Lavender's session finds them through its own
  `XDG_DATA_DIRS` and plugin path; KDE never lists them.
- `packaging/fedora45/build-lavender-desktop-rpms.sh`: the CI build. Fails on any shared file,
  `Provides`, `Conflicts`/`Obsoletes`, a file outside the prefix, or a library, QML, CMake, Plasma or
  symbol name shared with Fedora's Plasma packages (carabiner `packaging/check-kde-name-overlap.sh`).

## Rules
Latest code is on `develop`; commit directly, no pull requests. Builds run in CI only. Release flow:
push to `develop` (test build), then `unstable`; carabiner pins the passing artifact and publishes it.
Translations: the applets keep KDE's translation domains for C++ strings; QML strings follow the
applet id, so they show in English until Lavender ships its own catalogs.
