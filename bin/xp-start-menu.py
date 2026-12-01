#!/usr/bin/env python3
import os
import socket
import subprocess
import sys
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Garcon", "1.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, Garcon, GLib

SOCK_PATH = f"/tmp/xp-start-menu-{os.getuid()}.sock"
OPEN_FLAG = "/tmp/xp-start-menu-open.flag"

CSS = b"""
#xp-start-win {
    background-color: #1449A8;
    border: 2px solid #002C7A;
    border-radius: 6px 6px 0 0;
    box-shadow: inset 1px 1px 2px rgba(0, 0, 0, 0.45), inset -1px 0 1px rgba(0, 0, 0, 0.3);
    font-family: "Tahoma", sans-serif;
    font-size: 9pt;
}
#xp-header {
    background-image: linear-gradient(to bottom, #4994EC 0%, #236AD4 45%, #1656BC 100%);
    padding: 7px 10px;
    border-radius: 4px 4px 0 0;
    border-bottom: 2px solid #E59700;
}
#xp-avatar {
    border: 2px solid #FFFFFF;
    border-radius: 4px;
    background-color: #D3E5FA;
}
#xp-username {
    color: #FFFFFF;
    font-family: "Tahoma", sans-serif;
    font-weight: bold;
    font-size: 12pt;
    text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.65);
}
#xp-left {
    background-color: #FFFFFF;
    padding: 6px 4px;
}
#xp-right {
    background-color: #D3E5FA;
    border-left: 1px solid #95BDEE;
    padding: 6px 4px;
}
.xp-item-left {
    background: transparent;
    border: none;
    border-radius: 2px;
    padding: 4px 6px;
    color: #000000;
}
.xp-item-left:hover {
    background-color: #316AC5;
    color: #FFFFFF;
}
.xp-item-left:hover .xp-sub {
    color: #E0EAFF;
}
.xp-sub {
    color: #808080;
    font-size: 8pt;
}
.xp-item-right {
    background: transparent;
    border: none;
    border-radius: 2px;
    padding: 4px 6px;
    color: #0A246A;
}
.xp-item-right:hover {
    background-color: #316AC5;
    color: #FFFFFF;
}
.xp-bold {
    font-weight: bold;
}
.xp-sep-left {
    background-color: #D6D6D6;
    min-height: 1px;
    margin: 4px 8px;
}
.xp-sep-right {
    background-color: #A4C4EB;
    min-height: 1px;
    margin: 4px 8px;
}
#xp-all-progs {
    background: transparent;
    border: none;
    border-radius: 2px;
    padding: 5px 8px;
    color: #000000;
    font-weight: bold;
}
#xp-all-progs:hover {
    background-color: #316AC5;
    color: #FFFFFF;
}
#xp-footer {
    background-image: linear-gradient(to bottom, #428CE8 0%, #1F63CB 50%, #1450B2 100%);
    padding: 6px 10px;
    border-top: 1px solid #0B3A85;
}
.xp-foot-btn {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 3px;
    padding: 3px 8px;
    color: #FFFFFF;
    font-size: 8.5pt;
}
.xp-foot-btn:hover {
    background-color: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.45);
}
"""


def load_icon(name, size=24):
    theme = Gtk.IconTheme.get_default()
    try:
        if os.path.isabs(name) and os.path.exists(name):
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(name, size, size, True)
            return Gtk.Image.new_from_pixbuf(pb)
        if theme.has_icon(name):
            pb = theme.load_icon(name, size, Gtk.IconLookupFlags.FORCE_SIZE)
            return Gtk.Image.new_from_pixbuf(pb)
    except Exception:
        pass
    try:
        pb = theme.load_icon("application-x-executable", size, Gtk.IconLookupFlags.FORCE_SIZE)
        return Gtk.Image.new_from_pixbuf(pb)
    except Exception:
        return Gtk.Image.new_from_icon_name("application-x-executable", Gtk.IconSize.MENU)


class XPStartMenu(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_name("xp-start-win")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.POPUP_MENU)
        self.set_keep_above(True)
        self.submenu_open = False
        self.all_menu = None

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        # Header
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header.set_name("xp-header")
        avatar_frame = Gtk.Box()
        avatar_frame.set_name("xp-avatar")
        avatar_frame.add(load_icon("avatar-default", 42))
        header.pack_start(avatar_frame, False, False, 0)
        user_lbl = Gtk.Label(label=os.environ.get("USER", "User"), xalign=0)
        user_lbl.set_name("xp-username")
        header.pack_start(user_lbl, True, True, 0)
        root.pack_start(header, False, False, 0)

        # Body
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)

        # Left column (White)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        left.set_name("xp-left")
        left.set_size_request(210, -1)

        left.pack_start(self._left_item("Internet", "Vivaldi", "vivaldi-stable", "vivaldi-stable", 32, True), False, False, 0)
        left.pack_start(self._left_item("Telegram", "Telegram Desktop", "telegram", "Telegram", 32, True), False, False, 0)

        sep1 = Gtk.Box()
        sep1.get_style_context().add_class("xp-sep-left")
        left.pack_start(sep1, False, False, 2)

        left.pack_start(self._left_item("File Manager", None, "system-file-manager", "thunar", 28), False, False, 0)
        left.pack_start(self._left_item("Command Prompt", None, "utilities-terminal", "xfce4-terminal", 28), False, False, 0)
        left.pack_start(self._left_item("Antigravity", None, "antigravity", "antigravity", 28), False, False, 0)
        left.pack_start(self._left_item("Spotify", None, "spotify", "spotify", 28), False, False, 0)
        left.pack_start(self._left_item("Hydra Launcher", None, "hydra", "hydra", 28), False, False, 0)

        left.pack_start(Gtk.Box(), True, True, 0)

        sep2 = Gtk.Box()
        sep2.get_style_context().add_class("xp-sep-left")
        left.pack_start(sep2, False, False, 2)

        all_btn = Gtk.Button()
        all_btn.set_name("xp-all-progs")
        all_btn.set_relief(Gtk.ReliefStyle.NONE)
        abox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        abox.pack_start(Gtk.Label(label="All Programs", xalign=0.5), True, True, 0)
        abox.pack_end(load_icon("/home/pon4ikisdonut/.icons/Windows-XP/xp-allprogs-arrow.png", 16), False, False, 4)
        all_btn.add(abox)
        all_btn.connect("clicked", self.on_all_programs)
        left.pack_start(all_btn, False, False, 0)

        body.pack_start(left, True, True, 0)

        # Right column (Light Blue)
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        right.set_name("xp-right")
        right.set_size_request(185, -1)

        home = os.path.expanduser("~")
        right.pack_start(self._right_item("My Documents", "folder-documents", f"thunar '{home}/Documents'", True), False, False, 0)
        right.pack_start(self._right_item("My Pictures", "folder-pictures", f"thunar '{home}/Pictures'", True), False, False, 0)
        right.pack_start(self._right_item("My Music", "folder-music", f"thunar '{home}/Music'", True), False, False, 0)
        right.pack_start(self._right_item("My Computer", "computer", "thunar /", True), False, False, 0)

        rsep1 = Gtk.Box()
        rsep1.get_style_context().add_class("xp-sep-right")
        right.pack_start(rsep1, False, False, 2)

        right.pack_start(self._right_item("Control Panel", "preferences-system", "/home/pon4ikisdonut/.local/bin/xp-control-panel.py"), False, False, 0)
        right.pack_start(self._right_item("Display Properties", "preferences-desktop-display", "xfce4-display-settings"), False, False, 0)
        right.pack_start(self._right_item("Appearance", "preferences-desktop-theme", "xfce4-appearance-settings"), False, False, 0)

        rsep2 = Gtk.Box()
        rsep2.get_style_context().add_class("xp-sep-right")
        right.pack_start(rsep2, False, False, 2)

        right.pack_start(self._right_item("Search...", "system-search", "xfce4-appfinder"), False, False, 0)
        right.pack_start(self._right_item("Run...", "system-run", "xfce4-appfinder --collapsed"), False, False, 0)

        body.pack_start(right, True, True, 0)
        root.pack_start(body, True, True, 0)

        # Footer
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        footer.set_name("xp-footer")
        footer.pack_start(Gtk.Box(), True, True, 0)

        logoff = Gtk.Button()
        logoff.get_style_context().add_class("xp-foot-btn")
        logoff.set_relief(Gtk.ReliefStyle.NONE)
        lbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        lbox.pack_start(load_icon("/home/pon4ikisdonut/.icons/Windows-XP/xp-logoff-24.png", 24), False, False, 0)
        lbox.pack_start(Gtk.Label(label="Log Off"), False, False, 0)
        logoff.add(lbox)
        logoff.connect("clicked", lambda *_: self.run_cmd("xfce4-session-logout"))
        footer.pack_start(logoff, False, False, 0)

        shut = Gtk.Button()
        shut.get_style_context().add_class("xp-foot-btn")
        shut.set_relief(Gtk.ReliefStyle.NONE)
        sbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        sbox.pack_start(load_icon("/home/pon4ikisdonut/.icons/Windows-XP/xp-shutdown-24.png", 24), False, False, 0)
        sbox.pack_start(Gtk.Label(label="Turn Off Computer"), False, False, 0)
        shut.add(sbox)
        shut.connect("clicked", lambda *_: self.run_cmd("xfce4-session-logout"))
        footer.pack_start(shut, False, False, 0)

        root.pack_start(footer, False, False, 0)
        self.add(root)
        root.show_all()

        self.connect("key-press-event", self.on_key)
        self.connect("focus-out-event", self.on_focus_out)

        # Pre-build All Programs menu in background
        GLib.idle_add(self._build_all_programs)

    def run_cmd(self, cmd):
        self.hide()
        subprocess.Popen(cmd, shell=True, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def _left_item(self, title, subtitle, icon_name, cmd, icon_size=24, bold=False):
        btn = Gtk.Button()
        btn.get_style_context().add_class("xp-item-left")
        btn.set_relief(Gtk.ReliefStyle.NONE)
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        box.pack_start(load_icon(icon_name, icon_size), False, False, 0)
        tbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        lbl = Gtk.Label(label=title, xalign=0)
        if bold:
            lbl.get_style_context().add_class("xp-bold")
        tbox.pack_start(lbl, False, False, 0)
        if subtitle:
            sub = Gtk.Label(label=subtitle, xalign=0)
            sub.get_style_context().add_class("xp-sub")
            tbox.pack_start(sub, False, False, 0)
        box.pack_start(tbox, True, True, 0)
        btn.add(box)
        btn.connect("clicked", lambda *_: self.run_cmd(cmd))
        return btn

    def _right_item(self, title, icon_name, cmd, bold=False):
        btn = Gtk.Button()
        btn.get_style_context().add_class("xp-item-right")
        btn.set_relief(Gtk.ReliefStyle.NONE)
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        box.pack_start(load_icon(icon_name, 24), False, False, 0)
        lbl = Gtk.Label(label=title, xalign=0)
        if bold:
            lbl.get_style_context().add_class("xp-bold")
        box.pack_start(lbl, True, True, 0)
        btn.add(box)
        btn.connect("clicked", lambda *_: self.run_cmd(cmd))
        return btn

    def _build_all_programs(self):
        if self.all_menu is not None:
            return False
        menu = Gtk.Menu()
        Garcon.set_environment("XFCE")
        gmenu = Garcon.Menu.new_applications()
        try:
            gmenu.load(None)
            for sub in gmenu.get_menus():
                if not sub.get_visible():
                    continue
                sub_item = Gtk.MenuItem(label=sub.get_name())
                sub_menu = Gtk.Menu()
                for app in sub.get_items():
                    if isinstance(app, Garcon.MenuItem) and app.get_show_in_environment():
                        mi = Gtk.MenuItem(label=app.get_name())
                        cmd = (app.get_command() or "").split("%")[0].strip()
                        if cmd:
                            mi.connect("activate", lambda _m, c=cmd: self.run_cmd(c))
                            sub_menu.append(mi)
                sub_item.set_submenu(sub_menu)
                menu.append(sub_item)
        except Exception:
            pass
        menu.connect("deactivate", lambda *_: setattr(self, "submenu_open", False))
        menu.show_all()
        self.all_menu = menu
        return False

    def _sync_start_btn(self, pressed):
        try:
            if pressed:
                open(OPEN_FLAG, "w").close()
            elif os.path.exists(OPEN_FLAG):
                os.unlink(OPEN_FLAG)
        except OSError:
            pass
        subprocess.Popen(
            "xfce4-panel --plugin-event=genmon-26:refresh:bool:true; xfce4-panel --plugin-event=genmon-27:refresh:bool:true",
            shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    def hide(self):
        super().hide()
        self._sync_start_btn(False)

    def toggle(self):
        if self.get_visible():
            self.hide()
            return
        disp = Gdk.Display.get_default()
        seat = disp.get_default_seat()
        _, px, py = seat.get_pointer().get_position()
        mon = disp.get_monitor_at_point(px, py)
        geo = mon.get_geometry()
        _, nat = self.get_preferred_size()
        self.move(geo.x, geo.y + geo.height - 30 - nat.height)
        self._sync_start_btn(True)
        self.show()
        self.present()

    def on_key(self, _w, ev):
        if ev.keyval == Gdk.KEY_Escape:
            self.hide()

    def on_focus_out(self, _w, _ev):
        if not self.submenu_open:
            GLib.timeout_add(100, lambda: self.hide() or False)

    def on_all_programs(self, btn):
        self._build_all_programs()
        self.submenu_open = True
        self.all_menu.popup_at_widget(btn, Gdk.Gravity.EAST, Gdk.Gravity.WEST, None)


def run_daemon(show_immediately=False):
    if os.path.exists(SOCK_PATH):
        try:
            os.unlink(SOCK_PATH)
        except OSError:
            pass

    win = XPStartMenu()
    if show_immediately:
        win.toggle()

    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(SOCK_PATH)
    srv.listen(5)
    srv.setblocking(False)

    def on_conn(source, _cond):
        try:
            conn, _ = source.accept()
            conn.recv(64)
            conn.close()
            win.toggle()
        except Exception:
            pass
        return True

    GLib.io_add_watch(srv, GLib.IO_IN, on_conn)
    Gtk.main()


def main():
    if "--daemon" in sys.argv:
        run_daemon(show_immediately=False)
        return

    # Instant toggle via Unix socket
    if os.path.exists(SOCK_PATH):
        try:
            cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            cli.connect(SOCK_PATH)
            cli.sendall(b"toggle")
            cli.close()
            return
        except Exception:
            pass

    # Fallback: start daemon and show
    run_daemon(show_immediately=True)


if __name__ == "__main__":
    main()
