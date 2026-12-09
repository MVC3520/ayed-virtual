import json, os, tempfile, re
from pathlib import Path
from motor import ROOT, tokens
BANK=ROOT/'banco_v9.json'
DEFAULT=[{'tema':'Estructuras de control','nivel':'Inicial','enunciado':'Leer diez enteros y contar los positivos.'},{'tema':'Arreglos y registros','nivel':'Intermedia','enunciado':'Cargar un arreglo fijo de 20 notas y calcular promedio y cantidad superior al promedio.'},{'tema':'Archivos','nivel':'Avanzada','enunciado':'Diseñar una actualización por identificador en un archivo de registros de tamaño fijo verificado.'}]
RUBRIC={'Corrección lógica':40,'Respeto de restricciones':25,'Modularización':20,'Claridad y pruebas':15}
def load():
 return json.loads(BANK.read_text(encoding='utf8')) if BANK.exists() else {'ejercicios':DEFAULT,'rubrica':RUBRIC}
def save(data):
 if sum(data['rubrica'].values())!=100 or any(type(v)!=int or v<0 for v in data['rubrica'].values()): raise ValueError('La rúbrica debe sumar 100 puntos no negativos')
 for x in data['ejercicios']:
  if not all(isinstance(x.get(k),str) and x[k].strip() for k in ('tema','nivel','enunciado')): raise ValueError('Ejercicio incompleto')
 fd,p=tempfile.mkstemp(dir=ROOT); os.close(fd)
 try:
  Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8'); os.replace(p,BANK)
 finally:
  if os.path.exists(p): os.unlink(p)
def adapt(level,attempts):
 if level=='Inicial' or attempts<2: return 'Ofrecé una pista concreta y una pregunta de comprobación.'
 return 'Pedí justificar el algoritmo y probar casos límite antes de ofrecer otra pista.'
def check_refs(answer,hits):
 return all(1<=int(n)<=len(hits) for n in re.findall(r'\[F(\d+)\]',answer))
def add_pdf(name,raw,topic):
 from pypdf import PdfReader
 import io, hashlib
 if len(raw)>20*1024*1024: raise ValueError('Máximo 20 MB')
 name=Path(name).name
 if not name.lower().endswith('.pdf'): raise ValueError('Solo PDF')
 reader=PdfReader(io.BytesIO(raw)); rows=[]
 for i,page in enumerate(reader.pages,1):
  t=' '.join((page.extract_text() or '').split())
  for j in range(0,len(t),900):
   if t[j:j+1000].strip(): rows.append({'file':name,'page':i,'topic':topic,'text':t[j:j+1000]})
 if not rows: raise ValueError('PDF sin texto extraíble; no se aplica OCR')
 target=ROOT/'material'/name
 if target.exists(): raise ValueError('Ya existe un PDF con ese nombre')
 index=ROOT/'indice.json'; old=json.loads(index.read_text(encoding='utf8'))
 target.write_bytes(raw)
 try:
  tmp=index.with_suffix('.tmp'); tmp.write_text(json.dumps(old+rows,ensure_ascii=False),encoding='utf8'); os.replace(tmp,index)
 except Exception:
  target.unlink(); raise
 return len(rows)
def render(st,teacher,topics,clear):
 data=load(); st.subheader('Banco de ejercicios y rúbrica V9')
 for e in data['ejercicios']: st.write(f"{e['tema']} · {e['nivel']}: {e['enunciado']}")
 st.write(data['rubrica'])
 if not teacher:return
 with st.form('bank9'):
  topic=st.selectbox('Tema del ejercicio',topics); level=st.selectbox('Nivel',['Inicial','Intermedia','Avanzada']); prompt=st.text_area('Nuevo enunciado')
  if st.form_submit_button('Agregar ejercicio'):
   try: data['ejercicios'].append({'tema':topic,'nivel':level,'enunciado':prompt}); save(data); st.rerun()
   except ValueError as e: st.error(str(e))
 with st.form('rubric9'):
  weights={k:st.number_input(k,0,100,v) for k,v in data['rubrica'].items()}
  if st.form_submit_button('Guardar rúbrica'):
   try: data['rubrica']=weights; save(data); st.rerun()
   except ValueError as e: st.error(str(e))
 with st.form('pdf9'):
  pdf=st.file_uploader('Agregar PDF textual',type=['pdf']); topic=st.selectbox('Bloque documental',topics,key='pdf_topic9')
  if st.form_submit_button('Indexar PDF') and pdf:
   try: n=add_pdf(pdf.name,pdf.getvalue(),topic); clear(); st.success(f'{n} fragmentos incorporados'); st.rerun()
   except Exception as e: st.error(str(e))
