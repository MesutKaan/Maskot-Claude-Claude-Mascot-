"""Re-creates the 'Claude Buddy' desktop shortcut."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from claude_buddy import shortcuts  # noqa: E402

shortcuts.create()
print("Masaüstüne 'Claude Buddy' kısayolu eklendi.")
