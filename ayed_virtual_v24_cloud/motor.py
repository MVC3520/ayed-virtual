import threading, os
from contextlib import contextmanager
import ast, re, json, math, unicodedata, collections, pathlib, requests
ROOT=pathlib.Path(__file__).parent
URL='http://127.0.0.1:11434/api'
RULES={'Listas dinámicas':True,'Tuplas, diccionarios y conjuntos':True,'break y continue':True,'while True':True,'Comprensiones':True,'Slicing':True,'Retorno múltiple':True,'NumPy':True,'match/case':True,'Una única instrucción return':True}
def tokens(s):
 s=unicodedata.normalize('NFKD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c))
 return re.findall(r'[a-z0-9_]{3,}',s)
class Index:
 def __init__(self):
  self.rows=json.loads((ROOT/'indice.json').read_text(encoding='utf8')); self.counts=[collections.Counter(tokens(r['text']+' '+r['topic'])) for r in self.rows]; self.df=collections.Counter(w for c in self.counts for w in c)
 def search(self,q,topic='Todos',k=3):
  words=set(tokens(q)); scored=[]
  if words & {"posicionamiento", "relativo", "puntero"}: words.update({"seek", "tell", "offset", "tamreg"})
  for i,c in enumerate(self.counts):
   if topic!='Todos' and self.rows[i]['topic']!=topic: continue
   score=sum(math.log(1+len(self.rows)/(1+self.df[w]))*c[w]/(c[w]+1) for w in words if c[w]);
   if score: scored.append((score,i))
  return [self.rows[i] for _,i in sorted(scored,reverse=True)[:k]]
def revisar(code,rules):
 try: tree=ast.parse(code)
 except SyntaxError as e: return [f'Línea {e.lineno}: {e.msg}']
 allowed={id(x) for n in ast.walk(tree) if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Mult) for x in (n.left,n.right) if isinstance(x,ast.List) and len(x.elts)==1 and not isinstance(x.elts[0],ast.List)}
 out=[]
 for fn in (n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))):
  def returns(node):
   if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda)): return 0
   return int(isinstance(node,ast.Return))+sum(returns(c) for c in ast.iter_child_nodes(node))
  if rules.get("Una única instrucción return") and sum(returns(n) for n in fn.body)>1: out.append(f"Línea {fn.lineno}: usar una única instrucción return por función")
 for n in ast.walk(tree):
  key=None
  if isinstance(n,ast.List) and id(n) not in allowed: key='Listas dinámicas'
  elif isinstance(n,(ast.Tuple,ast.Dict,ast.Set)): key='Tuplas, diccionarios y conjuntos'
  elif isinstance(n,(ast.Break,ast.Continue)): key='break y continue'
  elif isinstance(n,ast.While) and isinstance(n.test,ast.Constant) and bool(n.test.value): key='while True'
  elif isinstance(n,(ast.ListComp,ast.DictComp,ast.SetComp,ast.GeneratorExp)): key='Comprensiones'
  elif isinstance(n,ast.Slice): key='Slicing'
  elif isinstance(n,ast.Match): key='match/case'
  elif isinstance(n,ast.Return) and isinstance(n.value,ast.Tuple): key='Retorno múltiple'
  elif isinstance(n,(ast.Import,ast.ImportFrom)) and ('numpy' in ast.unparse(n)): key='NumPy'
  elif isinstance(n,ast.Call):
   name=getattr(n.func,'attr',getattr(n.func,'id',''))
   if name in {'append','pop','extend','insert','remove','clear','shuffle','list'}: key='Listas dinámicas'
   elif name in {'tuple','dict','set'}: key='Tuplas, diccionarios y conjuntos'
  if key and rules.get(key): out.append(f'Línea {n.lineno}: {key} no permitido')
 return list(dict.fromkeys(out))
def validar(text,rules):
 blocks=re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```',text,re.S|re.I)
 if text.count('```')!=2*len(blocks): return ['Bloque incompleto o no reconocido']
 return [e for b in blocks for e in revisar(b,rules)]
_slot=threading.BoundedSemaphore(1)

def generate(model,messages,status,large=False):
 status("Esperando turno de procesamiento…")
 if not _slot.acquire(timeout=120): raise RuntimeError("Servidor ocupado. Intentá nuevamente.")
 try: return _cloud_generate(model,messages,status,large) if os.getenv("AYED_BACKEND")=="groq" else _generate(model,messages,status,large)
 finally: _slot.release()

def _generate(model,messages,status,large=False):
 parts=[]
 with requests.post(URL+'/chat',json={'model':model,'messages':messages,'stream':True,'keep_alive':'5m','options':{'temperature':0.15,'num_ctx':16384 if large else 4096,'num_predict':8192 if large else 1500}},stream=True,timeout=(10,300)) as r:
  r.raise_for_status(); done=False
  for line in r.iter_lines():
   if not line: continue
   d=json.loads(line)
   if d.get('error'): raise ValueError(d['error'])
   parts.append(d.get('message',{}).get('content','')); status(f'Generando… {sum(map(len,parts))} caracteres')
   if d.get('done'): done=True; break
  if not done: raise ValueError('Respuesta incompleta')
 return ''.join(parts)


def _cloud_generate(model,messages,status,large=False):
 key=os.getenv('GROQ_API_KEY','')
 if not key: raise RuntimeError('Falta configurar GROQ_API_KEY en Secrets.')
 status('Consultando servicio externo…')
 try:
  r=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':'Bearer '+key},json={'model':model,'messages':messages,'temperature':0.15,'max_completion_tokens':12000 if large else 4096, **({'reasoning_effort':'low'} if model.startswith('openai/gpt-oss-') else {})},timeout=(10,120))
 except requests.RequestException: raise RuntimeError('Servicio externo no disponible.') from None
 if r.status_code==429: raise RuntimeError('Cuota temporal agotada. Intentá más tarde.')
 if not r.ok: raise RuntimeError(f'Servicio externo: HTTP {r.status_code}. Revisá clave y modelo.')
 choice=r.json()['choices'][0]
 if choice.get('finish_reason')=='length': raise RuntimeError('Respuesta truncada por límite de tokens; probá una consulta más breve.')
 return choice['message'].get('content') or ''
