"""Fast host checks. Blender-specific assertions run during make.py asset/study."""
from collections import Counter
from math import degrees, sqrt
from pathlib import Path
import json
import sys
import unittest

from shapely.geometry import Polygon, LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jlh_survey as survey
import make


class Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = make.location()
        cls.ways = cls.site["ways"]
        cls.north = Polygon(cls.ways[make.NORTH][4])
        cls.south = Polygon(cls.ways[make.SOUTH][4])
        cls.far = json.loads((make.ROOT/"assets/校园远景.json").read_text("utf8"))["ways"]

    def test_anchor_and_two_wings(self):
        self.assertEqual(self.site["anchor"], [-63.55, -417.87, -5.56])
        self.assertAlmostEqual(degrees(self.site["angle"]), .25552953, places=7)
        self.assertAlmostEqual(self.north.distance(self.south), 10.395, places=3)
        for footprint in (self.north, self.south):
            self.assertTrue(footprint.is_valid)
            self.assertLess(footprint.distance(Point(0, 26)), 524)
        for way in (make.NORTH, make.SOUTH):
            self.assertNotIn(way, self.far)

    def test_neighbours(self):
        for source, way, name, north, south in [
                (self.ways, "299961621", "金智楼", 123.0685, 124.2701),
                (self.ways, "300030310", "李文正图书馆", 360.4443, 403.0883),
                (self.far, "299961597", "电子电工实验楼", 123.4898, 123.6928),
                (self.far, "300020042", "行政办公楼", 166.4627, 133.9593),
                (self.ways, "300176520", "中央大道", 19.9813, 20.9364),
                (self.ways, "630686700", "三江西路", 18.475, 63.7991)]:
            with self.subTest(landmark=name):
                kind, label, _, _, pts = source[way]
                shape = LineString(pts) if kind == "road" else Polygon(pts)
                self.assertEqual(label, name)
                self.assertAlmostEqual(shape.distance(self.north), north, delta=.001)
                self.assertAlmostEqual(shape.distance(self.south), south, delta=.001)

    def test_projection(self):
        for key, count, limit in [("实拍方向", 16, 7.35), ("航拍方向", 16, 5.3),
                                  ("街角", 12, 5.7)]:
            with self.subTest(camera=key):
                errors = survey.residuals(key)
                self.assertEqual(len(errors), count)
                rms = sqrt(sum(e*e for e in errors.values())/count)
                self.assertLess(rms, limit)
                self.assertLess(max(errors.values()), 17.)

    def test_original_blocks(self):
        old, _ = make.previous()
        self.assertEqual(len(old["parts"]), 291)
        self.assertEqual(len(old["surface"]), 6)
        # The repeated window strips must still belong to the correct building.
        for footprint, levels in [(self.north, 6), (self.south, 4)]:
            windows = [p for p in old["parts"] if p[0] == "farpane"
                       and footprint.distance(Point(p[1], p[2])) < .25]
            self.assertEqual(len(windows), levels*10)
            self.assertEqual(len({p[3] for p in windows}), levels)

    def test_closed_inscriptions(self):
        data = make.lettering()
        self.assertEqual(set(data), {"directory_en", "directory", "plaque", "name", "rim", "crest"})
        for name, (vertices, faces) in data.items():
            with self.subTest(relief=name):
                edges = Counter()
                self.assertEqual({point[2] for point in vertices}, {-.5, .5})
                for face in faces:
                    self.assertEqual(len(set(face)), len(face))
                    edges.update(zip(face, face[1:]+face[:1]))
                self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()))

    def test_entrance_clearance(self):
        surfaces = {key: points for key, points, _ in make.paving(self.site)}
        approach = [(x, y) for x, y, z in surfaces["brick"] if z > -.01]
        self.assertAlmostEqual(min(x for x, _ in approach), -2.16, places=4)
        self.assertGreater(max(x for x, _ in approach), 15.15)
        self.assertGreater(max(y for _, y in approach)-min(y for _, y in approach), 15.)
        self.assertEqual(max(p[2] for p in surfaces["asphalt"]), -.023)


if __name__ == "__main__":
    unittest.main()
