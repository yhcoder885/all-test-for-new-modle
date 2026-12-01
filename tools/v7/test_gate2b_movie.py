import unittest
import numpy as np
from gate2b_movie import timing, frameplan, highexcerpt, frame_mad, view_matching

def sample_station(length=600):
    return [{'best_effort_timestamp':1000*i,'pkt_duration':1000} for i in range(length)]
class Gates(unittest.TestCase):
    def test_real_presentation(self):
        timing(sample_station())
        f=sample_station()
        f[441]['best_effort_timestamp'] += 1
        self.assertRaises(ValueError,timing,f)
    def test_endpoint_not_movie_frame(self):
        self.assertRaises(ValueError,timing,sample_station(601))
        self.assertEqual(frameplan()[0],1)
        self.assertEqual(frameplan()[-1],600)
        self.assertEqual(len(set(frameplan())),40)
    def test_highlight_no_interpolation_or_speed_shift(self):
        a=highexcerpt()
        self.assertEqual((a[0],a[-1]),(382,433))
        self.assertTrue(all(b-a==3 for a,b in zip(a,a[1:])))
    def test_luma_MAD_uses_signed_math(self):
        a=np.zeros((160,160),dtype=np.uint8)
        b=np.full((160,160),255,dtype=np.uint8)
        self.assertEqual(frame_mad(b,a),255.0)
    def test_front_quadrant_match_rejects_wrong_frame(self):
        a=np.full((18,20),75,dtype=np.uint8); b=np.full((9,10),78,dtype=np.uint8)
        c=b.copy(); c[1:7,1:7]=240
        self.assertAlmostEqual(view_matching(a,b),3.0)
        self.assertGreater(view_matching(a,c),40)
if __name__=='__main__':unittest.main()
