"""Renderer-independent behavior checks for the authored Stage 4A score."""
import math, unittest
import choreography as q

class Score(unittest.TestCase):
    def test_continuous_weight_support(self):
        for tick in range(q.SAMPLES*4+1):
            t=tick/(4*q.FPS)
            live=[q.foot(s,t)for s in 'LR']
            self.assertTrue(any(d[5] and d[6]!='toe tap' for d in live),t)
            self.assertTrue(all(d[2]>=0. for d in live))
    def test_stance_contact_xy_never_drifts(self):
        for side in 'LR':
            for a,b,_,_,h,mode in q.STEPS[side]:
                for dt in (1e-5,1e-4):
                    for t in (a,b):
                        here=q.foot(side,t);near=q.foot(side,t-dt)
                        self.assertLess(math.dist(here[:3],near[:3]),2.5e-6,(side,t,mode))
    def test_full_root_turn_without_retiming(self):
        self.assertEqual(q.SAMPLES/q.FPS,15.)
        self.assertAlmostEqual(q.heading(10.88)-q.heading(7.66),360.)
        self.assertTrue(all(q.heading(t/q.FPS)<q.heading((t+1)/q.FPS) for t in range(230,326)))
    def test_each_phalanx_uses_multiple_true_flex_angles(self):
        for side in 'LR':
            gestures=[q.gesture(side,n/q.FPS) for n in range(q.SAMPLES)]
            for digit in range(5):
                for segment in range(3):
                    v=[g[digit][segment]for g in gestures]
                    self.assertGreater(max(v)-min(v),5.,(side,digit,segment))
    def test_final_contrapposto(self):
        t=449/q.FPS
        l,r=q.foot('L',t),q.foot('R',t); x=q.torso(t)[0]
        self.assertEqual((l[6],r[6]),('toe tap','sole plant'))
        self.assertLess(abs(x-r[0]),.033)

if __name__=='__main__':unittest.main()
