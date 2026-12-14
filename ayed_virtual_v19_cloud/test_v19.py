import unittest, io, pickle, struct
from patrones import busqueda_dicotomica,busqueda_secuencial
from academico import check_logic,Invalid
from modular import code_text
class Registro:
 def __init__(self,codigo): self.codigo=codigo
class Tests(unittest.TestCase):
 def test_patterns(self):
  for ordered in (True,False):
   f=io.BytesIO(); offsets={}
   for cod in ([1,2,3] if ordered else [3,1,2]):
    offsets[cod]=f.tell(); pickle.dump(Registro(cod),f)
   tam=offsets[2]-offsets[1] if ordered else 0
   ns={'AF':f,'pickle':pickle,'tamReg':tam}
   source=busqueda_dicotomica('buscar','AF','codigo','tamReg') if ordered else busqueda_secuencial('buscar','AF','codigo')
   exec(source,ns) # trusted template only, never model output
   for cod in (1,2,3): self.assertEqual(ns['buscar'](cod),offsets[cod])
   self.assertEqual(ns['buscar'](9),-1)
   f.seek(0);f.truncate();self.assertEqual(ns['buscar'](1),-1)
 def test_errors(self):
  for code in ('x=1//0','superior=tamRegEstacion-1','AS.seek(medio*tamRegEstacion)'):
   with self.assertRaises(Invalid): check_logic(code)
 def test_fence(self): self.assertEqual(code_text('x=1\n```','x'),'x=1')
 def test_external(self):
  with self.assertRaises(Invalid): check_logic('def nueva_estacion():\n pass',{'modulos':[{'firma':'ordena_est()','externo':True}]},{'firma':'nueva_estacion()'})
