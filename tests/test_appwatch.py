import unittest

from claude_buddy.appwatch import Tracker

STOP = ("push button", "Yanıtı durdur")


class TrackerTests(unittest.TestCase):
    def run_answer(self, extra):
        tracker = Tracker()
        self.assertIsNone(tracker.feed([STOP]))
        done = [tracker.feed([("label", "x")] + extra) for _ in range(3)]
        return done[-1]

    def test_kinds(self):
        self.assertEqual(self.run_answer([]), "message")
        self.assertEqual(self.run_answer([("AXButton", "Copy code")]), "code")
        self.assertEqual(self.run_answer([("image", "")]), "image")
        self.assertEqual(self.run_answer([("link", "rapor.pdf")]), "file")

    def test_nothing_without_an_answer(self):
        self.assertIsNone(Tracker().feed([("label", "x")]))


if __name__ == "__main__":
    unittest.main()
