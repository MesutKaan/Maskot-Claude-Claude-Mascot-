"""Watches the Claude desktop app on macOS and Linux (experimental).

Windows uses masaustu_izle.ps1 instead. Element names are inspected locally;
only the kind of work is sent to Claude Buddy.
"""
import json
import os
import re
import subprocess
import sys
import time

from . import events

_STOP = re.compile(r"^stop\b|durdur", re.I)
_PATTERNS = {
    "video": re.compile(r"\.(mp4|mov|webm|gif)\b", re.I),
    "code": re.compile(r"copy code|kodu kopyala|"
                       r"\.(py|js|ts|html|css|java|cs|cpp|sh)\b", re.I),
    "image": re.compile(r"\.(png|jpe?g|svg|webp)\b", re.I),
    "file": re.compile(r"\.(pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b", re.I),
}


def is_busy(items):
    """items is a list of (role, name) pairs."""
    return any("button" in role.lower() and _STOP.search(name)
               for role, name in items)


def counts(items):
    result = dict.fromkeys(list(_PATTERNS) + ["picture", "links"], 0)
    for role, name in items:
        role = role.lower()
        result["picture"] += "image" in role
        result["links"] += "link" in role
        for kind, pattern in _PATTERNS.items():
            result[kind] += bool(pattern.search(name))
    return result


def classify(before, after):
    added = {key: after[key] - before[key] for key in after}
    if added["video"] > 0:
        return "video"
    if added["code"] > 0:
        return "code"
    if added["image"] > 0:
        return "image"
    if added["file"] > 0:
        return "file"
    if added["picture"] > 0:
        return "image"
    return "search" if added["links"] >= 3 else "message"


class Tracker:
    """Feed it snapshots; it returns a kind once an answer has finished."""

    def __init__(self):
        self.before, self.quiet = None, 0

    def feed(self, items):
        if is_busy(items):
            if self.before is None:
                self.before = counts(items)
            self.quiet = 0
        elif self.before is not None and items:
            self.quiet += 1
            if self.quiet >= 3:
                kind = classify(self.before, counts(items))
                self.before, self.quiet = None, 0
                return kind
        return None


def linux_items():
    import gi
    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi

    items, stack = [], []
    desktop = Atspi.get_desktop(0)
    for i in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(i)
        if app and (app.get_name() or "").lower().startswith("claude"):
            stack.append(app)
    while stack and len(items) < 6000:
        node = stack.pop()
        try:
            items.append((node.get_role_name() or "", node.get_name() or ""))
            stack.extend(filter(None, (node.get_child_at_index(i)
                                for i in range(node.get_child_count()))))
        except Exception:  # elements vanish while the page changes
            pass
    return items


_JXA = """
const out = [];
function walk(e, depth) {
  if (depth > 40 || out.length > 3000) return;
  let role = '', name = '';
  try { role = e.role(); } catch (x) {}
  try { name = e.name() || e.description() || ''; } catch (x) {}
  out.push([role, String(name)]);
  let children = [];
  try { children = e.uiElements(); } catch (x) {}
  for (const c of children) walk(c, depth + 1);
}
const found = Application('System Events').processes.whose({ name: 'Claude' })();
for (const p of found) for (const w of p.windows()) walk(w, 0);
JSON.stringify(out);
"""


def mac_items():
    try:
        done = subprocess.run(["osascript", "-l", "JavaScript", "-e", _JXA],
                              capture_output=True, text=True, timeout=20)
        return json.loads(done.stdout or "[]")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return []


def main(argv):
    show = "--show" in argv
    parent = os.getppid()
    read = mac_items if sys.platform == "darwin" else linux_items
    tracker, last = Tracker(), None
    while os.getppid() == parent:  # stop when Claude Buddy is gone
        items = read()
        if show:
            names = sorted({n for r, n in items if "button" in r.lower() and n})
            if names != last:
                last = names
                print(len(items), "öğe:", " | ".join(names), flush=True)
        kind = tracker.feed(items)
        if kind:
            if show:
                print("Bitti:", kind, flush=True)
            events.send("done", "claude-desktop", kind=kind)
        time.sleep(0.7)


if __name__ == "__main__":
    main(sys.argv[1:])
