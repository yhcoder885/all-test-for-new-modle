"""Independent small acceptance fixtures; use `python -m unittest` in this folder."""
import unittest
from PIL import Image
from audit_board import same_height_anchors, ref_isotropy, grid_rows, PANEL_ORDER

class BoardTests(unittest.TestCase):
    def im(self,a,b,x=30):
        im=Image.new('RGBA',(100,150));im.paste((255,120,130,255),(x,a,x+40,b));return im
    def test_world_locked_horizontal_images_may_differ_only_one_pixel(self):
        self.assertEqual(same_height_anchors([self.im(10,140),self.im(10,139),self.im(11,140)]),(10,140))
        with self.assertRaises(ValueError):same_height_anchors([self.im(10,140),self.im(17,140)])
    def test_reference_transform_one_scale_x_and_y(self):
        sx,sy,off=ref_isotropy((29,746),(10,140))
        self.assertAlmostEqual(sx,sy);self.assertAlmostEqual(sy*29+off,10);self.assertAlmostEqual(sy*746+off,140)
    def test_grid_covers_total_height(self):
        self.assertEqual(grid_rows(10,110),list(range(10,111,10)))
    def test_five_columns_both_rows(self):
        self.assertEqual(PANEL_ORDER,(('ref_side','left','right','ref_back','back'),('ref_front','front','left_3q','right_3q','top')))
