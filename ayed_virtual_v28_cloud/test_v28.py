import unittest,json,io,contextlib,ast,sys,types,pickle
from datetime import date,timedelta
from unittest.mock import patch
from pathlib import Path
import modular,motor28
R=json.loads(Path(__file__).with_name('referencia_v28_tortas.json').read_text())
class Regression(unittest.TestCase):
 def setUp(self):
  # Execute only bundled teacher-reviewed reference, never arbitrary uploads/model output.
  self.mod=types.ModuleType('reference28_fixture'); sys.modules[self.mod.__name__]=self.mod
  exec(R['plan']['declarativa']+'\n'+'\n'.join(R['codes'].values()),self.mod.__dict__)
  self.m=self.mod
  for n in ('tortas_file','pedidos_file','ingredientes_file'): setattr(self.m,n,io.BytesIO())
  for i,price in enumerate((600.,400.)):
   x=self.m.Ingrediente(); x.cod_ingrediente=i; x.nombre=['Harina','Chocolate'][i]; x.precio_100grs=price; pickle.dump(x,self.m.ingredientes_file)
  for code,grams in ((10,[100,0,0,0,0,0]),(99,[150,200,0,0,0,0])):
   x=self.m.Torta(); x.cod_torta=code; x.nombre='Torta '+str(code); x.ingredientes=grams; pickle.dump(x,self.m.tortas_file)
 def tearDown(self): sys.modules.pop(self.mod.__name__,None)
 def read(self,f):
  f.seek(0); result=[]
  while True:
   try: result.append(pickle.load(f))
   except EOFError: return result
 def run_input(self,fn,values):
  out=io.StringIO()
  with patch('builtins.input',side_effect=values),contextlib.redirect_stdout(out): fn()
  return out.getvalue()
 def test_static_all(self):
  for m in R['plan']['modulos']: modular.check_module(R['codes'][m['firma']],R['plan'],m)
 def test_price_last(self): self.assertEqual(self.m.calcular_precio(99),1700)
 def test_price_missing(self): self.assertEqual(self.m.calcular_precio(55),-1)
 def test_price_empty(self):
  self.m.tortas_file=io.BytesIO(); self.assertEqual(self.m.calcular_precio(10),-1)
 def test_missing_ingredient(self):
  self.m.ingredientes_file=io.BytesIO(); self.assertEqual(self.m.calcular_precio(99),-1)
 def test_alta_sorted_duplicate(self):
  self.run_input(self.m.alta_torta,['99','50','Nueva','100','200','50','0']); self.assertEqual([x.cod_torta for x in self.read(self.m.tortas_file)],[10,50,99])
 def test_order_and_delivery(self):
  self.run_input(self.m.alta_pedido,['123','55','99','2020-01-01',date.today().isoformat()]); self.run_input(self.m.alta_pedido,['456','10',(date.today()+timedelta(days=1)).isoformat()]); rows=self.read(self.m.pedidos_file); self.assertEqual(len(rows),2); self.assertAlmostEqual(rows[0].precio_final,2040)
  self.run_input(self.m.cambio_estado,[]); self.assertEqual([x.estado for x in self.read(self.m.pedidos_file)],['P','N']); self.run_input(self.m.entrega_torta,['999','123']); self.assertEqual([x.estado for x in self.read(self.m.pedidos_file)],['E','N']); self.assertIn('Torta 99',self.run_input(self.m.torta_mas_vendida,[]))
 def test_empty_order(self):
  self.m.tortas_file=io.BytesIO(); self.assertIn('No existen',self.run_input(self.m.alta_pedido,[]))
 def test_zero_eof(self): self.assertTrue(motor28.audit('def f():\n a.seek(0)\n fin=a.tell()'))
 def test_size_expression(self): self.assertTrue(motor28.audit('def f():\n while a.tell()<tam_reg_a*1:\n  pass'))
 def test_good_eof(self): self.assertFalse(motor28.audit('def f():\n a.seek(0,2)\n fin=a.tell()\n a.seek(0)'))
 def test_variable_array(self): self.assertTrue(motor28.audit('def f():\n a=[None]*total'))
 def test_profile(self):
  s='Ingredientes.dat Torta.dat Pedido.dat precio_100grs cod_torta DNI_Cliente 20% 100grs más vendida alta de torta alta de pedidos cambio de estado entrega de torta 10 al 99'; self.assertTrue(motor28.profile(s)); self.assertIsNone(motor28.profile('torta.dat'))
if __name__=='__main__': unittest.main()
