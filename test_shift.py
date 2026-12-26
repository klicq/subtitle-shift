import unittest
from shift import retime, stamp, millis

SRT = "7\n00:00:01,000 --> 00:00:02,000 X1:3\nHello\nthere\n"


class ShiftTests(unittest.TestCase):
    def test_crop(self):
        self.assertEqual(retime(SRT, -1500), "1\n00:00:00,000 --> 00:00:00,500 X1:3\nHello\nthere\n")
        self.assertEqual(retime(SRT, -2100), "")

    def test_drift(self):
        self.assertIn("00:00:03,500", retime(SRT, anchors=(0, 500, 1000, 2000)))
        with self.assertRaises(ValueError):
            retime(SRT, anchors=(1, 0, 1, 8))

    def test_long_video(self):
        self.assertEqual(millis(stamp(400000000)), 400000000)
