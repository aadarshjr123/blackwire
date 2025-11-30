import subprocess
import sys

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")
from gi.repository import Gtk, AppIndicator3
from . import config


class BlackWireTray:
    def __init__(self):
        self.indicator = AppIndicator3.Indicator.new(
            "blackwire-indicator",
            "utilities-terminal",
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_attention_icon("utilities-terminal")
        self.indicator.set_title("Black Wire")

        menu = Gtk.Menu()

        item_pair = Gtk.MenuItem(label="Open Pair Page")
        item_pair.connect("activate", self.on_pair)
        menu.append(item_pair)

        item_restart = Gtk.MenuItem(label="Restart Server")
        item_restart.connect("activate", self.on_restart)
        menu.append(item_restart)

        item_quit = Gtk.MenuItem(label="Quit Tray")
        item_quit.connect("activate", self.on_quit)
        menu.append(item_quit)

        menu.show_all()
        self.indicator.set_menu(menu)

    def on_pair(self, _):
        subprocess.Popen(
            ["xdg-open", f"http://localhost:{config.PORT}/pair"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def on_restart(self, _):
        subprocess.Popen(
            ["systemctl", "--user", "restart", "blackwire.service"]
        )

    def on_quit(self, _):
        Gtk.main_quit()


def main():
    BlackWireTray()
    Gtk.main()


if __name__ == "__main__":
    main()
