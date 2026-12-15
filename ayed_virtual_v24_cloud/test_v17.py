import unittest,xml.etree.ElementTree as ET
from academico import check_logic,plan_externos
from modular import check_plan
from final_v14 import Invalid
from chapin import svg
class Tests(unittest.TestCase):
 def test_dummy(self):
  with self.assertRaises(Invalid): check_logic('pickle.dump(dummy, AE)')
 def test_size(self):
  with self.assertRaises(Invalid): check_logic('def principal():\n AE.seek(0,2)\n tamRegEstacion=AE.tell()')
 def test_good(self): check_logic('def principal():\n AE.seek(0)\n pickle.load(AE)\n tamRegEstacion=AE.tell()')
 def test_external(self):
  p=plan_externos({'modulos':[{'firma':'principal()','tarea':'menu'},{'firma':'ordenar_estaciones()','tarea':'ordenar'}]},'ordena_est() (No programar)'); self.assertTrue(check_plan(p)['modulos'][1]['externo'])
 def test_svg(self):
  n={'tipo':'accion','texto':'Mostrar resultado'}
  for i in range(5): n={'tipo':'si','texto':'opcion == 1','si':[{'tipo':'accion','texto':'accion'}],'no':[n]}
  root=ET.fromstring(svg({'nombre':'principal()','bloques':[n]})); self.assertLess(int(root.attrib['width']),2000)
