"""Adds or removes the Claude Code Stop hook in ~/.claude/settings.json."""
import json
import shutil
from pathlib import Path

from . import launch

SETTINGS = Path.home() / ".claude" / "settings.json"
MARK = "--hook"


def _is_ours(hook):
    text = " ".join([str(hook.get("command", ""))]
                    + [str(a) for a in hook.get("args", [])]).lower()
    return MARK in text and ("run.pyw" in text or "claudebuddy" in text)


def _without_ours(groups):
    result = []
    for group in groups:
        kept = [h for h in group.get("hooks", []) if not _is_ours(h)]
        if kept:
            result.append(dict(group, hooks=kept))
    return result


def update(install, path=SETTINGS):
    """Rewrite the settings file, keeping every other setting and hook."""
    config = {}
    if path.exists():
        # A broken file raises here, before anything is overwritten.
        config = json.loads(path.read_text("utf-8-sig") or "{}")
        shutil.copy2(path, path.with_name(path.name + ".buddy-backup"))
    hooks = config.setdefault("hooks", {})
    groups = _without_ours(hooks.get("Stop", []))
    if install:
        program, *args = launch.command()
        groups.append({"hooks": [{
            "type": "command", "command": program, "args": args + [MARK],
            "async": True, "timeout": 10,
        }]})
    if groups:
        hooks["Stop"] = groups
    else:
        hooks.pop("Stop", None)
    if not hooks:
        del config["hooks"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n",
                    "utf-8")
    return path
