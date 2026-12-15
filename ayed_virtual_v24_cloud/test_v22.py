import unittest,ast
from robust22 import clean_source,parse_response,fixed_arrays,repair_plan,local22
from modular import check_module,check_plan
class V22(unittest.TestCase):
 def test_clean(self):
  self.assertEqual(clean_source('def f():\n    pass\n}'),'def f():\n    pass')
  self.assertEqual(clean_source('x = {1: 2}'),'x = {1: 2}')
 def test_direct(self):
  self.assertEqual(parse_response('```python\ndef f():\n pass\n```','codigo')['codigo'],'def f():\n pass')
 def test_json(self):
  self.assertEqual(parse_response('texto {"modulos": []} fin')['modulos'],[])
 def test_array(self):
  self.assertEqual(fixed_arrays('x=[0,0,0,0,0]'),'x = [0] * 5')
 def test_plan(self):
  p=repair_plan({'modulos':[{'firma':'principal()','tarea':'menu'},{'firma':'nueva_estacion()','tarea':'alta'},{'firma':'fin_programa()','tarea':'cerrar'}]},'ORDENA-EST() provisto')
  p=check_plan(p); self.assertEqual(len(p['modulos']),3); self.assertTrue(p['modulos'][-1]['externo']); self.assertIn('ORDENA_EST',p['modulos'][1]['requiere'])
 def test_local(self):
  p={'declarativa':'import pickle\nestaciones_file=None\nsensores_file=None\nmediciones_file=None\ntam_reg_estaciones=0\nclass Estacion:\n def __init__(self): self.codEstacion=0\nclass Sensor:\n def __init__(self): self.codSensor=0','modulos':[{'firma':f,'tarea':'tarea'} for f in ('principal()','nueva_estacion()','recarga_bateria()','registrar_medicion()','reporte_mediciones()','buscar_estacion(cod)','buscar_sensor(cod)')]}
  for m in (p['modulos'][0],p['modulos'][-2],p['modulos'][-1]):
   c=local22('ESTACIONES.DAT SENSORES.DAT MEDICIONES.DAT recarga medición',p,m); self.assertIsNotNone(c); check_module(c,p,m)
