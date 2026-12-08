import unittest,tempfile,json,math
from pathlib import Path
import numpy as np
import psychometrics as p
class TestPsychometrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=p.load(p.ROOT/'data/cells.json')
    def test_archived_totals(self):
        expected={'floating':[0,5,13,15,17,18],'shadow':[0,0,0,0,5,30],'roughness':[3,8,15,15,15,15],'fov':[1,0,0,13,24,30]}
        for op,h in self.d['hits'].items():np.testing.assert_array_equal(np.sum(h,axis=0),expected[op])
        self.assertEqual(4*10*30,1200)
    def test_group_split(self):
        a=np.array(self.d['hits']['roughness']); c=[s in p.CURVED for s in self.d['scenes']];np.testing.assert_array_equal(a[c].sum(0),[3,8,15,15,15,15]);self.assertEqual(a[np.logical_not(c)].sum(),0)
    def test_zero_ceiling(self):
        z=p.fit([0,0,0,0,0,0],5);self.assertIsNone(z['alpha']);self.assertEqual(z['ceiling'],0);self.assertTrue(math.isinf(p.crossing([z])))
    def test_threshold_definition(self):
        f=dict(gamma=.02,ceiling=.50,alpha=.2,beta=.02);self.assertTrue(math.isinf(p.crossing([f])))
        f['ceiling']=1;self.assertAlmostEqual(p.crossing([f]),.2)
    def test_asymptotic_equality(self):
        g=dict(gamma=0,ceiling=1,alpha=.1,beta=.02);z=dict(gamma=0,ceiling=0,alpha=None,beta=None);self.assertTrue(math.isinf(p.crossing([g,z])))
    def test_censored_quantile(self):
        z=p.threshold_summary([.2]*50+[math.inf]*50);self.assertEqual(z['ci'],[.2,math.inf]);self.assertEqual(z['reached_fraction'],.5)
    def test_monotonic_bounded(self):
        for h in self.d['hits'].values():
            f=p.fit(np.sum(h,axis=0),10);y=p.pred(f,p.GRID);self.assertTrue(np.all(np.diff(y)>=-1e-12));self.assertTrue(np.all((y>=0)&(y<=1)))
    def test_roughness_likelihood(self):
        a=np.array(self.d['hits']['roughness']);c=np.array([s in p.CURVED for s in self.d['scenes']]);f=p.fit(a.sum(0),10);g=p.fit(a[c].sum(0),5);z=p.fit(a[~c].sum(0),5);self.assertGreater(f['nll']-g['nll']-z['nll'],80);self.assertTrue(math.isinf(p.crossing([g,z])))
    def test_raw_loader_and_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            k=Path(tmp)/'key';j=Path(tmp)/'judgments';keys=[];js=[]
            for op,rows in self.d['hits'].items():
                for scene,counts in zip(self.d['scenes'],rows):
                    for m,n,h in zip(self.d['mags'],self.d['n_per_scene'],counts):
                        for r in range(n):
                            tid=str(len(keys));keys.append(dict(id=tid,artifact=scene,op=op,m=m));js.append(dict(id=tid,verdicts=[dict(id=p.TARGET[op],status='FAIL' if r<h else 'PASS')]))
            k.write_text(json.dumps(keys));j.write_text('\n'.join(map(json.dumps,js)));self.assertEqual(p.from_raw(k,j)['hits'],self.d['hits']);j.write_text(j.read_text()+'\n'+json.dumps(js[0]));self.assertRaises(ValueError,p.from_raw,k,j)
    def test_seed_reproducibility(self):
        x=p.clean_json(p.run(self.d,3,12));y=p.clean_json(p.run(self.d,3,12));self.assertEqual(x,y)
if __name__=='__main__':unittest.main()
