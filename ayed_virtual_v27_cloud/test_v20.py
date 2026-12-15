import unittest, io, pickle
from contrato import check
from final_v14 import Invalid
from patrones import local
class R:
 def __init__(self,c): self.codigo=c
class V20(unittest.TestCase):
 def setUp(self):
  self.p={'declarativa':'import pickle\nAF=None\nclass R:\n def __init__(self): self.codigo=0','modulos':[{'firma':'principal()','tarea':'menu'},{'firma':'contar(cod)','tarea':'contar'}]}
 def test_counter(self):
  m={'firma':'contar(cod)','tarea':'contar','patron':{'tipo':'contador','archivo':'AF','campo':'codigo'}}
  code=local('',self.p,m); self.assertIsNotNone(code); check(code,self.p,m)
  f=io.BytesIO(); ns={'AF':f,'pickle':pickle}; exec(code,ns) # trusted local template only
  self.assertEqual(ns['contar'](1),0)
  for c in (1,2,1,10000): pickle.dump(R(c),f)
  self.assertEqual(ns['contar'](1),2); self.assertEqual(ns['contar'](9),0)
 def test_contract(self):
  m=self.p['modulos'][1]
  for code in ('def contar(cod):\n return desconocido','def contar(cod):\n x=R(1)\n return 0','def contar(cod):\n x=open("x","rb")\n return 0','def contar(cod):\n x=0\n while x!=5:\n  print(x)\n return 0'):
   with self.assertRaises(Invalid): check(code,self.p,m)
 def test_required(self):
  with self.assertRaises(Invalid): check('def contar(cod):\n return 0',self.p,dict(self.p['modulos'][1],requiere=['auxiliar']))
 def test_exception_loop(self):
  with self.assertRaises(Invalid): check('def contar(cod):\n x=0\n while x<5:\n  try:\n   x+=1\n  except ValueError:\n   print(x)\n return x',self.p,self.p['modulos'][1])
