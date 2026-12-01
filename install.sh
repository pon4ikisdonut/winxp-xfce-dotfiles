#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "==> Installing Windows XP Luna Blue XFCE dotfiles from $DIR"

# 1. Backup existing configs
TS="$(date +%Y%m%d_%H%M%S)"
[ -d "$HOME/.config/xfce4" ] && cp -r "$HOME/.config/xfce4" "$HOME/.config/xfce4.backup.$TS"
[ -f "$HOME/.config/gtk-3.0/gtk.css" ] && cp "$HOME/.config/gtk-3.0/gtk.css" "$HOME/.config/gtk-3.0/gtk.css.backup.$TS"

# 2. Fetch base Windows XP GTK theme & icon pack if not already installed
mkdir -p "$HOME/.themes" "$HOME/.icons" "$HOME/.local/share/fonts/winxp" "$HOME/Pictures/Wallpapers" "$HOME/.local/bin"

if [ ! -d "$HOME/.themes/Windows XP Luna" ]; then
    echo "==> Downloading Windows XP Luna GTK theme..."
    TMP_T="$(mktemp -d)"
    git clone --depth 1 https://github.com/B00merang-Project/Windows-XP.git "$TMP_T"
    cp -r "$TMP_T/Windows XP Luna" "$HOME/.themes/"
    rm -rf "$TMP_T"
fi

if [ ! -d "$HOME/.icons/Windows-XP" ]; then
    echo "==> Downloading Windows XP icon pack..."
    git clone --depth 1 https://github.com/B00merang-Artwork/Windows-XP.git "$HOME/.icons/Windows-XP"
    rm -rf "$HOME/.icons/Windows-XP/.git"
fi

# 3. Install custom WM theme, cursors, custom Start/Menu icons, fonts, wallpaper
cp -r "$DIR/themes/XP-Luna-WM" "$HOME/.themes/"
cp -r "$DIR/icons/Windows-XP-Cursors" "$HOME/.icons/"
cp -r "$DIR/icons/xp-custom/"* "$HOME/.icons/Windows-XP/"
cp -r "$DIR/fonts/winxp/"* "$HOME/.local/share/fonts/winxp/"
cp "$DIR/wallpapers/bliss_xp.jpg" "$HOME/Pictures/Wallpapers/"
fc-cache -f "$HOME/.local/share/fonts/winxp"

# 4. Scripts & autostart
cp "$DIR/bin/xp-start-menu.py" "$DIR/bin/xp-start-toggle" "$DIR/bin/xp-start-btn.sh" "$DIR/bin/xp-control-panel.py" "$HOME/.local/bin/"
chmod +x "$HOME/.local/bin/xp-start-menu.py" "$HOME/.local/bin/xp-start-toggle" "$HOME/.local/bin/xp-start-btn.sh" "$HOME/.local/bin/xp-control-panel.py"

mkdir -p "$HOME/.config/autostart"
cp "$DIR/config/autostart/xp-start-menu.desktop" "$HOME/.config/autostart/"

# 5. GTK, fontconfig, fastfetch, fish, terminal
mkdir -p "$HOME/.config/gtk-3.0" "$HOME/.config/fontconfig/conf.d" "$HOME/.config/fastfetch" "$HOME/.config/fish" "$HOME/.config/xfce4/terminal"
cp "$DIR/config/gtk-3.0/gtk.css" "$HOME/.config/gtk-3.0/"
cp "$DIR/config/fontconfig/conf.d/10-xp-tahoma.conf" "$HOME/.config/fontconfig/conf.d/"
cp "$DIR/config/fastfetch/"* "$HOME/.config/fastfetch/"
cp "$DIR/config/fish/config.fish" "$HOME/.config/fish/"
cp "$DIR/config/xfce4/terminal/terminalrc" "$HOME/.config/xfce4/terminal/"
fc-cache -f

# 6. XFCE settings via xfconf-query
xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s "Windows XP Luna"
xfconf-query -c xsettings -p /Net/IconThemeName -n -t string -s "Windows-XP"
xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s "Windows-XP-Cursors"
xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s 24
xfconf-query -c xsettings -p /Gtk/FontName -n -t string -s "Tahoma 9"
xfconf-query -c xsettings -p /Gtk/MonospaceFontName -n -t string -s "Courier New 10"

xfconf-query -c xfwm4 -p /general/theme -n -t string -s "XP-Luna-WM"
xfconf-query -c xfwm4 -p /general/title_font -n -t string -s "Tahoma Bold 10"
xfconf-query -c xfwm4 -p /general/button_layout -n -t string -s "O|HMC"
xfconf-query -c xfwm4 -p /general/full_width_title -n -t bool -s false
xfconf-query -c xfwm4 -p /general/raise_with_any_button -n -t bool -s false

BLISS="$HOME/Pictures/Wallpapers/bliss_xp.jpg"
for prop in $(xfconf-query -c xfce4-desktop -l | grep -E "(last-image|image-path)$" || true); do
    xfconf-query -c xfce4-desktop -p "$prop" -s "$BLISS"
done

xfconf-query -c xfce4-keyboard-shortcuts -p /commands/custom/Super_L -n -t string -s "$HOME/.local/bin/xp-start-toggle"

mkdir -p "$HOME/.config/xfce4/panel" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
cp -r "$DIR/config/xfce4/panel/"* "$HOME/.config/xfce4/panel/"
cp "$DIR/config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml" "$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/"

if [ -n "${DISPLAY:-}" ]; then
    PIDS=$(ps -eo pid,args | awk '/xp-start-menu\.py --daemon/ && !/awk/ {print $1}' || true)
    [ -n "$PIDS" ] && kill $PIDS 2>/dev/null || true
    setsid "$HOME/.local/bin/xp-start-menu.py" --daemon >/dev/null 2>&1 < /dev/null &
    killall -9 xfce4-panel 2>/dev/null || true
    sleep 0.5
    setsid xfce4-panel >/dev/null 2>&1 < /dev/null &
    xfdesktop --reload 2>/dev/null || true
fi

echo "==> Done! Enjoy Windows XP Luna Blue on XFCE."
