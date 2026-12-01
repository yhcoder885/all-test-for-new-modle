import unittest,numpy as np
from optimize_exact import invariant,redundant_track
class Exact(unittest.TestCase):
 def test_micro_drift_is_not_constant(self):
  v=np.array([[0.125,0.0,0],[np.nextafter(np.float32(.125),np.float32(1)),0,0]],'f4');self.assertFalse(invariant(v)[0])
  self.assertFalse(redundant_track(v,np.array([.125,0,0]),'translation',False))
 def test_one_bit_and_constant_foreign_baseline_preserved(self):
  v=np.repeat(np.array([[.125,0,0]],'f4'),3,0);self.assertTrue(invariant(v)[0]);self.assertTrue(redundant_track(v,[.125,0,0],'translation',False));self.assertFalse(redundant_track(v,[.12499999,0,0],'translation',False))
 def test_signed_zero_does_not_silently_change(self):
  v=np.array([[-0.,1.,0],[-0.,1.,0]],'f4');self.assertFalse(redundant_track(v,[0.,1.,0.],'translation',False));self.assertTrue(redundant_track(v,[-0.,1.,0.],'translation',False))
 def test_face_and_psd_are_never_pruned(self):
  v=np.zeros((50,57),'f4');self.assertFalse(redundant_track(v,np.zeros(57),'weights',True))
 def test_unsigned_normalized_semantics(self):
  v=np.full((30,1),51339,'<u2');self.assertTrue(redundant_track(v,[51339/65535],'weights',False,True));self.assertFalse(redundant_track(v,[float(np.float32(51339/65535))],'weights',False,True))
if __name__=='__main__':unittest.main()
