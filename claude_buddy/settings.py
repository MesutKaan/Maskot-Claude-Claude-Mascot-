"""Settings stored as JSON in %APPDATA%/ClaudeBuddy."""
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path


def data_dir():
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    return Path(base) / "ClaudeBuddy"


@dataclass
class Settings:
    enabled: bool = True
    sound: bool = True
    volume: float = 0.4
    duration: float = 3.5
    watch_app: bool = False

    def clamp(self):
        self.volume = max(0.0, min(1.0, float(self.volume)))
        self.duration = max(2.5, min(8.0, float(self.duration)))
        return self


def load():
    try:
        raw = json.loads((data_dir() / "settings.json").read_text("utf-8"))
        known = {k: v for k, v in raw.items()
                 if k in Settings.__dataclass_fields__}
        return Settings(**known).clamp()
    except (OSError, ValueError, TypeError, AttributeError):
        return Settings()


def save(settings):
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "settings.json").write_text(
        json.dumps(asdict(settings.clamp()), indent=2), "utf-8")
