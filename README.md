# lavender-desktop

Lavender's copies of the KDE Plasma Desktop pieces that use the Rainbow libraries: the shell
package and the launcher, menu, task manager, window list and peek-at-desktop applets.

Why it exists (tracker #1013): KDE and Lavender share one install. Lavender's forked workspace
libraries now have their own names (`com.oniimediaworks.rainbow.*`, from lavender-workspace), so a
stock applet that imports `org.kde.taskmanager` or `org.kde.plasma.private.kicker` would get KDE's
module and not see Carabiner's windows or Lavender's lock action. These copies import the Rainbow
modules and carry Lavender ids, so neither desktop ever loads the other's copy.

Rule (Mech, 2026-12-21): "Our libraries need to namespace differently, even if they're the same code
with only a single line changed." Product changes live directly in their maintained source repositories; builds never apply a product patch set.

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

## Source and packaging

This repository is the maintained Lavender Plasma Desktop fork. The complete
upstream KDE Plasma Desktop history through version 6.8.4
(`01c1dbab35ac4c89d0235ef0420924f2c8b0f6ad`) is merged into the existing
Lavender packaging history. The previous OMW applet changes are now part
of the maintained source files. See [upstream documentation](README.upstream.md)
and [upstream licensing](LICENSES/).

- The applet and shell source in `applets/` and `desktoppackage/` carries
  the Lavender identifiers and Rainbow imports.
- `packaging/fedora45/lavender-desktop.spec` packages the exact Lavender
  source revision directly; no additional KDE checkout or build-time patch.
- `packaging/fedora45/build-lavender-desktop-rpms.sh` archives the selected
  immutable own-source commit and emits its provenance. It retains existing
  namespace, file overlap, Qt lockstep and coinstall checks against stock
  Plasma through Carabiner's packaging guard.

## Rules
Latest code is on `develop`; commit directly, no pull requests. Builds run in CI only. Release flow:
push to `develop` (test build), then `unstable`; carabiner pins the passing artifact and publishes it.
Translations: the applets keep KDE's translation domains for C++ strings; QML strings follow the
applet id, so they show in English until Lavender ships its own catalogs.
