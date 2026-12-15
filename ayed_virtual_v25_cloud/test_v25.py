import unittest,tempfile,json
from pathlib import Path
import normativa
class V25(unittest.TestCase):
 def test_policy(self):
  self.assertIn('NOR-001',normativa.prompt())
 def test_checks(self):
  self.assertTrue(normativa.check('f.truncate()')); self.assertTrue(normativa.check('enumerate(a)')); self.assertFalse(normativa.check('for i in range(6):\n print(i)'))
 def test_history(self):
  old=normativa.PATH
  with tempfile.TemporaryDirectory() as d:
   try:
    normativa.PATH=Path(d)/'norma.json'; normativa.PATH.write_bytes(old.read_bytes()); ident=normativa.save_rule('Regla de prueba','docente'); normativa.save_rule('Regla revisada','docente',ident); data=normativa.load(); self.assertEqual(len(data['historial']),2); self.assertEqual(data['historial'][-1]['anterior']['texto'],'Regla de prueba')
   finally: normativa.PATH=old
 def test_patterns(self):
  self.assertIn('contar primero',normativa.patterns('máximo'))
