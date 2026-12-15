import unittest
from motor import Index, revisar, validar, RULES
class Tests(unittest.TestCase):
 def test_index(self):
  i=Index(); self.assertEqual(len({r['file'] for r in i.rows}),14); self.assertTrue(i.search('posicionamiento relativo','Archivos')); self.assertTrue(i.search('arreglos','Arreglos y registros'))
 def test_fixed(self): self.assertEqual(revisar('V=10*[0]\nM=[0]*3\nfor i in range(3):\n    M[i]=[0]*4',RULES),[])
 def test_bad(self):
  for code in ['x=[]','x.append(1)','while True:\n    break','x=a[1:2]','def f():\n    return 1,2','import numpy','x=[i for i in range(3)]']:
   self.assertTrue(revisar(code,RULES),code)
 def test_fence(self): self.assertTrue(validar('```python\nx=[]\n```',RULES))
if __name__=='__main__': unittest.main()
