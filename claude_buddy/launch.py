"""How to start this program again, as a script or as a frozen exe."""
import sys
from pathlib import Path


def command():
    """Return [executable, *args] that starts Claude Buddy without a console."""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    python = Path(sys.executable)
    windowless = python.with_name("pythonw.exe")
    if windowless.exists():
        python = windowless
    return [str(python), str(Path(__file__).resolve().parent.parent / "run.pyw")]
