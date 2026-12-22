import math
import unittest
from airframe_nx import parameters_from_project, section_points, half_thickness, rib_stations, spar_sections, leading_edge_offset, planform_sections


class ExchangeTests(unittest.TestCase):
    def project(self):
        return {'type': 'airframe-project', 'schemaVersion': 1, 'units': 'SI',
                'parameters': {'semiSpanM': 5, 'rootChordM': 1.8, 'tipChordM': .9, 'thicknessRatio': .12}}

    def test_units_and_symmetric_closed_contour(self):
        upper, lower = section_points(1.8, 5, .12)
        self.assertEqual((0, 5000, 0), upper[0])
        self.assertEqual((-1800, 5000, 0), upper[-1])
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

    def test_structure_stations_and_backward_compatibility(self):
        self.assertFalse(parameters_from_project(self.project())['structureEnabled'])
        project = self.project()
        project['parameters'].update(semiSpanM=6, structureEnabled=True)
        p = parameters_from_project(project)
        stations = rib_stations(p)
        self.assertEqual(25, len(stations))
        self.assertEqual(1, stations.count(0))
        self.assertEqual((-6, 6), (stations[0], stations[-1]))
        self.assertTrue(all(abs(stations[i]-stations[i-1]-.5) < 1e-12 for i in range(1,len(stations))))

    def test_web_has_prescribed_normal_thickness_and_mirrors(self):
        p = parameters_from_project(self.project())
        front = spar_sections(p, .65, 1)
        left = spar_sections(p, .65, -1)
        slope = (.65-.25) * (p['tipChordM']-p['rootChordM'])/p['semiSpanM']
        width = front[0][1][0] - front[0][0][0]
        self.assertAlmostEqual(5, width / math.sqrt(1+slope*slope), places=10)
        for right_points, left_points in zip(front,left):
            for a,b in zip(right_points,left_points):
                self.assertEqual((a[0],-a[1],a[2]), b)

    def test_zero_quarter_chord_sweep_for_taper_and_reverse_taper(self):
        for root, tip in [(1.8, .9), (.9, 1.8), (1.8, 1.8)]:
            for chord, y in [(root, 0), (tip, 6), (tip, -6)]:
                offset = leading_edge_offset(root, chord)
                upper, lower = section_points(chord, y, .12, leading_edge_m=offset)
                self.assertAlmostEqual(-250*root, upper[0][0]+.25*(upper[-1][0]-upper[0][0]))
                self.assertEqual(upper[0], lower[-1])
                self.assertEqual(upper[-1], lower[0])
                p = parameters_from_project(self.project())
                p.update(rootChordM=root, tipChordM=tip)
                sections = spar_sections(p, .25, 1)
                centers = [(s[0][0]+s[1][0])/2 for s in sections]
                self.assertAlmostEqual(centers[0], centers[1])

    def test_nose_is_forward_and_front_spar_is_closer_to_nose(self):
        p = parameters_from_project(self.project())
        for chord in [p['rootChordM'], p['tipChordM']]:
            upper, lower = section_points(chord, 0, .12, leading_edge_m=leading_edge_offset(p['rootChordM'], chord))
            self.assertGreater(upper[0][0], upper[-1][0])
        front = spar_sections(p, p['frontSparRatio'], 1)
        rear = spar_sections(p, p['rearSparRatio'], 1)
        for f, r in zip(front, rear):
            self.assertGreater((f[0][0]+f[1][0])/2, (r[0][0]+r[1][0])/2)

    def test_swept_wing_quarter_chord_and_normal_web_thickness(self):
        project = self.project()
        project['parameters'].update(semiSpanM=6, rootChordM=2.4, tipChordM=.9, quarterChordSweepDeg=25)
        p = parameters_from_project(project)
        expected_shift = 6*math.tan(math.radians(25))
        for sign in [-1, 1]:
            offset = leading_edge_offset(2.4, .9, sign*6, 25)
            upper, _ = section_points(.9, sign*6, .12, leading_edge_m=offset)
            quarter_x = upper[0][0]+.25*(upper[-1][0]-upper[0][0])
            self.assertAlmostEqual(expected_shift, (-quarter_x-600)/1000)
            web = spar_sections(p, .65, sign)
            centers = [(s[0][0]+s[1][0])/2 for s in web]
            slope = (centers[1]-centers[0])/6000
            width = web[0][1][0]-web[0][0][0]
            self.assertAlmostEqual(5, width/math.sqrt(1+slope*slope))
        for bad in [True, '25', float('nan'), 46, -46]:
            project['parameters']['quarterChordSweepDeg'] = bad
            with self.assertRaises(ValueError):
                parameters_from_project(project)

    def test_kink_has_straight_le_unswept_inner_te_and_25_degree_outer_quarter(self):
        project = self.project()
        project['parameters'].update(semiSpanM=6, rootChordM=2.4, tipChordM=.9,
                                     quarterChordSweepDeg=25, trailingEdgeKinkSpanM=1.5)
        p = parameters_from_project(project)
        a, b, c = planform_sections(p)
        self.assertEqual((0, 1.5, 6), (a[0], b[0], c[0]))
        self.assertAlmostEqual(a[1]+a[2], b[1]+b[2])
        self.assertAlmostEqual(b[2]/b[0], c[2]/c[0])
        quarter_slope = ((c[2]+.25*c[1])-(b[2]+.25*b[1]))/(c[0]-b[0])
        self.assertAlmostEqual(25, math.degrees(math.atan(quarter_slope)))
        self.assertGreater((c[2]+c[1]-b[2]-b[1])/(c[0]-b[0]), .1)
        self.assertTrue(.9 < b[1] < 2.4)

    def test_kink_webs_join_and_keep_normal_thickness_on_both_panels(self):
        p = parameters_from_project(self.project())
        p.update(semiSpanM=6, rootChordM=2.4, tipChordM=.9, quarterChordSweepDeg=25, trailingEdgeKinkSpanM=1.5)
        for fraction in [.2, .65]:
            previous = None
            for index in [0, 1]:
                right, left = spar_sections(p, fraction, 1, index), spar_sections(p, fraction, -1, index)
                centers = [(s[0][0]+s[1][0])/2 for s in right]
                slope = (centers[1]-centers[0])/(right[1][0][1]-right[0][0][1])
                self.assertAlmostEqual(5, (right[0][1][0]-right[0][0][0])/math.sqrt(1+slope*slope))
                if previous is not None:
                    self.assertAlmostEqual(previous, centers[0])
                previous = centers[1]
                for rp, lp in zip(right, left):
                    for r, l in zip(rp, lp):
                        self.assertEqual((r[0], -r[1], r[2]), l)

    def test_kink_rejects_bad_station_and_negative_chord(self):
        self.assertEqual(0, parameters_from_project(self.project())['trailingEdgeKinkSpanM'])
        for kink in [True, '1.5', -.1, 5, float('nan')]:
            project = self.project()
            project['parameters']['trailingEdgeKinkSpanM'] = kink
            with self.assertRaises(ValueError):
                parameters_from_project(project)
        project = self.project()
        project['parameters'].update(semiSpanM=6, rootChordM=.1, tipChordM=.1,
                                     quarterChordSweepDeg=45, trailingEdgeKinkSpanM=5.9)
        with self.assertRaises(ValueError):
            parameters_from_project(project)

    def test_structure_rejects_bad_spacing_crossed_spars_and_oversized_walls(self):
        for changes in [{'frontSparRatio': .8}, {'ribSpacingM': .01}, {'sparThicknessM': .05},
                        {'ribSpacingM': .05, 'semiSpanM': 100}, {'structureEnabled': 'yes'}]:
            project = self.project()
            project['parameters'].update(structureEnabled=True)
            project['parameters'].update(changes)
            with self.assertRaises(ValueError):
                parameters_from_project(project)


if __name__ == '__main__':
    unittest.main()
