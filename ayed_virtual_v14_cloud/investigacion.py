"""Instrumentos piloto, separados de las notas oficiales."""
import sqlite3, hashlib, hmac, secrets, io
from pathlib import Path
from openpyxl import Workbook
DB=Path(__file__).parent/'investigacion_v7.db'
QUESTIONS=[('¿Qué estructura selecciona una alternativa según una condición?', ['if','while','def'],0),('¿Cuál es el último índice de V=[0]*10?', ['10','9','11'],1),('¿Qué operación obtiene la posición actual de un archivo?', ['seek','dump','tell'],2),('¿Qué función de pickle escribe un objeto?', ['dump','load','tell'],0),('¿Qué enfoque descompone un problema en subproblemas?', ['Top-Down','Acceso directo','Burbujeo'],0),('¿Qué estructura repite mientras una condición es verdadera?', ['if','while','def'],1),('¿Cuántos elementos tiene una matriz de 3 por 4?', ['7','12','16'],1),('¿Qué instrucción cambia la posición del archivo?', ['tell','load','seek'],2)]
FINAL=[('¿Qué instrucción permite elegir entre dos caminos?', ['def','if','while'],1),('En A=[0]*6, ¿cuál es el último índice?', ['5','6','1'],0),('¿Cómo se consulta el desplazamiento actual de un archivo?', ['load','tell','seek'],1),('¿Qué operación serializa un objeto con pickle?', ['load','seek','dump'],2),('¿Qué estrategia refina un problema en módulos?', ['Burbujeo','Top-Down','Acceso directo'],1),('¿Qué ciclo comprueba una condición antes de cada iteración?', ['while','if','def'],0),('¿Cuántas celdas tiene una matriz de 4 por 5?', ['9','20','16'],1),('¿Qué método permite cambiar el desplazamiento de un archivo?', ['seek','tell','dump'],0)]
SURVEY=['Las explicaciones fueron claras','Las respuestas respetaron las reglas de la cátedra','El asistente me ayudó a comprender los conceptos','El tiempo de respuesta fue aceptable','Volvería a utilizar el asistente']
def connect():
 c=sqlite3.connect(DB,timeout=15); c.execute('CREATE TABLE IF NOT EXISTS pruebas (codigo TEXT, grupo TEXT, fase TEXT, puntos INTEGER, total INTEGER, fecha TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(codigo,fase))'); c.execute('CREATE TABLE IF NOT EXISTS encuesta (codigo TEXT PRIMARY KEY, grupo TEXT, claridad INTEGER, reglas INTEGER, comprension INTEGER, tiempo INTEGER, reutilizacion INTEGER)'); return c

def code(user):
 # Secret stored locally; pseudonymization, not anonymity.
 p=DB.with_suffix('.key')
 try:
  with p.open('xb') as f: f.write(secrets.token_bytes(32))
 except FileExistsError: pass
 return hmac.new(p.read_bytes(),user.encode(),hashlib.sha256).hexdigest()[:24]
def save_test(codigo,grupo,fase,answers):
 questions=FINAL if fase=='Final' else QUESTIONS
 if fase not in ('Inicial','Final') or len(answers)!=len(questions) or any(a not in q[1] for a,q in zip(answers,questions)): raise ValueError('Respuestas incompletas')
 score=sum(a==q[1][q[2]] for a,q in zip(answers,questions))
 with connect() as c:
  if fase=='Final' and not c.execute("SELECT 1 FROM pruebas WHERE codigo=? AND fase='Inicial'",(codigo,)).fetchone(): raise ValueError('Primero completá la evaluación inicial')
  c.execute('INSERT INTO pruebas(codigo,grupo,fase,puntos,total) VALUES(?,?,?,?,?)',(codigo,grupo,fase,score,len(questions)))
 return score

def pairs(rows):
 d={}
 for codigo,grupo,fase,puntos,total,*_ in rows:
  d.setdefault(codigo,{})[fase]=(grupo,100*puntos/total)
 return [(k,v['Inicial'][0],v['Inicial'][1],v['Final'][1],v['Final'][1]-v['Inicial'][1]) for k,v in d.items() if 'Inicial' in v and 'Final' in v]
def excel(rows,surveys):
 wb=Workbook(); ws=wb.active; ws.title='Evaluaciones'; ws.append(['Código','Comisión','Fase','Aciertos','Total','Fecha UTC'])
 for r in rows: ws.append(r)
 ws=wb.create_sheet('Pares'); ws.append(['Código','Comisión inicial','Inicial %','Final %','Cambio pp'])
 for r in pairs(rows): ws.append(r)
 ws=wb.create_sheet('Encuestas'); ws.append(['Código','Comisión']+SURVEY)
 for r in surveys: ws.append(r)
 for ws in wb:
  ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
  for cell in ws[1]: cell.font=__import__('openpyxl').styles.Font(bold=True)
  for col in ws.columns:
   for cell in col:
    if isinstance(cell.value,str) and cell.value.startswith(('=','+','-','@')): cell.data_type='s'
   ws.column_dimensions[col[0].column_letter].width=26
 b=io.BytesIO(); wb.save(b); return b.getvalue()

def render(st,user,teacher,group):
 st.subheader('Investigación educativa · piloto V7')
 st.caption('Instrumentos preliminares, no calificaciones oficiales. Datos seudonimizados, no anónimos.')
 if teacher:
  with connect() as c:
   rows=c.execute('SELECT * FROM pruebas').fetchall(); surveys=c.execute('SELECT * FROM encuesta').fetchall()
  st.metric('Evaluaciones registradas',len(rows)); p=pairs(rows); st.metric('Participantes con ambas evaluaciones',len(p))
  if p:
   a=sum(r[2] for r in p)/len(p); b=sum(r[3] for r in p)/len(p)
   st.metric('Cambio medio (puntos porcentuales)',f'{b-a:+.1f}'); st.bar_chart({'Inicial':a,'Final':b}); st.dataframe([dict(zip(['Código','Comisión','Inicial %','Final %','Cambio pp'],r)) for r in p])
  if surveys: st.write({q:round(sum(r[i+2] for r in surveys)/len(surveys),2) for i,q in enumerate(SURVEY)})
  st.download_button('Exportar investigación XLSX',excel(rows,surveys),'investigacion_v7.xlsx')
  st.info('Comparación descriptiva de pares completos. No demuestra causalidad; considerar práctica, selección y abandono.')
 else:
  k=code(user); consent=st.checkbox('Acepto participar voluntariamente y guardar resultados seudonimizados',key='research_consent')
  if not consent: return
  with connect() as c: done={r[0] for r in c.execute('SELECT fase FROM pruebas WHERE codigo=?',(k,))}
  phase=st.selectbox('Evaluación',['Inicial','Final'],key='research_phase')
  if phase in done: st.info('Evaluación ya registrada.')
  elif phase=='Final' and 'Inicial' not in done: st.info('Completá primero la inicial.')
  else:
   with st.form('research_'+phase):
    answers=[st.radio(q,o,index=None,key=f'research_{phase}_{i}') for i,(q,o,_) in enumerate(FINAL if phase=='Final' else QUESTIONS)]
    if st.form_submit_button('Registrar evaluación'):
     try: save_test(k,group,phase,answers); st.success('Resultado registrado. No se muestran las claves para reducir el efecto de práctica.')
     except (ValueError,sqlite3.IntegrityError) as e: st.warning(str(e))
  with st.form('research_survey'):
   ratings=[st.radio(q,[1,2,3,4,5],index=None,key=f'survey_{i}',horizontal=True) for i,q in enumerate(SURVEY)]
   st.caption('1 = totalmente en desacuerdo; 5 = totalmente de acuerdo')
   if st.form_submit_button('Guardar encuesta'):
    if None in ratings: st.warning('Completá todos los ítems')
    else:
     with connect() as c: c.execute('INSERT OR REPLACE INTO encuesta VALUES(?,?,?,?,?,?,?)',(k,group,*ratings))
     st.success('Encuesta guardada')
