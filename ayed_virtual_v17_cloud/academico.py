"""Patrones y controles conservadores; no ejecuta código generado."""
import ast,re
from final_v14 import Invalid
PATRONES='''Archivos existentes: abrir r+b (rb si solo lectura); crear w+b únicamente archivo indicado como nuevo. Nunca escribir registros de prueba. Para tamaño fijo: seek(0,2), guardar tamaño total; si mayor que cero: seek(0), pickle.load, tamReg=tell(); si vacío tamReg=0. No confundir tamaño total y tamaño de registro. pickle no garantiza longitud fija: verificar formato y longitud antes de sobrescribir. Búsqueda dicotómica: inferior=0, superior=cantidad-1, pos=-1; mientras inferior<=superior y pos==-1, calcular medio, seek(medio*tamReg), load, comparar y ajustar límites; retornar pos en bytes. Secuencial: seek(0), mientras tell()<fin y pos==-1, guardar posición antes de load. Menú: opcion=0; while opcion!=salida; validar entrada; if/elif o condiciones independientes mutuamente excluyentes; cerrar archivos después del ciclo. No break, continue ni return en procedimientos. No cargar archivos enteros en listas. Los procedimientos externos se invocan con nombre exacto y no se implementan.'''

def plan_externos(d,statement):
 # Only explicit known wording; do not infer arbitrary external functions.
 if re.search(r'ordena_est\s*\(',statement,re.I) and re.search(r'no\s+programar|provisto|proporcionado',statement,re.I):
  mods=d.get('modulos',[])
  if isinstance(mods,list):
   mods=[m for m in mods if not isinstance(m,dict) or str(m.get('firma','')).split('(')[0].strip() not in ('ordenar_estaciones','ordena_est')]
   mods.append({'firma':'ordena_est()','tarea':'Procedimiento externo provisto; solo invocar.','externo':True}); d=dict(d,modulos=mods)
 return d

def check_logic(code):
 t=ast.parse(code); errors=[]
 for n in ast.walk(t):
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='dump' and n.args:
   a=n.args[0]
   if isinstance(a,ast.Name) and re.search(r'dummy|prueba|fictici',a.id,re.I): errors.append('No escribir registros ficticios para calcular tamaño.')
  if isinstance(n,ast.FunctionDef):
   for body in [n.body]+[x.body for x in ast.walk(n) if isinstance(x,(ast.If,ast.While,ast.For,ast.Try))]:
    for a,b in zip(body,body[1:]):
     if isinstance(a,ast.Expr) and isinstance(a.value,ast.Call) and isinstance(a.value.func,ast.Attribute) and a.value.func.attr=='seek' and len(a.value.args)==2 and isinstance(a.value.args[1],ast.Constant) and a.value.args[1].value==2 and isinstance(b,ast.Assign) and any('tamreg' in ast.unparse(x).lower() for x in b.targets) and isinstance(b.value,ast.Call) and isinstance(b.value.func,ast.Attribute) and b.value.func.attr=='tell': errors.append('seek(0,2) seguido de tell mide archivo completo, no registro.')
 if errors: raise Invalid('Control lógico: '+' | '.join(dict.fromkeys(errors)))
