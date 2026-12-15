import unittest
from motor27 import audit
class Regression(unittest.TestCase):
 def test_pairs(self):
  pairs=[(31,'f=open("Torta.dat","rb")','f=open("Torta.dat","r+b")'),(33,'f.seek(0)\n tam_reg=f.tell()','f.seek(0)\n pickle.load(f)\n tam_reg=f.tell()'),(34,'f=open("Ingredientes.dat","w+b")','f=open("Ingredientes.dat","rb")'),(35,'while f.tell()<tam_reg:\n  pass','while f.tell()<fin:\n  pass'),(38,'f.seek(tam_reg)','f.seek(0,2)'),(39,'f.write(buffer)','pickle.dump(reg,f)'),(41,'x=int(input())','try:\n  x=int(input())\n except ValueError:\n  x=0'),(42,'x=date(a,b,c)','try:\n  x=date(a,b,c)\n except ValueError:\n  x=None')]
  for i,bad,good in pairs:
   for source,expected in [(bad,True),(good,False)]:
    with self.subTest(rule=i,expected=expected):
     result=audit('def alta_pedido():\n '+source,{},{}); self.assertEqual(any(f'NOR-{i:03d}' in x for x in result),expected)
