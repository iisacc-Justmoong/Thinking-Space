"""Verify the macOS icon asset and the built preview bundle without launching it."""

import os
from pathlib import Path
import plistlib
import struct
import unittest


ROOT = Path(__file__).resolve().parents[1]
ICON = ROOT / "resources" / "AppIcon.icns"
BUNDLE = Path(os.environ.get(
    "THINKING_SPACE_ICON_BUNDLE", ROOT / "build" / "Thinking_Space_IconPreview.app"
))


class ApplicationIconTests(unittest.TestCase):
    def test_icon_contains_standard_representations(self):
        data = ICON.read_bytes()
        self.assertGreaterEqual(len(data), 8)
        self.assertEqual(data[:4], b"icns")
        self.assertEqual(struct.unpack_from(">I", data, 4)[0], len(data))
        offset = 8
        types = set()
        while offset < len(data):
            self.assertGreaterEqual(len(data) - offset, 8)
            kind, length = struct.unpack_from(">4sI", data, offset)
            self.assertGreaterEqual(length, 8)
            self.assertLessEqual(offset + length, len(data))
            types.add(kind)
            offset += length
        self.assertEqual(offset, len(data))
        # iconutil can encode the 16- and 32-pixel images with either modern
        # or older equivalent element codes; both represent standard sizes.
        self.assertTrue(types & {b"icp4", b"ic04"})
        self.assertTrue(types & {b"icp5", b"ic05"})
        self.assertTrue({b"ic07", b"ic08", b"ic09", b"ic10"} <= types)

    def test_bundle_declares_the_application_icon(self):
        with (BUNDLE / "Contents" / "Info.plist").open("rb") as stream:
            info = plistlib.load(stream)
        self.assertEqual(info["CFBundleIconFile"], "AppIcon.icns")
        self.assertEqual(info["CFBundleName"], "Thinking Space")

    def test_bundle_uses_the_source_icon(self):
        bundled = BUNDLE / "Contents" / "Resources" / "AppIcon.icns"
        self.assertTrue(bundled.is_symlink(), "The local bundle must link to the source asset")
        self.assertEqual(bundled.resolve(strict=True), ICON.resolve(strict=True))


if __name__ == "__main__":
    unittest.main()
