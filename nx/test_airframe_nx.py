import math
import unittest
from airframe_nx import parameters_from_project, section_points, half_thickness


class ExchangeTests(unittest.TestCase):
    def project(self):
        return {'type': 'airframe-project', 'schemaVersion': 1, 'units': 'SI',
                'parameters': {'semiSpanM': 5, 'rootChordM': 1.8, 'tipChordM': .9, 'thicknessRatio': .12}}

    def test_units_and_symmetric_closed_contour(self):
        upper, lower = section_points(1.8, 5, .12)
        self.assertEqual((0, 5000, 0), upper[0])
        self.assertEqual((1800, 5000, 0), upper[-1])
        self.assertEqual(upper[-1], lower[0])
        self.assertEqual(upper[0], lower[-1])
        self.assertAlmostEqual(216, 2 * max(p[2] for p in upper), delta=.2)
        for a, b in zip(upper, reversed(lower)):
            self.assertEqual(a[:2], b[:2])
            self.assertEqual(a[2], -b[2])

    def test_closed_edge_reference_ordinate(self):
        self.assertAlmostEqual(.06000706039397028, half_thickness(.3, .12), places=12)
        self.assertEqual(0, half_thickness(1, .12))

    def test_old_schema_one_defaults_to_twelve_percent(self):
        project = self.project()
        del project['parameters']['thicknessRatio']
        self.assertEqual(.12, parameters_from_project(project)['thicknessRatio'])

    def test_rejects_bad_schema_units_values(self):
        for field, value in [('units', 'mm'), ('schemaVersion', 2), ('schemaVersion', True), ('type', 'other')]:
            project = self.project()
            project[field] = value
            with self.assertRaises(ValueError):
                parameters_from_project(project)
        for value in [True, '5', -1, 0, float('nan'), float('inf'), 10001]:
            project = self.project()
            project['parameters']['semiSpanM'] = value
            with self.assertRaises(ValueError):
                parameters_from_project(project)

    def test_half_wings_mirror_and_taper(self):
        right, _ = section_points(.9, 5, .12)
        left, _ = section_points(.9, -5, .12)
        root, _ = section_points(1.8, 0, .12)
        for a, b, r in zip(right, left, root):
            self.assertEqual((a[0], -a[1], a[2]), b)
            self.assertAlmostEqual(r[0], 2*a[0])
            self.assertAlmostEqual(r[2], 2*a[2])


if __name__ == '__main__':
    unittest.main()
