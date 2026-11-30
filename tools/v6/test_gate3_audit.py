"""Read-only Gate 3 camera, area ratio and contact sheet fixtures."""
import unittest
from render_gate3_face import fixed_camera, FACE_PX, EXPRESSIONS, CAPTURES, MACRO_PX, MACRO_SCALE, fixed_macro
from face_eye_audit_board import pane_y, NEUTRAL_PANELS, EXPRESSION_PANELS
from gate3_eye_visibility import aperture_ratios

class CameraLock(unittest.TestCase):
    def test_anchors_exact_and_head_scale_uniform(self):
        z,h,ppm=fixed_camera()
        self.assertAlmostEqual(FACE_PX[1]/2-(1.628064-z)*ppm,95.)
        self.assertAlmostEqual(FACE_PX[1]/2-(1.348797-z)*ppm,345.)
        self.assertAlmostEqual(FACE_PX[1]/h,ppm)
    def test_grid_does_not_follow_pupils(self):
        self.assertEqual(pane_y(),[95+k*25 for k in range(11)])
        self.assertEqual(NEUTRAL_PANELS[:5],('ref_front','neutral_front','overlay','neutral_left_3q','neutral_left'))
    def test_native_macro_is_not_a_portrait_resample(self):
        center,span,ppm=fixed_macro()
        self.assertEqual(MACRO_PX,(512,512))
        self.assertEqual(MACRO_SCALE,4.)
        self.assertAlmostEqual(ppm,fixed_camera()[2]*4.)
        self.assertAlmostEqual(span*ppm,512.)
        self.assertGreater(center[0],.04)
    def test_round25_8_is_only_the_lower_row_smile(self):
        self.assertEqual(EXPRESSIONS['natural_smile'], {'Fcl_MTH_Up':.35,'Fcl_MTH_Fun':.20})
        self.assertEqual(CAPTURES['neutral_front'], ('natural','front'))
        self.assertEqual(EXPRESSION_PANELS[0],'natural_smile')
        self.assertNotIn('natural_smile',NEUTRAL_PANELS)

    def test_closure_fixture_refuses_iris_hide_shortcut(self):
        self.assertEqual(EXPRESSIONS['close'],{'Fcl_EYE_Close':1.0})
        self.assertEqual(EXPRESSIONS['joy'],{'Fcl_EYE_Joy':1.0})

class RatioContracts(unittest.TestCase):
    def test_metrics_do_not_count_lash_or_nose(self):
        a=(-.071,-.023,1.421,1.461)
        b=(.023,.071,1.421,1.461)
        q=aperture_ratios(a,b,.088,.16)
        self.assertAlmostEqual(q['inner_gap_to_average_width'],.9583333333)
        self.assertAlmostEqual(q['pupil_distance_to_cheek_width'],.55)
        self.assertGreater(q['width_to_height_each'][0],1.16)

if __name__=='__main__':unittest.main()
