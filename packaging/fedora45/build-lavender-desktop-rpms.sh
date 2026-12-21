#!/usr/bin/env bash
# Build Lavender's plasma-desktop pieces on GitHub Actions only (no local builds), then prove
# they share no file, capability or name with stock Plasma (tracker #1013).
# Usage: build-lavender-desktop-rpms.sh PACKAGING_CHECKOUT UPSTREAM_CHECKOUT REPOSITORY_OUT
# Env:   UPSTREAM_VERSION (Plasma release), UPSTREAM_REV (KDE/plasma-desktop commit of that release),
#        PACKAGING_REV, KDE_NAME_GUARD (carabiner packaging/check-kde-name-overlap.sh).
set -euo pipefail

if [[ ${GITHUB_ACTIONS:-} != true ]] ||
    [[ ${GITHUB_REF:-} != refs/heads/unstable && ${GITHUB_REF:-} != refs/heads/develop && ${GITHUB_REF:-} != refs/heads/review/* ]] ||
    [[ $(rpm -E '%fedora') != 45 || $(uname -m) != x86_64 ]]; then
    echo 'Lavender desktop builds run only on unstable, develop or a review branch in the Fedora 45 x86_64 workflow.' >&2
    exit 1
fi

version=${UPSTREAM_VERSION:?}
# The KDE/plasma-desktop commit tagged v$version, so the source cannot move under a tag.
case $version in
    6.8.4) expected_rev=01c1dbab35ac4c89d0235ef0420924f2c8b0f6ad ;;
    *) echo "Unsupported Plasma release $version" >&2; exit 1 ;;
esac
packaging_checkout=${1:?}
upstream=${2:?}
repository=${3:?}
test "$(git -C "$packaging_checkout" rev-parse HEAD)" = "${PACKAGING_REV:?}"
test "$(git -C "$upstream" rev-parse HEAD)" = "$expected_rev"
packaging=$packaging_checkout/packaging/fedora45

work=$(mktemp -d "${RUNNER_TEMP:?}/lavender-desktop.XXXXXX")
trap 'rm -rf "$work"' EXIT
top=$work/top
mkdir -p "$top/SPECS" "$top/SOURCES" "$repository"
git -C "$upstream" archive --prefix="plasma-desktop-$version/" -o "$top/SOURCES/plasma-desktop-$version.tar.gz" HEAD
cp "$packaging/lavender-desktop-mytop.patch" "$top/SOURCES/"
sed "s/^Version:        .*/Version:        $version/" "$packaging/lavender-desktop.spec" > "$top/SPECS/lavender-desktop.spec"

dnf5 -y install kf6-rpm-macros cmake gcc-c++ ninja-build binutils
# Fedora's own plasma-desktop build dependencies (from its source package), then the spec's.
dnf5 -y builddep plasma-desktop
dnf5 -y builddep --spec "$top/SPECS/lavender-desktop.spec"
rpmbuild -bb --define "_topdir $top" \
    --define "lavender_desktop_url https://github.com/${GITHUB_REPOSITORY:?}" \
    --define "lavender_build ${GITHUB_RUN_NUMBER:-1}.${GITHUB_RUN_ATTEMPT:-1}" \
    "$top/SPECS/lavender-desktop.spec"
cp "$top"/RPMS/*/lavender-desktop-*.rpm "$repository/"
createrepo_c "$repository"
ls -l "$repository"

# --- Nothing shared with stock Plasma ---
stock=$work/stock
mkdir "$stock"
dnf5 -y --enablerepo=updates download --destdir "$stock" --arch x86_64 --arch noarch \
    plasma-desktop plasma-workspace plasma-workspace-libs libkworkspace6 >/dev/null
fail=0
{ for r in "$stock"/*.rpm; do rpm -qpl "$r"; done; } | sort -u > "$work/stock-files"
{ for r in "$repository"/*.rpm; do rpm -qpl "$r"; done; } | sort -u > "$work/lavender-files"
if comm -12 "$work/stock-files" "$work/lavender-files" | grep -v '^/usr/lib/lavender$' | grep .; then
    echo 'FAIL: Lavender desktop RPMs share paths with stock Plasma.' >&2; fail=1
fi
for r in "$repository"/*.rpm; do
    for tag in conflicts obsoletes; do
        out=$(rpm -qp --$tag "$r" | grep -v '^$' || :)
        if [[ -n $out ]]; then printf 'FAIL: %s declares %s: %s\n' "${r##*/}" "$tag" "$out" >&2; fail=1; fi
    done
    if rpm -qp --provides "$r" | sed 's/ .*//' | grep -vxE 'lavender-desktop(\(x86-64\))?' | grep .; then
        echo "FAIL: ${r##*/} provides a capability other than its own name" >&2; fail=1
    fi
done
if rpm -qpl "$repository"/*.rpm | grep -v '^/usr/lib/lavender' | grep -v '^/usr/share/licenses/lavender-' | grep .; then
    echo 'FAIL: files outside /usr/lib/lavender.' >&2; fail=1
fi
test $fail = 0
bash "${KDE_NAME_GUARD:?}" "$repository" "$stock"

printf 'upstream %s %s\nlavender-desktop-packaging %s\n' "$version" "$expected_rev" "$PACKAGING_REV" > "$repository/source-revisions.txt"
