import unittest
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from struct import pack
import numpy as np
import capture_dance_media as audit

class CaptureMediaTests(unittest.TestCase):
    def test_exact_pts_rules_reject_duplicate_and_shifted_exposure(self):
        self.assertTrue(audit.exact_pts([0,512,1024], Fraction(1,15360), 3))
        self.assertFalse(audit.exact_pts([0,512,512], Fraction(1,15360), 3))
        self.assertFalse(audit.exact_pts([512,1024,1536], Fraction(1,15360), 3))

    def test_audit_lag_detects_nontrivial_one_frame_desync(self):
        samples=[]
        for dx in range(5):
            s=np.full((50,90),231,np.uint8)
            s[15:45,17+3*dx:45+3*dx]=87
            samples.append(s)
        ali=audit.sync_robustness(samples,samples,border=(1,1,1,1))
        bad=audit.sync_robustness(samples,samples[1:]+samples[-1:],border=(1,1,1,1))
        self.assertGreater(ali['lag_separation']['same_beats_next']['fraction'],.99)
        self.assertGreater(ali['lag_separation']['same_beats_previous']['fraction'],.99)
        self.assertLess(bad['lag_separation']['same_beats_previous']['fraction'],.40)
        self.assertGreater(bad['paired_active_mae']['max'],5.5)

    def test_crop_sentinel_rejects_offscreen_native_tail(self):
        a=np.full((50,90),231,np.uint8)
        a[9:48,34:47]=27
        self.assertEqual(audit.figure_bounds(a)['min_border'],2)
        a[49,45]=27
        self.assertEqual(audit.figure_bounds(a)['min_border'],0)

    def test_joint_pose_compare_rejects_merely_relabelled_native_witness(self):
        j={"C_Hips":[0.0,0.28,0.89],"C_Head":[0.0,0.27,1.47]}
        actor=[dict(frame=i,native_blender_frame=i+1,joint_world_blender_m=j,face_morph_weights={"Fcl_EYE_Close":0.0})
               for i in (0,1)]
        m=audit.joint_match(actor,actor)
        self.assertEqual(m["max_joint_error_mm"],0.0)
        shifted=[*actor]
        shifted[1]={**actor[1],"joint_world_blender_m":{**j,"C_Hips":[0.0,-0.28,0.89]}}
        self.assertAlmostEqual(audit.joint_match(actor,shifted)["max_joint_error_mm"],560.0)
        with self.assertRaisesRegex(ValueError,"frame"):
            audit.joint_match(actor,reversed(actor))

    def test_faststart_atoms_fail_on_bad_order_or_truncated(self):
        def box(t):return pack('>I4s',8,t)
        with TemporaryDirectory() as td:
            p=Path(td)/'fake.mp4'
            p.write_bytes(box(b'ftyp')+box(b'moov')+box(b'mdat'))
            self.assertTrue(audit.mp4_top_atoms(p)['faststart'])
            p.write_bytes(box(b'ftyp')+box(b'mdat')+box(b'moov'))
            self.assertFalse(audit.mp4_top_atoms(p)['faststart'])
            p.write_bytes(box(b'ftyp')+box(b'moov')+pack('>I4s',200,b'mdat'))
            with self.assertRaisesRegex(ValueError,'truncated'):
                audit.mp4_top_atoms(p)

if __name__=='__main__':
    unittest.main()
