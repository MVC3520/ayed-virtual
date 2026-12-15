import unittest,tempfile,json,hashlib
from pathlib import Path
import memoria,modular,mejora24
class V24(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.old=memoria.DB; memoria.DB=Path(self.tmp.name)/'test.db'
 def tearDown(self):
  memoria.DB=self.old; self.tmp.cleanup()
 def test_repair(self):
  c='def f(x):\n return x not in (1,2,3)'; out,changes=mejora24.repair(c); self.assertTrue(changes); self.assertIn('x != 1 and x != 2 and (x != 3)',out)
 def test_reference_complete(self):
  a=json.loads(Path('biblioteca_v22.json').read_text()); memoria.restore(a); e=next(x for x in a if x['firma']=='nueva_estacion()'); self.assertIn(e['codigo'],memoria.context('test',{},e,limit=7000))
 def test_adapt(self):
  c='def f():\n global tam_reg_estaciones\n tam_reg_estaciones=1'; self.assertIn('global tam_reg_estacion\n',mejora24.adapt(c,{'declarativa':'tam_reg_estacion=0'}))
 def test_history(self):
  memoria.record('x',{'firma':'f()'},'bad','error','fallido'); self.assertEqual(memoria.history()[0]['codigo'],'bad')
 def test_identical(self):
  self.assertTrue(mejora24.ast_equal('x=1','x = 1 # comment'))
 def test_bound_reference(self):
  s='exam'; p={'declarativa':'import pickle\ntam_reg_estacion=0','modulos':[{'firma':'principal()','tarea':'menu'},{'firma':'f()','tarea':'test'}]}; m=p['modulos'][1]; e=dict(m,codigo='def f():\n global tam_reg_estaciones\n tam_reg_estaciones=1',hash=hashlib.sha256(s.encode()).hexdigest(),estado='referencia vinculada'); memoria.save(e); self.assertIsNotNone(mejora24.reference(s,p,m,lambda x:None)); self.assertIsNone(mejora24.reference('other',p,m,lambda x:None))
