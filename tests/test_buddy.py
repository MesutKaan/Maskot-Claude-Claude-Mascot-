import io
import json
import queue
import tempfile
import unittest
import urllib.error
import urllib.request
import wave
from pathlib import Path

from claude_buddy import animation, audio, events, hooks
from claude_buddy.kinds import KINDS


class BuddyTests(unittest.TestCase):
    def test_jingle_length(self):
        with wave.open(io.BytesIO(audio.build_wav())) as w:
            self.assertTrue(1.4 < w.getnframes() / w.getframerate() < 2.1)

    def test_frames_render_and_fade(self):
        for i in range(0, 106):
            animation.render(i / 30)
        self.assertEqual(max(animation.render(3.5, 3.5).data[3::4]), 0)

    def test_every_kind(self):
        for kind, (text, _) in KINDS.items():
            self.assertLessEqual(len(text), 16)
            for i in range(0, 106, 3):
                animation.render(i / 30, 3.5, text, kind)

    def test_events(self):
        inbox = queue.Queue()
        server = events.serve(inbox.put, port=0)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        self.assertTrue(events.send("done", "x", port=port))
        self.assertEqual(inbox.get(timeout=2).source, "x")
        # A request without the header (as from a web page) is refused.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with self.assertRaises(urllib.error.HTTPError):
            opener.open("http://127.0.0.1:%d/event" % port, data=b"{}")
        self.assertTrue(inbox.empty())

    def test_hooks_keep_other_settings(self):
        other = {"hooks": [{"type": "command", "command": "echo hi"}]}
        original = {"model": "x", "hooks": {"Stop": [other]}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text(json.dumps(original), "utf-8")
            hooks.update(True, path)
            hooks.update(True, path)
            self.assertEqual(len(json.loads(path.read_text())["hooks"]["Stop"]), 2)
            hooks.update(False, path)
            self.assertEqual(json.loads(path.read_text()), original)


if __name__ == "__main__":
    unittest.main()
