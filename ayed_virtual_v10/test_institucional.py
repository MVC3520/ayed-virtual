import unittest, tempfile, json
from pathlib import Path
from openpyxl import Workbook
from institucional import expired, safe_excel, health, fingerprint
class InstitutionalTests(unittest.TestCase):
 def test_timeout(self):
  self.assertFalse(expired(0,1799)); self.assertTrue(expired(0,1800))
 def test_excel(self):
  w=Workbook(); s=w.active; s.append(['=1+1','normal',42]); safe_excel(s); self.assertEqual(s['A1'].data_type,'s'); self.assertEqual(s['C1'].value,42)
 def test_health(self):
  self.assertEqual(health()['PDF faltantes'],[]); self.assertEqual(health()['documentos indexados'],14); self.assertEqual(len(fingerprint()),64)
 def test_missing(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); (p/'indice.json').write_text(json.dumps([{'file':'a.pdf'}])); self.assertEqual(health(p)['PDF faltantes'],['a.pdf'])
