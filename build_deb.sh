#!/usr/bin/env bash
# Build a Debian/Ubuntu package:   bash build_deb.sh [version]
# Result: dist/study-tracker_<version>_all.deb
set -euo pipefail

VERSION="${1:-1.0.0}"
PKG="study-tracker"
MAINTAINER="${MAINTAINER:-Kurd Linux <info@linux.krd>}"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/dist"
ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
chmod 755 "$ROOT"

command -v dpkg-deb >/dev/null || { echo "dpkg-deb not found (sudo apt install dpkg-dev)"; exit 1; }

install -d "$ROOT/DEBIAN" "$ROOT/usr/bin" \
  "$ROOT/usr/share/$PKG/icons" \
  "$ROOT/usr/share/applications" \
  "$ROOT/usr/share/icons/hicolor/256x256/apps" \
  "$ROOT/usr/share/doc/$PKG"

# --- program, icons, launcher
install -m 644 "$HERE/study_tracker.py" "$ROOT/usr/share/$PKG/study_tracker.py"
install -m 644 "$HERE"/icons/*.png "$ROOT/usr/share/$PKG/icons/"
install -m 644 "$HERE/icons/stopwatch.png" "$ROOT/usr/share/icons/hicolor/256x256/apps/$PKG.png"
cat > "$ROOT/usr/bin/$PKG" <<'LAUNCH'
#!/bin/sh
exec python3 /usr/share/study-tracker/study_tracker.py "$@"
LAUNCH
chmod 755 "$ROOT/usr/bin/$PKG"

cat > "$ROOT/usr/share/applications/$PKG.desktop" <<'DESK'
[Desktop Entry]
Type=Application
Name=کات
Name[fa]=زمان
Name[ckb]=کات
Name[ku]=کات
Name[en]=Time
Comment=Study time tracker
Comment[fa]=ثبت و مدیریت زمان مطالعه
Comment[ckb]=تۆمارکردن و بەڕێوەبردنی کاتی خوێندن
Exec=study-tracker
Icon=study-tracker
Terminal=false
Categories=Education;Utility;
StartupWMClass=study-tracker
DESK
chmod 644 "$ROOT/usr/share/applications/$PKG.desktop"

# --- documentation
cat > "$ROOT/usr/share/doc/$PKG/copyright" <<'COPY'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: study-tracker
Source: https://www.linux.krd

Files: *
Copyright: 2026 Kurd Linux
License: GPL-3+

License: GPL-3+
 This program is free software: you can redistribute it and/or modify
 it under the terms of the GNU General Public License as published by
 the Free Software Foundation, either version 3 of the License, or
 (at your option) any later version.
 .
 This program is distributed in the hope that it will be useful,
 but WITHOUT ANY WARRANTY; without even the implied warranty of
 MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 GNU General Public License for more details.
 .
 On Debian systems, the complete text of the GNU General Public
 License version 3 can be found in "/usr/share/common-licenses/GPL-3".
COPY
chmod 644 "$ROOT/usr/share/doc/$PKG/copyright"
install -m 644 "$HERE/README.md" "$ROOT/usr/share/doc/$PKG/README.md"
{
  echo "$PKG ($VERSION) unstable; urgency=low"
  echo
  echo "  * Release $VERSION."
  echo
  echo " -- $MAINTAINER  $(LC_ALL=C date -R)"
} | gzip -9n > "$ROOT/usr/share/doc/$PKG/changelog.gz"
chmod 644 "$ROOT/usr/share/doc/$PKG/changelog.gz"

# --- checksums
(cd "$ROOT" && find usr -type f -print0 | sort -z | xargs -0 md5sum) > "$ROOT/DEBIAN/md5sums"
chmod 644 "$ROOT/DEBIAN/md5sums"

# --- control file
SIZE="$(du -sk "$ROOT" | cut -f1)"
cat > "$ROOT/DEBIAN/control" <<CTRL
Package: $PKG
Version: $VERSION
Section: education
Priority: optional
Architecture: all
Installed-Size: $SIZE
Depends: python3 (>= 3.8), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-gdkpixbuf-2.0
Recommends: gir1.2-ayatanaappindicator3-0.1 | gir1.2-appindicator3-0.1, libnotify-bin, fonts-vazirmatn | fonts-noto-core
Suggests: gnome-shell-extension-appindicator
Maintainer: $MAINTAINER
Homepage: https://www.linux.krd
Description: Study time tracker (Kurdish, Persian, English)
 Time (کات / زمان) logs your daily study time, lets you set a daily goal
 and shows day, week, month and year reports. It supports the Gregorian,
 Hatawi and Jalali calendars, light and dark modes, several colour themes
 and a quick panel in the Ubuntu top bar. All data stays on your computer.
CTRL

mkdir -p "$OUT"
dpkg-deb --root-owner-group -Zxz --build "$ROOT" "$OUT/${PKG}_${VERSION}_all.deb"
echo "Built: $OUT/${PKG}_${VERSION}_all.deb"
