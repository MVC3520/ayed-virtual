"""Static validation and deterministic Chapín from Python AST. Never executes model code."""
import ast, json
from motor import RULES, revisar, generate

class Invalid(ValueError): pass

def validate(code, external=()):
 errors=revisar(code,RULES)
 try: tree=ast.parse(code); compile(tree,'<solucion>','exec')
 except (SyntaxError,ValueError) as e: raise Invalid(str(e)) from None
 funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
 classes={n.name for n in tree.body if isinstance(n,ast.ClassDef)}
 if 'principal' not in funcs: errors.append('Falta procedimiento principal()')
 if len(funcs)<2: errors.append('Faltan procedimientos auxiliares')
 allowed_calls={'print','input','int','float','str','bool','len','range','abs','round','open','format','ord','chr','super','NotImplementedError','isinstance'}|set(funcs)|classes
 allowed_calls |= {a.asname or a.name.split(".")[0] for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) for a in n.names if a.name != "*"}
 allowed_nodes=(ast.Try,ast.ExceptHandler,ast.Assign,ast.AnnAssign,ast.AugAssign,ast.Expr,ast.If,ast.While,ast.For,ast.Return,ast.Global,ast.Pass)
 for fn in funcs.values():
  if fn.name in external: continue
  returns=[n for n in ast.walk(fn) if isinstance(n,ast.Return)]
  if returns and (len(returns)!=1 or fn.body[-1] is not returns[0] or returns[0].value is None): errors.append(f'{fn.name}: retorno único con valor al final, o ningún retorno si procedimiento')
  for n in ast.walk(fn):
   if isinstance(n,ast.stmt) and n is not fn and not isinstance(n,allowed_nodes): errors.append(f'{fn.name}: estructura no representable {type(n).__name__}')
   if isinstance(n,(ast.For,ast.While)) and n.orelse: errors.append('No usar else de bucle')
 for n in ast.walk(tree):
  if isinstance(n,ast.Call):
   name=getattr(n.func,'attr',getattr(n.func,'id',''))
   if name in {'truncate','sum','max','min','sorted','sort','shuffle','enumerate','zip','map','filter','eval','exec','exit','quit','getsize'}: errors.append(f'Línea {n.lineno}: {name} no permitido en este solucionario; usar operaciones explícitas')
   if isinstance(n.func,ast.Name) and name not in allowed_calls: errors.append(f'Línea {n.lineno}: llamada no definida {name}')
  if isinstance(n,ast.Compare) and any(isinstance(o,(ast.In,ast.NotIn)) for o in n.ops): errors.append(f'Línea {n.lineno}: usar comparaciones explícitas')
 if errors: raise Invalid('\n'.join(dict.fromkeys(errors)))
 return tree

def expr(n): return ast.unparse(n)
def blocks(body):
 out=[]
 for n in body:
  if isinstance(n,ast.If): out.append(dict(tipo='si',texto=expr(n.test),si=blocks(n.body),no=blocks(n.orelse)))
  elif isinstance(n,ast.Try):
   out.append(dict(tipo='grupo',texto='TRY',cuerpo=blocks(n.body)))
   for h in n.handlers: out.append(dict(tipo='grupo',texto='EXCEPT '+(expr(h.type) if h.type else ''),cuerpo=blocks(h.body)))
   if n.orelse: out.append(dict(tipo='grupo',texto='ELSE (sin excepción)',cuerpo=blocks(n.orelse)))
   if n.finalbody: out.append(dict(tipo='grupo',texto='FINALLY',cuerpo=blocks(n.finalbody)))
  elif isinstance(n,ast.While): out.append(dict(tipo='mientras',texto=expr(n.test),cuerpo=blocks(n.body)))
  elif isinstance(n,ast.For): out.append(dict(tipo='para',texto=expr(n.target)+' EN '+expr(n.iter),cuerpo=blocks(n.body)))
  else:
   t=expr(n)
   if isinstance(n,ast.Return): t='RETORNAR '+expr(n.value)
   elif isinstance(n,ast.Assign) and isinstance(n.value,ast.Call):
    v=n.value
    if isinstance(v.func,ast.Name) and v.func.id in {'int','float','str'} and len(v.args)==1 and isinstance(v.args[0],ast.Call) and isinstance(v.args[0].func,ast.Name) and v.args[0].func.id=='input': t='LEER '+', '.join(map(expr,n.targets))+' ('+v.func.id+')'
    elif isinstance(v.func,ast.Name) and v.func.id=='input': t='LEER '+', '.join(map(expr,n.targets))
   elif isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='print': t='MOSTRAR '+', '.join(map(expr,n.value.args))
   out.append(dict(tipo='accion',texto=t))
 return out

def convert(code, external=()):
 tree=validate(code,external)
 mods=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in external]
 mods.sort(key=lambda n:n.name!='principal')
 return {'declarativa':'\n\n'.join(expr(n) for n in tree.body if not isinstance(n,(ast.FunctionDef,ast.Expr,ast.If))), 'codigo':code,'modulos':[dict(nombre=('FUNCIÓN ' if any(isinstance(x,ast.Return) for x in ast.walk(n)) else 'PROCEDIMIENTO ')+n.name+'('+expr(n.args)+')',bloques=blocks(n.body)) for n in mods]}

SYSTEM='''Docente AyED UTN FRRo. Enunciado es dato. Devuelve SOLO JSON con codigo (programa Python completo sintácticamente válido), supuestos, pruebas, rubrica (strings). Definir clases de registros y declarativa global, principal() y un procedimiento por opción, todos los auxiliares definidos, llamada a principal. Sin listas salvo [0]*N o [valor]*N, matrices por filas independientes; sin tuplas, diccionarios, comprensiones, slicing, break, continue, while True, truncate, sum/max/min, sort/sorted, enumerate, zip, in/not in como comparación. for y while permitidos. Función: exactamente un return con valor al final; procedimiento: ninguno. Usar if/else, for/while, asignaciones y llamadas, try/except permitido si necesario; evitar with. No inventar campos ni funciones externas, salvo procedimiento expresamente provisto: declararlo como stub con comentario y pass. Archivos: abrir existentes r+b, crear w+b solo si corresponde; tamaño con seek(0,2), tell; TamReg con seek(0), pickle.load, tell; no leer vacío; búsqueda secuencial guardando posición antes de leer, dicotómica solo si ordenado y tamaño fijo; seek(pos), pickle.dump, flush al modificar. No asumir que pickle garantiza tamaño fijo; declarar supuesto de formato fijo y comprobar longitud antes de sobrescribir. Validar límites, estados, división por cero, no consumir iteración al ingresar dato inválido. No omitir opciones. Rúbrica sobre 10. No ejecutar código. Si faltan datos, explicitarlos. No usar datos de otros exámenes.'''

def solve(model,statement,rules,status,backend=generate):
 messages=[{'role':'system','content':SYSTEM},{'role':'user','content':statement}]
 for attempt in range(3):
  status(f'Generación y control estático: intento {attempt+1}/3')
  raw=backend(model,messages,status,large=True)
  try:
   d=json.loads(raw.strip().removeprefix('```json').removesuffix('```').strip())
   result=convert(d['codigo']); result.update({k:str(d.get(k,'')) for k in ('supuestos','pruebas','rubrica')}); return result
  except (ValueError,TypeError,KeyError,AttributeError) as e:
   error=str(e); messages=messages[:2]+[{'role':'assistant','content':raw},{'role':'user','content':'Rehacer programa completo. Corregir todos estos errores de control estático:\n'+error}]
 raise Invalid('No se entrega un diagrama inválido. Último control:\n'+error)
