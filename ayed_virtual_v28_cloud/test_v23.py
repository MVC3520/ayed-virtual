import tempfile,unittest,hashlib
from pathlib import Path
import memoria,modular
class Memory(unittest.TestCase):
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   old=memoria.DB; memoria.DB=Path(d)/'test.db'
   try:
    s='buscar registro'; p={'declarativa':'import pickle'}; m={'firma':'buscar(cod)','tarea':'buscar registro'}
    e=dict(m,codigo='def buscar(cod):\n return -1',hash=hashlib.sha256(s.encode()).hexdigest(),declarativa=p['declarativa'],estado='docente')
    memoria.save(e); self.assertEqual(memoria.exact(s,p,m),e['codigo']); self.assertIn(e['codigo'],memoria.context(s,p,m)); self.assertIsNone(memoria.exact('otro',p,m)); memoria.restore(memoria.entries()); self.assertEqual(len(memoria.entries()),1)
   finally: memoria.DB=old
 def test_assessment(self):
  self.assertIn('rubrica',modular.assessment(None,'',{'modulos':[]},None))
