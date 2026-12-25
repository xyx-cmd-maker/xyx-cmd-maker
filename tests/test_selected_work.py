"""Offline contract for refreshing the live profile illustration."""

import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.selected_work import layout, render, timed_rows

SOURCE = (Path(__file__).resolve().parents[1] / "assets/trajectory.svg").read_text(encoding="utf-8")


class AnimationTests(unittest.TestCase):
    def test_all_name_lengths_fit_without_truncation(self):
        for length in range(1, 101):
            for name in ["M" * length, ("abc-._" * 17)[:length]]:
                lines, pitch = layout(name)
                self.assertEqual("".join(lines), name)
                self.assertLessEqual(len(lines), 3)
                self.assertTrue(all(0 < len(line) * pitch <= 1080 for line in lines))

    def test_new_project_types_after_the_previous_name_has_cleared(self):
        names = ["original", "a" * 100, "new-project"]
        shows, finish = timed_rows(names)
        previous_end = 0
        for name, lines, _, times in shows:
            self.assertEqual(name, "".join(lines))
            self.assertGreater(times[0][0], previous_end)
            self.assertGreaterEqual(times[-1][2] - times[-1][1], 1500)
            for first, second in zip(times, times[1:]):
                self.assertLess(first[1], second[0])
                self.assertGreater(first[2], second[3])
            previous_end = times[0][3]
        self.assertGreater(finish, previous_end)

    def test_labels_are_complete_and_in_order(self):
        names = ["Embodied-Intelligence-Survey", "YOLO-Extension", "a.B_c-1", "W" * 100]
        root = ET.fromstring(render(SOURCE, names))
        projects = root.findall(".//*[@data-repo]")
        self.assertEqual([p.get("data-repo") for p in projects], names)
        for name, group in zip(names, projects):
            lines = group.findall(".//{*}text")
            self.assertEqual("".join(line.text or "" for line in lines), name)
            for line in lines:
                self.assertLessEqual(float(line.attrib["textLength"]), 1080)
        self.assertEqual("".join(x.attrib["data-glyph"] for x in root.findall(".//*[@data-glyph]")),
                         "Selected work.")

    def test_regeneration_only_replaces_the_dynamic_layer(self):
        fresh = render(SOURCE, ["first", "second"])
        self.assertEqual(render(fresh, ["first", "second"]), fresh)
        changed = render(fresh, ["renamed"])
        self.assertEqual(changed, render(SOURCE, ["renamed"]))
        self.assertNotIn("second", changed)
        self.assertEqual(re.findall(r"<image [^>]+>", SOURCE), re.findall(r"<image [^>]+>", changed))
        self.assertIn('id="still"', fresh)
        self.assertIn("prefers-reduced-motion", fresh)

    def test_no_repositories_keeps_the_title(self):
        svg = render(SOURCE, [])
        self.assertFalse(ET.fromstring(svg).findall(".//*[@data-repo]"))
        self.assertIn("Selected work.", svg)

    def test_bad_data_or_template_fails_before_writing(self):
        for name in ["", "<script>", "a/b", "y" * 101, "a\nb"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                render(SOURCE, [name])
        with self.assertRaises(ValueError):
            render("<svg/>", ["name"])
