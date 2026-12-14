import unittest
from unittest.mock import patch,Mock
from motor import revisar,RULES,_cloud_generate
from tutor_v12 import MATRIX,SEARCH,example,attach_refs
class V12(unittest.TestCase):
 def test_matrix(self):
  self.assertEqual(revisar(MATRIX,RULES),[])
  ns={'print':lambda *a:None}; exec(MATRIX,ns); m=ns['M']; m[0][0]=9; self.assertEqual(m[1][0],0); self.assertEqual(len(m),5)
 def test_search(self):
  self.assertEqual(revisar(SEARCH,RULES),[]); ns={}; exec(SEARCH,ns); f=ns['buscar']; self.assertEqual(f([1,3],3),1); self.assertEqual(f([],3),-1); self.assertEqual(f([1],3),-1)
 def test_return(self): self.assertTrue(revisar('def f(x):\n if x: return 1\n return 0',RULES))
 def test_refs(self): self.assertIn('apunte.pdf',attach_refs('Texto [F1]',[{'file':'apunte.pdf','page':8}]))
 def test_cloud(self):
  r=Mock(ok=True,status_code=200); r.json.return_value={'choices':[{'message':{'content':'ok'},'finish_reason':'stop'}]}
  with patch.dict('os.environ',{'GROQ_API_KEY':'fake'}),patch('motor.requests.post',return_value=r) as post:
   self.assertEqual(_cloud_generate('openai/gpt-oss-20b',[],lambda x:None),'ok'); self.assertEqual(post.call_args.kwargs['json']['max_completion_tokens'],4096)
if __name__=='__main__': unittest.main()
