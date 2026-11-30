"""Fixtures for same-height boards and physically invariant section cuts."""
import math
import unittest
from gate2_sections import section_span, select_profile_landmarks, percentile_y_world
from body_audit_board import MAIN_ORDER, exact_crop

class Gate2GeometryTests(unittest.TestCase):
    def test_midcut_lerps_edges_before_taking_extrema(self):
        # Triangular cross section opens with height: whole-bbox or vertex-nearest cannot pass.
        v=[(-2,1,0),(2,1,0),(0,4,2),(0,-1,2)]
        t=[(0,1,2),(0,1,3)]
        self.assertEqual(section_span([('panel',v,t)], 1, zaxis=2)['span_xyz'], [2.0,2.5,0.0])

    def test_deterministic_anatomical_ranges_and_anchor_choice(self):
        q=[{'z_m':z,'depth_m':w} for z,w in [(1.160,.190),(1.200,.210),(1.250,.205),(1.04,.160),(1.065,.150),(1.079,.155)]]
        b,w=select_profile_landmarks(q,(1.15,1.265),(1.013,1.11))
        self.assertEqual((b['z_m'], w['z_m']),(1.20,1.065))
        self.assertAlmostEqual(percentile_y_world(24),1.27109,places=3)

class Gate2LayoutTests(unittest.TestCase):
    def test_final_primary_layout(self):
        self.assertEqual(MAIN_ORDER,('ref_side','left','right','ref_front','front','ref_back','back'))
    def test_exact_source_crop_bans_cutoff(self):
        from PIL import Image
        a=Image.new('RGBA',(24,30))
        a.paste((222,20,10,255),(8,7,18,26))
        b=exact_crop(a,(4,0,21,30),full_body=True)
        self.assertEqual(b.size,(17,30))
        self.assertEqual(b.getpixel((4,7)), (222,20,10,255))
        with self.assertRaises(ValueError): exact_crop(a,(9,0,21,30),full_body=True)

if __name__=='__main__': unittest.main()
