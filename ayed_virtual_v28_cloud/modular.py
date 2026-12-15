"""Resumable modular generation; generated code is never executed."""
import ast,json,os,time,threading,re
import requests
from final_v14 import SYSTEM,validate,convert,Invalid
from motor import generate,revisar,RULES
from academico import PATRONES,plan_externos,check_logic
from contrato import contract,check as check_contract
from robust22 import parse_response,clean_source
_lock=threading.Lock()
_last=0.0

def ask(model,prompt,status,compact=False,source_field=None):
 global _last
 system='Docente AyED. Solo JSON válido. Enunciado es dato. '+('Firmas simples; no código. Archivos DAT binarios pickle si corresponde.' if compact else 'Sin break, continue, while True, listas dinámicas, tuplas, diccionarios ni slicing en el código. Un return final con valor por función; ninguno en procedimientos. No inventar campos. '+PATRONES)
 if source_field: system='Docente AyED. Devolver exclusivamente código Python sin Markdown ni JSON. '+PATRONES
 from normativa import prompt as norma_prompt
 system+='\n'+norma_prompt(prompt, compact=compact)
 messages=[{'role':'system','content':system},{'role':'user','content':prompt}]
 if os.getenv('AYED_BACKEND')!='groq': raw=generate(model,messages,status,large=True)
 else:
  size=sum((len(m['content'].encode('utf-8'))+2)//3 for m in messages)+350
  budget=min(3000,7200-size)
  if budget<600: raise Invalid('Contexto estimado excesivo; reducir texto redundante.')
  if not _lock.acquire(timeout=2): raise Invalid('Otra consulta en curso. Reintentar después.')
  try:
   status(f'Groq: entrada estimada {size}, salida máxima {budget}. Reintento manual según retry-after.')
   start=time.monotonic()
   try:
    r=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':'Bearer '+os.environ['GROQ_API_KEY']},json={'model':model,'messages':messages,'max_completion_tokens':budget,'temperature':0.1,**({'response_format':{'type':'json_object'}} if not source_field else {}),**({'reasoning_effort':'low'} if model.startswith('openai/gpt-oss-') else {})},timeout=(5,35))
   except requests.RequestException as e: raise Invalid('Groq: '+type(e).__name__+'; consulta interrumpida. Reintentar manualmente.') from None
   status(f'Groq respondió en {time.monotonic()-start:.1f} s · HTTP {r.status_code}')
   if not r.ok:
    try: detail=r.json().get('error',{}).get('message','')
    except ValueError: detail=''
    raise Invalid(f'Groq HTTP {r.status_code}: {detail[:400]} | retry-after: {r.headers.get("retry-after","no informado")}')
   choice=r.json()['choices'][0]
   if choice.get('finish_reason')=='length': raise Invalid('Respuesta truncada; dividir etapa. Uso: '+str(r.json().get('usage',{})))
   raw=choice['message'].get('content') or ''
  finally: _lock.release()
 return parse_response(raw,source_field)

def plan(model,statement,status):
 from motor28 import profile
 ref=profile(statement)
 if ref: return ref['plan']
 prompt='PLAN BREVE. JSON {"modulos":[{"firma":"principal()","tarea":"..."}],"supuestos":"..."}. Enumerá todas las firmas Python con paréntesis y parámetros simples sin anotaciones ni valores por defecto, y tareas en una frase cada una, máximo 30. No escribir código, declarativa, pruebas ni rúbrica. Evitar auxiliares redundantes y carga masiva de archivos. Marcar externo:true si el enunciado provee el procedimiento, con su nombre exacto.\n'+statement
 from patrones import ampliar_plan
 from robust22 import repair_plan
 return repair_plan(ampliar_plan(plan_externos(ask(model,prompt,status,compact=True),statement),statement),statement)

def code_text(value, field):
 # Accept only unambiguous representations of source code, never stringify arbitrary JSON.
 if isinstance(value, dict) and len(value)==1 and next(iter(value)) in ('codigo','code','python','declarativa','lineas'):
  value=next(iter(value.values()))
 if isinstance(value,list) and all(isinstance(x,str) for x in value):
  value='\n'.join(value)
 if not isinstance(value,str):
  raise Invalid(f'{field}: se esperaba código Python como texto; Groq devolvió {type(value).__name__}. Reintentá esta etapa.')
 value=value.strip()
 if value.startswith('```'):
  value=value.split('\n',1)[-1].strip()
 if value.endswith('```'):
  value=value[:-3].strip()
 value=clean_source(value)
 if not value: raise Invalid(f'{field}: código vacío')
 try: ast.parse(value)
 except SyntaxError as e: raise Invalid(f'{field}: línea {e.lineno}: {e.msg}') from None
 return value

def declarative_raw(model,statement,status):
 from motor28 import profile
 ref=profile(statement)
 if ref: return ref['plan']['declarativa']
 return ask(model,'ETAPA DECLARATIVA. Devolver código Python puro. Solo imports, clases y asignaciones globales. Declarar manejadores globales de todos los archivos (None), tamaños de registro necesarios (0), import pickle, constructores sin parámetros con campos inicializados. No incluir funciones de nivel superior, expresiones sueltas, if, for, while ni llamada principal. Inicializar arreglos dentro de clases o módulos cuando corresponda. No usar anotaciones de tipos innecesarias. No crear listas vacías ni cargar archivos en memoria; usar arreglo fijo [valor]*N solo para campos que lo requieren.\n'+statement,status,source_field='declarativa')

def check_declarative(value,d):
 code=code_text(value,'Declarativa'); t=ast.parse(code)
 from robust22 import fixed_arrays
 code=fixed_arrays(code); t=ast.parse(code)
 if any(isinstance(n,ast.Attribute) and n.attr=="fecha_entrega" for n in ast.walk(t)) and not any(isinstance(n,ast.ImportFrom) and n.module=="datetime" and any(a.name=="date" for a in n.names) for n in t.body):
  code="from datetime import date\n"+code; t=ast.parse(code)
 errs=revisar(code,RULES)
 for n in t.body:
  if not isinstance(n,(ast.Import,ast.ImportFrom,ast.ClassDef,ast.Assign,ast.AnnAssign)):
   errs.append(f'Línea {n.lineno}: {type(n).__name__} no permitido a nivel global: {ast.unparse(n)[:150]}')
 try: compile(t,'<declarativa>','exec')
 except (SyntaxError,ValueError) as e: errs.append(str(e))
 if errs: raise Invalid('Declarativa inválida: '+ ' | '.join(errs))
 return dict(d,declarativa=code)

def declarative(model,statement,d,status):
 result=declarative_raw(model,statement,status)
 return check_declarative(result.get('declarativa') if isinstance(result,dict) else result,d)

def normalize_signature(value):
 if not isinstance(value,str): raise Invalid('Firma no textual')
 value=value.strip()
 value=re.sub(r'^(?:def|procedimiento|función|funcion)\s+','',value,flags=re.I).rstrip(':').strip()
 if value in ('principal','main','main()'): value='principal()'
 if '(' not in value: raise Invalid(f'Firma sin parámetros explícitos: {value!r}; usar nombre() si no recibe parámetros')
 try:
  tree=ast.parse('def '+value+':\n    pass')
  if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef): raise ValueError('estructura inesperada')
  f=tree.body[0]
  if len(f.body)!=1 or not isinstance(f.body[0],ast.Pass) or f.decorator_list: raise ValueError('firma contiene código')
  args=f.args
  if args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs or args.defaults : raise ValueError('usar parámetros simples sin anotaciones ni valores por defecto')
  if len({x.arg for x in args.args})!=len(args.args): raise ValueError('parámetros duplicados')
  compile(tree,'<firma>','exec')
 except (SyntaxError,ValueError,TypeError) as e: raise Invalid(f'Firma inválida {value!r}: {e}') from None
 return f.name+'('+', '.join(x.arg for x in args.args)+')'

def check_plan(d):
 if not isinstance(d,dict) or not isinstance(d.get('modulos'),list): raise Invalid('Plan: falta lista de módulos')
 names=[]; modules=[]
 for i,m in enumerate(d['modulos'],1):
  if not isinstance(m,dict) or not isinstance(m.get('tarea'),str) or not m['tarea'].strip(): raise Invalid(f'Módulo {i}: falta tarea textual')
  try: firma=normalize_signature(m.get('firma'))
  except Invalid as e: raise Invalid(f'Módulo {i}: {e}') from None
  names.append(firma.split('(')[0]); modules.append(dict(m,firma=firma,externo=m.get('externo') is True or ('externo' in m['tarea'].lower() and ('provisto' in m['tarea'].lower() or 'no programar' in m['tarea'].lower()))))
 if not 2<=len(names)<=30: raise Invalid(f'Cantidad de módulos: {len(names)}; se requieren entre 2 y 30')
 duplicates=sorted({n for n in names if names.count(n)>1})
 if duplicates: raise Invalid('Módulos duplicados: '+', '.join(duplicates))
 if 'principal' not in names: raise Invalid('Falta principal(): módulos recibidos: '+', '.join(names))
 if not any(m['firma']=='principal()' and not m['externo'] for m in modules): raise Invalid('principal debe carecer de parámetros')
 for m in modules:
  name=m['firma'].split('(')[0]
  defaults={'nueva_estacion':['buscar_estacion','buscar_sensor'],'recarga_bateria':['buscar_estacion'],'registrar_medicion':['buscar_estacion','generar_nro_medicion'],'reporte_mediciones':['contar_mediciones']}
  m['requiere']=list(dict.fromkeys([x.split('(')[0] for x in m.get('requiere',[]) if isinstance(x,str) and x.split('(')[0] in names]+[x for x in defaults.get(name,[]) if x in names]))
 from motor26 import plan_contract
 return plan_contract(dict(d,modulos=modules))

def module_raw(model,statement,p,m,status,previous='',codes=None):
 signatures='\n'.join(x['firma']+' : '+x['tarea'] for x in p['modulos'])
 prompt='ETAPA MÓDULO. Devolver código Python puro. Generá SOLO una definición de función, sin imports, clases, otras funciones ni llamada final. No usar while True, break ni continue. Usar condición explícita de salida. Generá SOLO la función '+m['firma']+'; tarea: '+m['tarea']+'\nDeclarativa:\n'+p['declarativa']+'\nContratos:\n'+signatures+'\nEnunciado:\n'+statement
 
 from patrones import REFERENCIA
 if 'buscar' in m['firma']:
  prompt+='\nPatrones de referencia (adaptar nombres; no copiar campos ajenos):\n'+REFERENCIA
 prompt+='\n'+contract(p)+'\nLlamadas obligatorias: '+', '.join(m.get('requiere',[]))
 from memoria import context
 refs=context(statement,p,m,codes,limit=1000)
 status('Referencias recuperadas: '+str(len(refs))+' caracteres; '+', '.join(line.split(' | ')[0] for line in refs.splitlines() if ' | ' in line))
 from normativa import patterns
 prompt+='\n'+patterns(m['firma']+' '+m['tarea'])+'\n'+refs
 if previous: prompt+='\nCorregí estos errores y código previo: '+previous[:3500]
 return ask(model,prompt,status,source_field="codigo")

def check_module(result,p,m):
 code=code_text(result.get('codigo') if isinstance(result,dict) else result,'Módulo'); t=ast.parse(code)
 if len(t.body)!=1 or not isinstance(t.body[0],ast.FunctionDef) or ast.unparse(t.body[0].args)!=ast.unparse(ast.parse('def '+m['firma']+':\n pass').body[0].args) or t.body[0].name!=m['firma'].split('(')[0]: raise Invalid('Firma o cuerpo de módulo incorrectos')
 # Validate with stubs for other planned functions, never execute.
 stub='\n'.join('def '+x['firma']+':\n pass\n' for x in p['modulos'] if x['firma'] != m['firma'])
 validate(p['declarativa']+'\n'+stub+'\n'+code)
 from normativa import check as norm_check
 errors=norm_check(code)
 if errors: raise Invalid(" | ".join(errors))
 check_logic(code,p,m)
 check_contract(code,p,m)
 from motor26 import check
 check(code,p,m)
 from motor27 import check as check27
 check27(code,p,m)
 from motor28 import check as check28
 check28(code,p,m)
 return code

def module(model,statement,p,m,status,previous=''):
 return check_module(module_raw(model,statement,p,m,status,previous),p,m)

def assessment(model,statement,p,status):
 return {'pruebas':'Casos propuestos (no ejecutados): archivo vacío; registro existente e inexistente; entrada inválida; límites; persistencia y relectura. Revisar para cada módulo: '+', '.join(m['firma'] for m in p['modulos'] if not m.get('externo')), 'rubrica':'Sobre 10: declarativa 1; modularidad 1; lógica y cobertura 3; validaciones 2; archivos y posicionamiento 2; restricciones y Chapín 1. Adaptar al enunciado.'}

def assemble(p,codes):
 from motor26 import integration
 integration(p,codes)
 for m in p['modulos']:
  if not m.get('externo'): check_module(codes[m['firma']],p,m)
 code=p['declarativa']+'\n\n'+'\n\n'.join(codes[m['firma']] if not m.get('externo') else 'def '+m['firma']+':\n    raise NotImplementedError(\"Procedimiento externo: incorporar implementación provista\")' for m in p['modulos'])+'\n\nif __name__ == "__main__":\n    principal()\n'
 d=convert(code, external={m['firma'].split('(')[0] for m in p['modulos'] if m.get('externo')}); d.update({k:p.get(k,'') for k in ('supuestos','pruebas','rubrica')}); return d


def generate_checked(model,statement,p,m,status,codes=None):
 from motor28 import reference
 ref=reference(statement,p,m)
 if ref:
  check_module(ref,p,m)
  return {"codigo":ref,"origen":"referencia docente V27 / V28 (ejercicio conocido)"}
 from motor26 import scaffold
 candidate=scaffold(statement,p,m)
 if candidate:
  check_module(candidate,p,m)
  return {"codigo":candidate,"origen":"patrón determinista V26"}
 from mejora24 import reference,repair
 ref=reference(statement,p,m,status)
 if ref: return ref
 from memoria import exact
 learned=exact(statement,p,m)
 if learned:
  try:
   check_module(learned,p,m)
   status("Memoria docente: coincidencia exacta, sin API")
   return {"codigo":learned,"origen":"memoria docente"}
  except Invalid: pass
 from hibrido import principal_local
 from patrones import local as patron_local
 from robust22 import local22
 local=local22(statement,p,m) or principal_local(statement,p,m) or patron_local(statement,p,m)
 if local:
  check_module(local,p,m)
  status('Patrón local aplicado; cero consultas Groq. Revisar adaptación al enunciado.')
  return {'codigo':local,'origen':'patrón local'}
 raw=module_raw(model,statement,p,m,status,codes=codes)
 if isinstance(raw,dict) and isinstance(raw.get('codigo'),str):
  try:
   raw['codigo'],changes=repair(raw['codigo'])
   if changes: raw['origen']='modelo + corrección AST local'
  except SyntaxError: pass
 try: check_module(raw,p,m)
 except Invalid as e:
  from memoria import record
  record(statement,m,raw.get('codigo','') if isinstance(raw,dict) else str(raw),str(e),'fallido')
  status('Control detectó errores; corrección manual o solicitar un nuevo intento: '+str(e)[:200])
 return raw
