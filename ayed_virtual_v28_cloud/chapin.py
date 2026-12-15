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
   if count>500 or not isinstance(n,dict) or n.get('tipo') not in ('accion','si','mientras','para','grupo') or not isinstance(n.get('texto'),str) or not n['texto'].strip() or len(n['texto'])>500: raise ValueError('Bloque inválido')
   if n['tipo']=='si': check(n['si'],depth+1); check(n['no'],depth+1)
   elif n['tipo'] in ('mientras','para','grupo'): check(n['cuerpo'],depth+1)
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
    rect(x,y,w,h+26,'#e5edf5'); label(s,x,y,w); mid=int(w*0.72) if len(n['si'])>len(n['no']) else int(w*0.28) if len(n['no'])>len(n['si']) else w//2
    mid=max(80,min(w-80,mid)) if w>=160 else w//2
    parts.append(f'<path d="M{x} {y+h} L{x+mid} {y+h+26} L{x+w} {y+h}" fill="none" stroke="#173653"/>'); label('V',x,y+h,mid); label('F',x+mid,y+h,w-mid)
    a=seq(n['si'],x,y+h+26,mid); b=seq(n['no'],x+mid,y+h+26,w-mid); mx=max(a,b)
    if a<mx: rect(x,y+h+26+a,mid,mx-a)
    if b<mx: rect(x+mid,y+h+26+b,w-mid,mx-b)
    h+=26+mx
   else:
    s=('MIENTRAS ' if t=='mientras' else 'PARA ' if t=='para' else '')+s; h=max(34,len(lines(s,w))*18+12); rect(x,y,w,h,'#e5edf5'); label(s,x,y,w)
    a=seq(n['cuerpo'],x+22,y+h,w-22); rect(x,y+h,22,a,'#e5edf5'); h+=a
   y+=h
  return y-start
 # Wide canvas scales with decision depth to avoid cramped nested branches.
 def depth(ns): return max([0]+[1+max(depth(n['si']),depth(n['no'])) if n['tipo']=='si' else depth(n['cuerpo']) if n['tipo'] in ('para','mientras','grupo') else 0 for n in ns])
 w=max(960,min(12000,260*(depth(mod['bloques'])+1))); title=mod['nombre']; rect(1,1,w,40,'#e5edf5'); label(title,1,1,w); h=seq(mod['bloques'],1,41,w)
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
 import modular,hashlib,memoria
 with st.expander("Memoria pedagógica docente"):
  if st.button("Incorporar referencias de la V22"):
   memoria.restore(json.loads((memoria.Path(__file__).parent/"biblioteca_v22.json").read_text(encoding="utf8"))); st.rerun()
  if st.button("Incorporar biblioteca revisada V27"):
   memoria.restore(json.loads((memoria.Path(__file__).parent/"biblioteca_v27.json").read_text(encoding="utf8"))); st.rerun()
  items=memoria.entries()
  st.caption(f"{len(items)} antecedentes. Almacenamiento local; en cloud puede perderse. Exportar respaldo.")
  st.download_button("Exportar biblioteca docente",json.dumps(items,ensure_ascii=False,indent=2),"biblioteca_docente.json")
  lib=st.file_uploader("Importar biblioteca revisada",type=["json"],key="v23_lib")
  if lib and st.button("Confirmar importación docente"):
   try: memoria.restore(json.loads(lib.getvalue())); st.rerun()
   except Exception as e: st.error(str(e))
  for item in items: st.caption(item["firma"]+" · "+item["estado"])
  st.download_button("Exportar historial de intentos",json.dumps(memoria.history(),ensure_ascii=False,indent=2),"intentos.json")
 fingerprint=hashlib.sha256(statement.encode()).hexdigest()
 if st.session_state.get('v15_hash')!=fingerprint:
  st.session_state.pop('v154_editor',None)
  st.session_state.pop('v155_decl',None)
  st.session_state.pop('v155_raw',None)
  st.session_state.update(v15_hash=fingerprint,v15_plan=None,v15_draft=None,v15_codes={},final_result=None)
 status=st.empty()
 if st.button('Vincular referencias V22 a ESTE examen (solo si es el mismo)'):
  for e in memoria.entries():
   if e['estado']=='referencia V22': memoria.save(dict(e,hash=fingerprint,estado='referencia vinculada'))
  st.success('Referencias vinculadas; se adaptarán y validarán antes de reutilizar.')
 import os
 if os.getenv('AYED_BACKEND')=='groq':
  choices=list(dict.fromkeys([model,'openai/gpt-oss-20b','openai/gpt-oss-120b','qwen/qwen3.8-27b']))
  model=st.selectbox('Modelo para final práctico',choices)
 st.caption('Una consulta por clic; corrección bajo demanda. Patrón local cuando coincide el contrato.')
 backup=st.file_uploader('Restaurar avance JSON (mismo enunciado)',type=['json'],key='v16_backup')
 if backup and st.button('Restaurar avance'):
  try:
   b=json.loads(backup.getvalue()); assert b['hash']==fingerprint, 'El enunciado no coincide'
   plan=modular.check_plan(b['plan']); plan=modular.check_declarative(plan['declarativa'],plan)
   restored={}
   for m in plan['modulos']:
    if m['firma'] in b['codes'] and not m.get('externo'): restored[m['firma']]=modular.check_module(b['codes'][m['firma']],plan,m)
   memoria.restore(b.get('memoria',[]))
   st.session_state['v24_restored_draft']=(b.get('modulo_actual'),b.get('borrador',''))
   st.session_state.update(v15_plan=plan,v15_draft=json.dumps(plan,ensure_ascii=False,indent=2),v15_codes=restored,final_result=None)
   for k in ('v154_editor','v155_decl','v155_raw'): st.session_state.pop(k,None)
   st.rerun()
  except Exception as e: st.error(str(e))
 st.caption('Motor híbrido V26.0 piloto · contrato estático y revisión docente de cada módulo')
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
  st.caption('Para procedimientos provistos por el enunciado agregá externo: true en el JSON. Revisá nombres, parámetros y tareas. Cada opción y auxiliar necesario debe estar representado.')
  edited=st.text_area('Plan editable (JSON)',value=st.session_state.v15_draft,height=350,key='v154_editor')
  try:
   candidate=modular.check_plan(json.loads(edited))
   st.success('Estructura del plan válida. Revisá la cobertura del enunciado.')
   if st.button('Aceptar plan revisado'):
    old=st.session_state.v15_plan
    if old is None or old['modulos']!=candidate['modulos'] or old.get('supuestos')!=candidate.get('supuestos'):
     candidate['declarativa']=old.get('declarativa','') if old else ''; st.session_state.v15_plan=candidate
     retained={}
     for mod in candidate['modulos']:
      if mod['firma'] in st.session_state.v15_codes and not mod.get('externo'):
       try: retained[mod['firma']]=modular.check_module(st.session_state.v15_codes[mod['firma']],candidate,mod)
       except modular.Invalid: pass
     st.session_state.v15_codes=retained; st.session_state.final_result=None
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
      st.session_state.v15_plan=candidate; retained={}
      for mod in candidate["modulos"]:
       if mod["firma"] in st.session_state.v15_codes and not mod.get("externo"):
        try: retained[mod["firma"]]=modular.check_module(st.session_state.v15_codes[mod["firma"]],candidate,mod)
        except Exception: pass
      st.session_state.v15_codes=retained; st.session_state.final_result=None
     st.rerun()
   except modular.Invalid as e: st.error(str(e))
 if p and p.get('declarativa'):
  st.code(p['declarativa'],language='python')
  from contrato import contract
  with st.expander('Contrato de programación aprobado'): st.write(contract(p))
  st.warning('pickle no garantiza registros de longitud fija. No ejecutar sobre datos reales sin verificar formato. Los casos generados son descriptivos.')
  codes=st.session_state.v15_codes
  required=[m for m in p['modulos'] if not m.get('externo')]
  for m in p['modulos']:
   if m.get('externo'): st.info('Externo (no se genera): '+m['firma'])
  st.progress(len(codes)/len(required))
  st.caption(f'{len(codes)} de {len(required)} módulos aprobados en esta sesión.')
  pending=[m['firma'] for m in required if m['firma'] not in codes]
  selected=st.selectbox('3. Módulo a resolver o regenerar',[m['firma'] for m in required],index=next((i for i,m in enumerate(required) if m['firma'] in pending),0))
  m=next(m for m in required if m['firma']==selected)
  st.write(m['tarea'])
  key='v16_module_'+fingerprint+'_'+hashlib.sha256((json.dumps({k:v for k,v in p.items() if k not in ('pruebas','rubrica')},sort_keys=True)+selected).encode()).hexdigest()
  if st.button('Resolver módulo seleccionado'):
   try:
    raw=modular.generate_checked(model,statement,p,m,status.caption,codes)
    st.session_state[key+'_raw']=raw
    value=raw.get('codigo') if isinstance(raw,dict) else raw
    st.session_state[key]='\n'.join(value) if isinstance(value,list) and all(isinstance(x,str) for x in value) else value if isinstance(value,str) else ''
   except Exception as e: st.error(str(e))
  if key+'_raw' in st.session_state:
   st.caption('Origen: '+str(st.session_state[key+'_raw'].get('origen','modelo') if isinstance(st.session_state[key+'_raw'],dict) else 'modelo'))
   with st.expander('Respuesta original del modelo'): st.json(st.session_state[key+'_raw'])
  if st.session_state.get('v24_restored_draft', (None,''))[0]==selected:
   st.session_state[key]=st.session_state.pop('v24_restored_draft')[1]
  if key+'_next' in st.session_state: st.session_state[key]=st.session_state.pop(key+'_next')
  edited=st.text_area('Algoritmo editable (Python)',value=codes.get(selected,''),height=350,key=key)
  error=''
  if edited.strip():
   try:
    candidate=modular.check_module(edited,p,m)
    st.success('Controles estáticos y heurísticos superados; revisar lógica y datos.')
    from final_v14 import blocks
    diagram=svg(dict(nombre=selected,bloques=blocks(ast.parse(candidate).body[0].body)))
    import streamlit.components.v1 as components
    components.html('<div style="overflow:auto;height:560px;background:white">'+diagram+'</div>',height=580,scrolling=True)
    st.download_button("Descargar diagrama SVG a tamaño original",diagram,"modulo.svg",mime="image/svg+xml")
    if st.button('Aceptar módulo revisado'):
     original=st.session_state.get(key+'_raw',{})
     original=original.get('codigo','') if isinstance(original,dict) else str(original)
     memoria.save(dict(firma=selected,tarea=m['tarea'],codigo=candidate,original=original,errores=st.session_state.get(key+'_error',''),hash=fingerprint,declarativa=p['declarativa'],estado='docente'))
     codes[selected]=candidate; st.session_state.final_result=None; st.rerun()
   except Exception as e: error=str(e); st.session_state[key+"_error"]=error; st.error(error)
  if edited.strip() and st.button('Solicitar corrección del módulo'):
   try:
    from mejora24 import correct
    raw=correct(model,statement,p,m,status.caption,edited,error or "Revisión docente: revisar lógica, datos y contratos",codes)
    value=raw.get('codigo') if isinstance(raw,dict) else raw
    st.session_state[key+'_raw']=raw
    st.session_state[key+'_next']='\n'.join(value) if isinstance(value,list) and all(isinstance(x,str) for x in value) else value if isinstance(value,str) else ''
    st.rerun()
   except Exception as e: st.error(str(e))
  st.download_button('Guardar avance JSON',json.dumps({'hash':fingerprint,'plan':p,'codes':codes,'memoria':memoria.entries(),'intentos':memoria.history(),'borrador':edited,'modulo_actual':selected},ensure_ascii=False,indent=2),'avance.json')
  if len(codes)==len(required) and st.button('4. Generar pruebas y rúbrica'):
   try:
    p.update(modular.assessment(model,statement,p,status.caption)); st.success('Casos descriptivos y rúbrica generados (no ejecutados)')
   except Exception as e: st.error(str(e))
  if len(codes)==len(required) and st.button('5. Validar y unificar solucionario'):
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
  import streamlit.components.v1 as components
  buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('solucion.py',d['codigo'])
   z.writestr('solucion.json',json.dumps(d,ensure_ascii=False,indent=2))
   for i,m in enumerate(d['modulos']):
    s=svg(m); z.writestr(f'{i+1:02d}.svg',s)
    with st.expander(m['nombre'],expanded=i==0):
     components.html('<div style="overflow:auto;height:560px;background:white">'+s+'</div>',height=580,scrolling=True); st.download_button('Descargar SVG',s,f'chapin_{i+1}.svg',mime='image/svg+xml',key=f'chapin_{i}')
  st.write('Casos de prueba propuestos'); st.write(d.get('pruebas','')); st.download_button('Descargar solucionario y diagramas ZIP',buf.getvalue(),'solucion_chapin.zip')
