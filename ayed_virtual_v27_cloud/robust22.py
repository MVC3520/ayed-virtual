"""Deterministic normalization; never executes remote source."""
import ast,json,re

def clean_source(raw):
 s=raw.strip()
 if s.startswith('```'): s=s.split('\n',1)[-1].strip()
 if s.endswith('```'): s=s[:-3].rstrip()
 try: ast.parse(s); return s
 except SyntaxError: pass
 if s.endswith('}'):
  candidate=s[:-1].rstrip()
  try: ast.parse(candidate); return candidate
  except SyntaxError: pass
 return s

def parse_response(raw,field=None):
 from final_v14 import Invalid
 s=raw.strip()
 if s.startswith('```'): s=s.split('\n',1)[-1].strip()
 if s.endswith('```'): s=s[:-3].strip()
 try:
  d=json.loads(s)
  if isinstance(d,dict): return d
  if field and isinstance(d,str): return {field:clean_source(d)}
 except ValueError: pass
 if field:
  return {field:clean_source(s),'origen':'modelo / Python directo'}
 # Recover only a complete JSON object, not invented missing fields.
 for match in re.finditer(r'\{',s):
  try:
   d,end=json.JSONDecoder().raw_decode(s[match.start():])
   if isinstance(d,dict) and ('modulos' in d or 'pruebas' in d): return d
  except ValueError: pass
 raise Invalid('JSON inválido. Respuesta recibida (fragmento): '+s[:1200])

def fixed_arrays(code):
 t=ast.parse(code); changed=False
 class Fix(ast.NodeTransformer):
  def visit_List(self,n):
   nonlocal changed
   if len(n.elts)>1 and all(isinstance(x,ast.Constant) and x.value==n.elts[0].value for x in n.elts if isinstance(n.elts[0],ast.Constant)) and isinstance(n.elts[0],ast.Constant) and all(isinstance(x,ast.Constant) for x in n.elts):
    changed=True; return ast.copy_location(ast.BinOp(left=ast.List(elts=[n.elts[0]],ctx=ast.Load()),op=ast.Mult(),right=ast.Constant(len(n.elts))),n)
   return n
 t=Fix().visit(t); return ast.unparse(t) if changed else code

def repair_plan(p,statement):
 mods=p.get('modulos',[])
 if not isinstance(mods,list): return p
 if re.search(r'ordena[-_ ]est',statement,re.I):
  mods=[m for m in mods if str(m.get('firma','')).split('(')[0].lower() not in ('ordena_est','ordenar_estaciones','ordena-est')]
  mods.append({'firma':'ORDENA_EST()','tarea':'Procedimiento externo provisto; solo invocar.','externo':True})
  for m in mods:
   if m.get('firma')=='nueva_estacion()': m['requiere']=list(dict.fromkeys(m.get('requiere',[])+['ORDENA_EST']))
 if any(m.get('firma')=='principal()' for m in mods):
  mods=[m for m in mods if m.get('firma')!='fin_programa()']
  for m in mods: m['requiere']=[x for x in m.get('requiere',[]) if x!='fin_programa']
 return dict(p,modulos=mods)

def local22(statement,p,m):
 from patrones import busqueda_dicotomica,busqueda_secuencial
 from contrato import names
 from hibrido import principal_local
 s=statement.lower(); d=p['declarativa']; g=names(d); f=m['firma']
 if not all(x in s for x in ('estaciones.dat','sensores.dat','mediciones.dat')): return None
 mapping={'AE':'estaciones_file','AS':'sensores_file','AM':'mediciones_file','tamRegEstacion':'tam_reg_estaciones'}
 if set(mapping.values())<=g:
  if f=='principal()':
   q=dict(p,declarativa=d+'\nAE=None\nAS=None\nAM=None\ntamRegEstacion=0')
   c=principal_local(statement,q,m)
   if c: return re.sub(r'\b(AE|AS|AM|tamRegEstacion)\b',lambda a:mapping[a.group()],c)
  if f=='buscar_estacion(cod)' and 'codEstacion' in d: return busqueda_dicotomica('buscar_estacion','estaciones_file','codEstacion','tam_reg_estaciones')
  if f=='buscar_sensor(cod)' and 'codSensor' in d: return busqueda_secuencial('buscar_sensor','sensores_file','codSensor')
 return None
