import numpy as np
import unittest
from psd_math import psd_weight,fit_correction,axis_angle,normalize
class TestPSD(unittest.TestCase):
 def test_locked_weight_formula(self):
    w=psd_weight(np.array([0,22.3,25.,57.5,90.,110.]))
    np.testing.assert_array_equal(w,[0,0,0,.5,1,1])
 def test_torch_ellipse_inverse_skin(self):
    L=np.repeat(np.diag([.7,.9,1.])[None,None],3,axis=0)
    m=np.array([[.01,.002,-.007]])
    a=np.array([.65,.8,1.])
    e=np.einsum('fnij,nj,f->fni',L,m,a)
    result=fit_correction(L,e,a,.000001)
    np.testing.assert_allclose(result,m,atol=1e-7,rtol=1e-5)
 def test_axis_angle_ignores_roll(self):
    self.assertAlmostEqual(float(axis_angle([0,1,0],[0,2,1],[0,0,1])),0.)
    self.assertAlmostEqual(float(axis_angle([1,0,0],[0,1,0],[0,0,1])),90.)
if __name__=='__main__':unittest.main()
