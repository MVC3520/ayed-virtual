import unittest,json
from final_v14 import convert,solve,Invalid
from chapin import svg
GOOD='''def buscar(A, x):
    i = 0
    pos = -1
    while i < len(A) and pos == -1:
        if A[i] == x:
            pos = i
        i = i + 1
    return pos

def principal():
    A = [0] * 10
    print(buscar(A, 2))
principal()
'''
class Tests(unittest.TestCase):
 def test_good(self):
  d=convert(GOOD); self.assertEqual(len(d['modulos']),2); self.assertIn('RETORNAR pos',svg(d['modulos'][1]))
 def test_bad(self):
  for bad in ['A = []','A.append(1)','break','continue','return 1','print(sum(A))','foo()','x = (1,2)','x = [i for i in A]','while True:\n            pass']:
   with self.subTest(bad=bad), self.assertRaises(Invalid): convert(GOOD.replace('i = i + 1',bad))
 def test_retry(self):
  replies=iter([json.dumps({'codigo':GOOD.replace('i = i + 1','break')}),json.dumps({'codigo':GOOD})]); self.assertEqual(len(solve('m','e',{},lambda x:None,lambda *a,**k:next(replies))['modulos']),2)
 def test_reject(self):
  with self.assertRaises(Invalid): solve('m','e',{},lambda x:None,lambda *a,**k:json.dumps({'codigo':'x=[]'}))
if __name__=='__main__': unittest.main()
