import io, sqlite3, statistics as s, math, zipfile, secrets, json, os
from pathlib import Path
import gestion as g
import investigacion as inv
from motor import ROOT, URL, requests

def reset(name,password):
 if len(password)<10: raise ValueError('Mínimo 10 caracteres')
 salt=secrets.token_hex(16)
 with g.connect() as c:
  if c.execute("UPDATE usuarios SET salt=?,clave=? WHERE nombre=? AND rol='estudiante'",(salt,g.digest(password,salt),name)).rowcount!=1: raise ValueError('Estudiante inexistente')

def summary(values):
 return {'n':len(values),'media':s.mean(values) if values else None,'desviación estándar':s.stdev(values) if len(values)>1 else None}

def compare(rows,assignments):
 groups={k:[r[4] for r in inv.pairs(rows) if assignments.get(r[0])==k] for k in ('Experimental','Control')}
 a,b=groups.values(); result={k:summary(v) for k,v in groups.items()}
 if len(a)>1 and len(b)>1:
  pooled=math.sqrt(((len(a)-1)*s.variance(a)+(len(b)-1)*s.variance(b))/(len(a)+len(b)-2))
  result['Diferencia de cambios (pp)']=s.mean(a)-s.mean(b)
  result['Cohen d']= (s.mean(a)-s.mean(b))/pooled if pooled else None
  if s.variance(a)+s.variance(b)>0:
   from scipy.stats import ttest_ind
   result['p Welch bilateral']=float(ttest_ind(a,b,equal_var=False).pvalue)
 return result

def backup():
 import tempfile
 out=io.BytesIO()
 with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for p in ROOT.glob('*.db'):
   dest=Path(tmp)/p.name
   with sqlite3.connect(p) as src, sqlite3.connect(dest) as dst: src.backup(dst)
   z.write(dest,p.name)
  for p in [ROOT/'reglas.json',ROOT/'banco_v9.json',inv.DB.with_suffix('.key'),ROOT/'indice.json',* (ROOT/'material').glob('*.pdf')]:
   if p.exists(): z.write(p,str(p.relative_to(ROOT)))
 return out.getvalue()

def render(st):
 st.subheader('Administración V8')
 with g.connect() as c: users=[r[0] for r in c.execute("SELECT nombre FROM usuarios WHERE rol='estudiante' ORDER BY nombre")]
 if users:
  with st.form('reset8'):
   name=st.selectbox('Estudiante',users); pw=st.text_input('Nueva contraseña temporal',type='password')
   if st.form_submit_button('Restablecer contraseña'):
    try: reset(name,pw); st.success('Contraseña actualizada. Las sesiones abiertas no se revocan automáticamente.')
    except ValueError as e: st.error(str(e))
  with inv.connect() as c:
   c.execute('CREATE TABLE IF NOT EXISTS grupos_v8(codigo TEXT PRIMARY KEY, grupo TEXT NOT NULL)')
   assignments=dict(c.execute('SELECT codigo,grupo FROM grupos_v8'))
  with st.form('assign8'):
   name=st.selectbox('Participante',users); arm=st.selectbox('Grupo',['Experimental','Control'])
   if st.form_submit_button('Asignar grupo'):
    code=inv.code(name)
    with inv.connect() as c:
     if c.execute('SELECT 1 FROM pruebas WHERE codigo=?',(code,)).fetchone(): st.error('No se permite asignar después de iniciar evaluaciones.')
     else: c.execute('INSERT OR REPLACE INTO grupos_v8 VALUES(?,?)',(code,arm)); st.success('Asignado'); st.rerun()
  with inv.connect() as c: rows=c.execute('SELECT * FROM pruebas').fetchall()
  result=compare(rows,assignments); st.write(result)
  st.caption('Análisis exploratorio de cambios en pares completos. Welch supone independencia entre grupos; asignación manual no implica aleatorización.')
  st.download_button('Informe descriptivo JSON',json.dumps(result,ensure_ascii=False,indent=2),'informe_v8.json')
 st.warning('La copia contiene datos personales y clave de seudonimización. Guardala cifrada. Para una copia coherente entre bases, suspendé el uso durante la descarga.')
 if st.button('Preparar copia de seguridad'): st.session_state.backup8=backup()
 if 'backup8' in st.session_state: st.download_button('Descargar copia privada',st.session_state.backup8,'respaldo_ayed.zip')
