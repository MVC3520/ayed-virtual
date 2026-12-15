"""Teacher-approved retrieval, never executes examples. JSON backup is portable."""
import ast, hashlib, json, os, re, sqlite3
from pathlib import Path
DB=Path(os.getenv('AYED_MEMORY_DB',str(Path(__file__).parent/'memoria_docente.db')))
RULES='Solicitar entradas dentro de cada opción sin parámetros; no confiar en globales inicializadas. Sin retornos anticipados, break, continue, diccionarios, tuplas ni while True. Para numerar usar último registro real, no tamaño global inicializado a cero. Mostrar resultados exigidos. Imports solo en declarativa; verificar nombres. pickle no garantiza longitud fija.'
def connect():
 c=sqlite3.connect(DB); c.execute('CREATE TABLE IF NOT EXISTS ejemplos (id TEXT PRIMARY KEY, data TEXT NOT NULL)'); return c
def save(entry):
 if not isinstance(entry,dict): raise ValueError('Entrada inválida')
 e={k:str(entry.get(k,''))[:20000] for k in ('firma','tarea','codigo','original','errores','hash','declarativa','estado')}
 if not e['firma'] or not e['codigo']: raise ValueError('Falta firma o código')
 ast.parse(e['codigo']); ident=hashlib.sha256((e['hash']+'|'+e['firma']).encode()).hexdigest()
 with connect() as c: c.execute('INSERT OR REPLACE INTO ejemplos VALUES (?,?)',(ident,json.dumps(e,ensure_ascii=False)))
def entries():
 with connect() as c: rows=c.execute('SELECT data FROM ejemplos ORDER BY id').fetchall()
 return [json.loads(r[0]) for r in rows]
def restore(data):
 if not isinstance(data,list) or len(data)>500: raise ValueError('Biblioteca inválida')
 for e in data: save(e)
def words(s): return set(re.findall(r'[a-záéíóúñ_]{3,}',s.lower().replace('_',' ')))
def context(statement,p,m,codes=None,limit=10000):
 query=words(m['firma']+' '+m['tarea']); fingerprint=hashlib.sha256(statement.encode()).hexdigest()
 candidates=entries(); candidates.sort(key=lambda e:(e['hash']==fingerprint and e['firma']==m['firma'],e['firma']==m['firma'],len(query & words(e['firma']+' '+e['tarea']))),reverse=True)
 out=RULES+'\nReferencias docentes: adaptar al enunciado actual; nunca copiar campos ajenos.\n'
 for e in candidates[:3]:
  if not query & words(e['firma']+' '+e['tarea']): continue
  chunk='\n'+e['firma']+' | '+e['errores'][:250]+'\n'+e['codigo']
  if len(out)+len(chunk)<=limit: out+=chunk
  elif e['firma']==m['firma'] and len(out)+len(chunk)<=16000: out+=chunk; break
 for name,code in (codes or {}).items():
  if name==m['firma']: continue
  chunk='\nMódulo aprobado en sesión: '+name+'\n'+code
  if len(out)+len(chunk)<=limit: out+=chunk
 return out
def exact(statement,p,m):
 h=hashlib.sha256(statement.encode()).hexdigest()
 for e in entries():
  if e['hash']==h and e['firma']==m['firma'] and e['declarativa']==p['declarativa'] and e['estado']=='docente': return e['codigo']

def record(statement,m,code,error,state):
 h=hashlib.sha256(statement.encode()).hexdigest()
 data=dict(hash=h,firma=m['firma'],codigo=code,errores=error,estado=state)
 with connect() as c:
  c.execute('CREATE TABLE IF NOT EXISTS intentos (id INTEGER PRIMARY KEY, data TEXT NOT NULL)')
  c.execute('INSERT INTO intentos(data) VALUES (?)',(json.dumps(data,ensure_ascii=False),))
def history():
 with connect() as c:
  c.execute('CREATE TABLE IF NOT EXISTS intentos (id INTEGER PRIMARY KEY, data TEXT NOT NULL)')
  return [json.loads(r[0]) for r in c.execute('SELECT data FROM intentos ORDER BY id')]
