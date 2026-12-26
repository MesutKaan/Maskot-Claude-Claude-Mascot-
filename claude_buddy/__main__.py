"""Command line entry point."""
import argparse
import json
import sys

from . import events


def main(argv=None):
    parser = argparse.ArgumentParser(prog="claude-buddy")
    group = parser.add_mutually_exclusive_group()
    for flag, text in (
            ("--hook", "called by Claude Code when it stops"),
            ("--test", "ask the running buddy to celebrate"),
            ("--settings", "start with the settings panel open"),
            ("--quit", "stop the running buddy"),
            ("--installed", "first start after installing"),
            ("--install-hooks", "add the Claude Code Stop hook"),
            ("--uninstall-hooks", "remove the Claude Code Stop hook")):
        group.add_argument(flag, action="store_true", help=text)
    args = parser.parse_args(argv)

    if args.hook:
        # Drain the hook's JSON. Never print or fail: Claude must not be
        # disturbed just because the buddy is not running.
        kind = ""
        try:
            if sys.stdin:
                data = json.loads(sys.stdin.buffer.read() or b"{}")
                reply = data.get("last_assistant_message")
                if reply:
                    kind = "code" if "```" in reply else "message"
        except (OSError, ValueError, AttributeError):
            pass
        events.send("done", "claude-code", kind=kind)
        return 0
    if args.test or args.quit:
        kind = "test" if args.test else "quit"
        if events.send(kind):
            return 0
        print("Claude Buddy çalışmıyor. Önce başlat: py run.pyw")
        return 1
    if args.install_hooks or args.uninstall_hooks:
        from . import hooks
        try:
            print("Güncellendi:", hooks.update(args.install_hooks))
        except (OSError, json.JSONDecodeError) as error:
            print("Ayar dosyası değiştirilemedi:", error)
            return 1
        return 0
    try:
        from . import app
    except ImportError as error:
        print("PySide6 eksik (%s). Kurulum dosyasını çalıştırın." % error)
        return 1
    app.main(args.settings, args.installed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
