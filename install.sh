#!/usr/bin/env bash
# Installer for Debian / Ubuntu — run with:  bash install.sh   (no sudo in front)
set -e
sudo apt update
sudo apt install -y python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-gdkpixbuf-2.0 libnotify-bin
sudo apt install -y gir1.2-ayatanaappindicator3-0.1 || sudo apt install -y gir1.2-appindicator3-0.1 || true
sudo apt install -y gnome-shell-extension-appindicator || true
sudo apt install -y fonts-vazirmatn || sudo apt install -y fonts-noto-core || true

DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.local/bin ~/.local/share/applications \
         ~/.local/share/study-tracker/icons \
         ~/.local/share/icons/hicolor/256x256/apps
install -m 755 "$DIR/study_tracker.py" ~/.local/bin/study-tracker
cp "$DIR"/icons/*.png ~/.local/share/study-tracker/icons/
cp "$DIR/icons/stopwatch.png" ~/.local/share/icons/hicolor/256x256/apps/study-tracker.png
cat > ~/.local/share/applications/study-tracker.desktop <<DESK
[Desktop Entry]
Type=Application
Name=کات
Name[fa]=زمان
Name[en]=Time
Comment=Study time tracker
Exec=$HOME/.local/bin/study-tracker
Icon=study-tracker
Categories=Education;Utility;
Terminal=false
DESK
gtk-update-icon-cache -f ~/.local/share/icons/hicolor 2>/dev/null || true
echo "Done. Launch from the app menu or run: study-tracker"
