"""Generación de diagramas estructurados SVG desde un árbol JSON; nunca ejecuta código generado."""
import json, html, textwrap, ast
from motor import generate, revisar

def parse(raw):
 raw=raw.strip(); raw=raw.removeprefix('```json').removesuffix('```').strip()
 d=json.loads(raw)
 if not isinstance(d,dict) or not isinstance(d.get('modulos'),list) or not d['modulos']: raise ValueError('Faltan módulos')
 if len(d['modulos'])>30: raise ValueError('Demasiados módulos')
 count=0
 def check(nodes,depth=0):
  nonlocal count
  if depth>10 or not isinstance(nodes,list): raise ValueError('Estructura inválida')
  for n in nodes:
   count+=1
   if count>500 or not isinstance(n,dict) or n.get('tipo') not in ('accion','si','mientras','para') or not isinstance(n.get('texto'),str) or not n['texto'].strip() or len(n['texto'])>500: raise ValueError('Bloque inválido')
   if n['tipo']=='si': check(n['si'],depth+1); check(n['no'],depth+1)
   elif n['tipo'] in ('mientras','para'): check(n['cuerpo'],depth+1)
 for m in d['modulos']:
  if not isinstance(m.get('nombre'),str): raise ValueError('Nombre inválido')
  check(m['bloques'])
 return d

def svg(mod):
 parts=[]
 def rect(x,y,w,h,fill='white'): parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#173653"/>')
 def lines(t,w): return [s for l in t.splitlines() for s in textwrap.wrap(l,max(8,int((w-16)/8))) or ['']]
 def label(t,x,y,w):
  ls=lines(t,w)
  for i,s in enumerate(ls): parts.append(f'<text x="{x+8}" y="{y+19+i*18}" font-family="monospace" font-size="13" fill="#142b40">{html.escape(s)}</text>')
  return max(34, len(ls)*18+12)
 def seq(ns,x,y,w):
  if not ns: rect(x,y,w,34); label('Sin acción',x,y,w); return 34
  start=y
  for n in ns:
   t=n['tipo']; s=n['texto']; h=max(34,len(lines(s,w))*18+12)
   if t=='accion': rect(x,y,w,h); label(s,x,y,w)
   elif t=='si':
    rect(x,y,w,h+26,'#e5edf5'); label(s,x,y,w); mid=w//2
    parts.append(f'<path d="M{x} {y+h} L{x+mid} {y+h+26} L{x+w} {y+h}" fill="none" stroke="#173653"/>'); label('V',x,y+h,mid); label('F',x+mid+mid//2,y+h,mid//2)
    a=seq(n['si'],x,y+h+26,mid); b=seq(n['no'],x+mid,y+h+26,w-mid); mx=max(a,b)
    if a<mx: rect(x,y+h+26+a,mid,mx-a)
    if b<mx: rect(x+mid,y+h+26+b,w-mid,mx-b)
    h+=26+mx
   else:
    s=('MIENTRAS ' if t=='mientras' else 'PARA ')+s; h=max(34,len(lines(s,w))*18+12); rect(x,y,w,h,'#e5edf5'); label(s,x,y,w)
    a=seq(n['cuerpo'],x+22,y+h,w-22); rect(x,y+h,22,a,'#e5edf5'); h+=a
   y+=h
  return y-start
 # Wide canvas scales with decision depth to avoid cramped nested branches.
 def depth(ns): return max([0]+[1+max(depth(n['si']),depth(n['no'])) if n['tipo']=='si' else depth(n['cuerpo']) if n['tipo'] in ('para','mientras') else 0 for n in ns])
 w=max(960,min(12000,260*2**depth(mod['bloques']))); title=mod['nombre']; rect(1,1,w,40,'#e5edf5'); label(title,1,1,w); h=seq(mod['bloques'],1,41,w)
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+2}" height="{h+43}" viewBox="0 0 {w+2} {h+43}">'+''.join(parts)+'</svg>'

from final_v14 import solve

def render(st,model,rules):
 st.subheader('Final práctico · Diagramas de Chapín')
 st.warning('Área docente. No subas exámenes reservados a servicios externos. El texto se envía al backend configurado. Las imágenes incrustadas no se interpretan: transcribí sus campos.')
 file=st.file_uploader('Enunciado (DOCX, PDF o TXT)',type=['docx','pdf','txt'],key='final_file')
 extracted=''
 if file:
  try:
   if file.name.lower().endswith('.docx'):
    from docx import Document
    d=Document(file); extracted='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows)
    if d.inline_shapes: st.warning('El DOCX contiene imágenes: completá manualmente los datos que falten.')
   elif file.name.lower().endswith('.pdf'):
    from pypdf import PdfReader
    extracted='\n'.join(p.extract_text() or '' for p in PdfReader(file).pages)
   else: extracted=file.getvalue().decode('utf-8')
  except Exception: st.error('No se pudo extraer el texto. Pegalo manualmente.')
 statement=st.text_area('Enunciado completo y campos de registros (revisar antes de enviar)',value=extracted,height=300,key='final_text_'+(file.name if file else 'manual'))
 import modular,hashlib
 fingerprint=hashlib.sha256(statement.encode()).hexdigest()
 if st.session_state.get('v15_hash')!=fingerprint:
  st.session_state.pop('v154_editor',None)
  st.session_state.pop('v155_decl',None)
  st.session_state.pop('v155_raw',None)
  st.session_state.update(v15_hash=fingerprint,v15_plan=None,v15_draft=None,v15_codes={},final_result=None)
 status=st.empty()
 st.caption('Motor modular V15.5 · revisión docente del plan y declarativa')
 if st.button('1. Analizar examen y preparar plan'):
  try:
   raw=modular.plan(model,statement,status.caption)
   st.session_state.v15_draft=json.dumps(raw,ensure_ascii=False,indent=2)
   st.session_state.pop('v154_editor',None)
  except Exception as e: st.error(str(e))
 if st.session_state.get('v15_draft') is None and st.button('Crear plan manual sin consultar Groq'):
  st.session_state.v15_draft=json.dumps({'modulos':[{'firma':'principal()','tarea':'Programa principal y menú'}],'supuestos':''},ensure_ascii=False,indent=2)
  st.session_state.pop('v154_editor',None)
 if st.session_state.get('v15_draft') is not None:
  st.caption('Revisá nombres, parámetros y tareas. Cada opción y auxiliar necesario debe estar representado.')
  edited=st.text_area('Plan editable (JSON)',value=st.session_state.v15_draft,height=350,key='v154_editor')
  try:
   candidate=modular.check_plan(json.loads(edited))
   st.success('Estructura del plan válida. Revisá la cobertura del enunciado.')
   if st.button('Aceptar plan revisado'):
    old=st.session_state.v15_plan
    if old is None or old['modulos']!=candidate['modulos'] or old.get('supuestos')!=candidate.get('supuestos'):
     candidate['declarativa']=''; st.session_state.v15_plan=candidate
     st.session_state.pop('v155_decl',None); st.session_state.pop('v155_raw',None)
     st.session_state.v15_codes={}; st.session_state.final_result=None
    st.session_state.v15_draft=edited
    st.rerun()
  except (ValueError,modular.Invalid) as e: st.warning(str(e))
 p=st.session_state.v15_plan
 if p:
  st.download_button('Guardar plan JSON',json.dumps(p,ensure_ascii=False,indent=2),'plan.json')
  if st.button('2. Generar declarativa y registros'):
   try:
    raw=modular.declarative_raw(model,statement,status.caption)
    st.session_state.v155_raw=raw
    value=raw.get('declarativa') if isinstance(raw,dict) else raw
    if isinstance(value,list) and all(isinstance(x,str) for x in value): value='\n'.join(value)
    st.session_state.v155_decl=value if isinstance(value,str) else ''
   except Exception as e: st.error(str(e))
  if 'v155_raw' in st.session_state:
   with st.expander('Respuesta original de Groq'): st.json(st.session_state.v155_raw)
  edited_decl=st.text_area('Declarativa editable (Python)',value=p.get('declarativa',''),height=300,key='v155_decl')
  if edited_decl.strip():
   try:
    candidate=modular.check_declarative(edited_decl,p)
    st.success('Declarativa válida estructuralmente. Revisá campos y tipos.')
    if st.button('Aceptar declarativa revisada'):
     if candidate['declarativa']!=p.get('declarativa'):
      st.session_state.v15_plan=candidate; st.session_state.v15_codes={}; st.session_state.final_result=None
     st.rerun()
   except modular.Invalid as e: st.error(str(e))
 if p and p.get('declarativa'):
  st.code(p['declarativa'],language='python')
  codes=st.session_state.v15_codes
  st.progress(len(codes)/len(p['modulos']))
  st.caption(f'{len(codes)} de {len(p["modulos"])} módulos resueltos. Avances conservados en esta sesión.')
  pending=[m['firma'] for m in p['modulos'] if m['firma'] not in codes]
  selected=st.selectbox('3. Módulo a resolver o regenerar',[m['firma'] for m in p['modulos']],index=next((i for i,m in enumerate(p['modulos']) if m['firma'] in pending),0))
  m=next(m for m in p['modulos'] if m['firma']==selected)
  st.write(m['tarea'])
  if st.button('Resolver módulo seleccionado'):
   try:
    error=''
    for attempt in range(2):
     try:
      codes[selected]=modular.module(model,statement,p,m,status.caption,error); st.session_state.final_result=None; st.rerun()
     except modular.Invalid as e:
      error=str(e)
      if 'HTTP' in error or 'truncada' in error or 'extenso' in error: raise
    st.error(error)
   except Exception as e: st.error(str(e))
  if selected in codes: st.code(codes[selected],language='python')
  st.download_button('Guardar avance JSON',json.dumps({'hash':fingerprint,'plan':p,'codes':codes},ensure_ascii=False,indent=2),'avance.json')
  if len(codes)==len(p['modulos']) and st.button('4. Generar pruebas y rúbrica'):
   try:
    p.update(modular.assessment(model,statement,p,status.caption)); st.success('Pruebas y rúbrica generadas')
   except Exception as e: st.error(str(e))
  if len(codes)==len(p['modulos']) and st.button('5. Validar y unificar solucionario'):
   try: st.session_state.final_result=modular.assemble(p,codes)
   except Exception as e: st.error(str(e))
 d=st.session_state.get('final_result')
 if d:
  st.caption('Control estático superado. No garantiza corrección lógica; revisión docente obligatoria. No se ejecutó código.')
  st.code(d['codigo'],language='python')
  st.write('Rúbrica propuesta'); st.write(d.get('rubrica',''))
  st.write(d.get('supuestos','')); st.code(d.get('declarativa',''),language='python')
  for e in revisar(d.get('declarativa',''),rules): st.warning(e)
  import io,zipfile
  buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('solucion.py',d['codigo'])
   z.writestr('solucion.json',json.dumps(d,ensure_ascii=False,indent=2))
   for i,m in enumerate(d['modulos']):
    s=svg(m); z.writestr(f'{i+1:02d}.svg',s)
    with st.expander(m['nombre'],expanded=i==0):
     st.image(s); st.download_button('Descargar SVG',s,f'chapin_{i+1}.svg',mime='image/svg+xml',key=f'chapin_{i}')
  st.write('Casos de prueba propuestos'); st.write(d.get('pruebas','')); st.download_button('Descargar solucionario y diagramas ZIP',buf.getvalue(),'solucion_chapin.zip')
