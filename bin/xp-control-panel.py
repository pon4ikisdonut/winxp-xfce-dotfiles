#!/usr/bin/env python3
import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf

CSS = b"""
#xp-cp-win {
    background-color: #6375D6;
    font-family: "Tahoma", sans-serif;
    font-size: 8.5pt;
}
#xp-cp-sidebar {
    background-image: linear-gradient(to bottom, #7AA1E6 0%, #6375D6 100%);
    padding: 12px 10px;
}
.xp-cp-box {
    background-color: #D6DFF7;
    border: 1px solid #FFFFFF;
    border-radius: 4px;
    margin-bottom: 12px;
}
.xp-cp-box-hdr {
    background-image: linear-gradient(to right, #FFFFFF 0%, #C6D3F7 100%);
    padding: 5px 10px;
    border-radius: 3px 3px 0 0;
    color: #215DC6;
    font-weight: bold;
    font-size: 8.5pt;
}
.xp-cp-box-hdr-dark {
    background-image: linear-gradient(to right, #0A379B 0%, #2659C8 100%);
    padding: 5px 10px;
    border-radius: 3px 3px 0 0;
    color: #FFFFFF;
    font-weight: bold;
    font-size: 8.5pt;
}
.xp-cp-link {
    background: transparent;
    border: none;
    padding: 3px 8px;
    color: #215DC6;
    font-size: 8.5pt;
}
.xp-cp-link:hover {
    color: #428EFF;
}
#xp-cp-main {
    background-image: linear-gradient(to bottom right, #6E82DF 0%, #5B6FD0 55%, #4A5EC2 100%);
    padding: 20px 26px;
}
#xp-cp-title {
    color: #FFFFFF;
    font-family: "Tahoma", sans-serif;
    font-size: 16pt;
    font-weight: bold;
    margin-bottom: 16px;
}
.xp-cp-cat {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 8px 10px;
    color: #FFFFFF;
}
.xp-cp-cat:hover {
    background-color: rgba(255, 255, 255, 0.14);
    border-color: rgba(255, 255, 255, 0.35);
}
.xp-cp-cat-lbl {
    color: #FFFFFF;
    font-weight: bold;
    font-size: 9.5pt;
}
"""


def load_icon(name, size=48):
    theme = Gtk.IconTheme.get_default()
    for n in (name, "preferences-system"):
        try:
            if theme.has_icon(n):
                pb = theme.load_icon(n, size, Gtk.IconLookupFlags.FORCE_SIZE)
                return Gtk.Image.new_from_pixbuf(pb)
        except Exception:
            pass
    return Gtk.Image.new_from_icon_name("preferences-system", Gtk.IconSize.DIALOG)


def run_cmd(cmd):
    subprocess.Popen(cmd, shell=True, start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def make_sidebar_box(title, items, dark=False):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    box.get_style_context().add_class("xp-cp-box")
    hdr = Gtk.Box()
    hdr.get_style_context().add_class("xp-cp-box-hdr-dark" if dark else "xp-cp-box-hdr")
    hdr.pack_start(Gtk.Label(label=title, xalign=0), True, True, 0)
    box.pack_start(hdr, False, False, 0)

    body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    body.set_margin_top(6)
    body.set_margin_bottom(6)
    for label, icon, cmd in items:
        btn = Gtk.Button()
        btn.get_style_context().add_class("xp-cp-link")
        btn.set_relief(Gtk.ReliefStyle.NONE)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        row.pack_start(load_icon(icon, 16), False, False, 0)
        row.pack_start(Gtk.Label(label=label, xalign=0), True, True, 0)
        btn.add(row)
        btn.connect("clicked", lambda *_, c=cmd: run_cmd(c))
        body.pack_start(btn, False, False, 0)
    box.pack_start(body, False, False, 0)
    return box


class XPControlPanel(Gtk.Window):
    def __init__(self):
        super().__init__(title="Control Panel")
        self.set_name("xp-cp-win")
        self.set_default_size(760, 520)
        self.set_icon_name("preferences-system")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)

        # Left sidebar
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        sidebar.set_name("xp-cp-sidebar")
        sidebar.set_size_request(210, -1)

        sidebar.pack_start(make_sidebar_box(
            "Control Panel",
            [("Switch to Classic View", "preferences-system", "xfce4-settings-manager")],
            dark=True,
        ), False, False, 0)

        sidebar.pack_start(make_sidebar_box(
            "See Also",
            [
                ("All Settings", "preferences-desktop", "xfce4-settings-manager"),
                ("Display Settings", "preferences-desktop-display", "xfce4-display-settings"),
                ("About System", "help-about", "xfce4-about"),
            ],
            dark=False,
        ), False, False, 0)

        root.pack_start(sidebar, False, False, 0)

        # Right main category area
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        main.set_name("xp-cp-main")

        title = Gtk.Label(label="Pick a category", xalign=0)
        title.set_name("xp-cp-title")
        main.pack_start(title, False, False, 0)

        grid = Gtk.Grid()
        grid.set_row_spacing(18)
        grid.set_column_spacing(24)

        categories = [
            ("Appearance and Themes", "preferences-desktop-theme", "xfce4-appearance-settings"),
            ("Printers and Other Hardware", "input-mouse", "xfce4-mouse-settings"),
            ("Network and Internet\nConnections", "preferences-system-network", "connman-gtk || xfce4-settings-manager"),
            ("User Accounts", "system-users", "xfce4-settings-manager"),
            ("Add or Remove Programs", "system-software-install", "pamac-manager || xfce4-terminal -e 'pacman -Qq | less'"),
            ("Date, Time, Language, and\nRegional Options", "preferences-desktop-keyboard", "xfce4-keyboard-settings"),
            ("Sounds, Speech, and Audio\nDevices", "audio-volume-high", "pavucontrol || xfce4-settings-manager"),
            ("Accessibility Options", "preferences-desktop-accessibility", "xfce4-accessibility-settings"),
            ("Performance and Maintenance", "preferences-system-power", "xfce4-power-manager-settings"),
            ("Window Manager", "preferences-system-windows", "xfwm4-settings"),
        ]

        for idx, (label, icon, cmd) in enumerate(categories):
            btn = Gtk.Button()
            btn.get_style_context().add_class("xp-cp-cat")
            btn.set_relief(Gtk.ReliefStyle.NONE)
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            box.pack_start(load_icon(icon, 48), False, False, 0)
            lbl = Gtk.Label(label=label, xalign=0)
            lbl.get_style_context().add_class("xp-cp-cat-lbl")
            box.pack_start(lbl, True, True, 0)
            btn.add(box)
            btn.connect("clicked", lambda *_, c=cmd: run_cmd(c))
            grid.attach(btn, idx % 2, idx // 2, 1, 1)

        main.pack_start(grid, True, True, 0)
        root.pack_start(main, True, True, 0)

        self.add(root)
        self.connect("destroy", Gtk.main_quit)


if __name__ == "__main__":
    win = XPControlPanel()
    win.show_all()
    Gtk.main()
