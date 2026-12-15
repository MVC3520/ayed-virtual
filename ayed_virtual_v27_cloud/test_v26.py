import unittest,json,ast
from pathlib import Path
import motor26
from final_v14 import Invalid
class V26(unittest.TestCase):
 def setUp(self):
  self.p={'declarativa':'import pickle\ningredientes_file=None\ntortas_file=None\npedidos_file=None','modulos':[{'firma':n+'()','requiere':[]} for n in ('principal','menu','alta_torta','alta_pedido','cambio_estado','entrega_torta','torta_mas_vendida')]+[{'firma':'calcular_precio(cod_torta)','requiere':[]}]}; motor26.plan_contract(self.p)
 def test_dependencies(self):
  self.assertEqual(self.p['modulos'][0]['requiere'],['menu']); self.assertIn('calcular_precio',self.p['modulos'][3]['requiere'])
 def test_principal_missing(self):
  with self.assertRaises(Invalid): motor26.check('def principal():\n menu()',self.p,self.p['modulos'][0])
 def test_scaffold(self):
  for m in self.p['modulos'][:2]:
   c=motor26.scaffold('Ingredientes.dat Torta.dat Pedido.dat',self.p,m); compile(c,'<pattern>','exec'); motor26.check(c,self.p,m)
 def test_unreachable(self):
  with self.assertRaises(Invalid): motor26.integration(self.p,{'principal()':'def principal():\n pass','menu()':'def menu():\n pass'})
 def test_seek_condition(self):
  with self.assertRaises(Invalid): motor26.check('def alta_torta():\n while f.tell()<f.seek(0,2):\n  pass',self.p,self.p['modulos'][2])
 def test_zero(self):
  with self.assertRaises(Invalid): motor26.check('def alta_torta():\n while f.tell()<tam*0:\n  pass',self.p,self.p['modulos'][2])
 def test_procedure_return(self):
  with self.assertRaises(Invalid): motor26.check('def alta_torta():\n return 1',self.p,self.p['modulos'][2])
 def test_unrelated(self):
  self.assertIsNone(motor26.scaffold('otro examen',self.p,self.p['modulos'][0]))
