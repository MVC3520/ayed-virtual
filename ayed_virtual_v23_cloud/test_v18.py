import unittest,os
from unittest.mock import patch,Mock
import modular
from hibrido import principal_local
class V18(unittest.TestCase):
 def test_local(self):
  p={'declarativa':'import pickle\nAE=None\nAS=None\nAM=None\ntamRegEstacion=0','modulos':[{'firma':x+'()','tarea':'opción'} for x in ('principal','nueva_estacion','recarga_bateria','registrar_medicion','reporte_mediciones')]}
  s='ESTACIONES.DAT SENSORES.DAT MEDICIONES.DAT recarga medición'
  with patch('modular.module_raw') as remote:
   result=modular.generate_checked('x',s,p,p['modulos'][0],lambda x:None)
   self.assertEqual(result['origen'],'patrón local'); remote.assert_not_called()
  self.assertIsNone(principal_local('otro examen',p,p['modulos'][0]))
 def test_quota(self):
  r=Mock(ok=False,status_code=429,headers={'retry-after':'60'});r.json.return_value={'error':{'message':'quota'}}
  with patch.dict(os.environ,{'AYED_BACKEND':'groq','GROQ_API_KEY':'test'}),patch('modular.requests.post',return_value=r) as post:
   with self.assertRaisesRegex(modular.Invalid,'429'): modular.ask('x','test',lambda x:None)
   post.assert_called_once()
