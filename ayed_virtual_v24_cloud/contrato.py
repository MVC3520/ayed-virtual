"""Static contract checks. Never execute uploaded or generated code."""
import ast, symtable, re
from final_v14 import Invalid

def names(d):
 t=ast.parse(d); return {n.id for a in t.body if isinstance(a,ast.Assign) for n in a.targets if isinstance(n,ast.Name)}

def contract(p):
 return ('Declarativa aprobada es vinculante. Solo principal abre/cierra archivos globales. '
 'No redefinir búsquedas ni contadores existentes. Usar constructores con su aridad exacta. '
 'No usar return en procedimientos. Actualizar variables de control en todos los caminos de ciclos. '
 'No asumir longitud fija de pickle. Si el enunciado exige acceso relativo, declarar el supuesto y verificar antes de escribir. '
 'Globales declaradas: '+', '.join(sorted(names(p['declarativa']))))

def check(code,p,m):
 t=ast.parse(code); f=t.body[0]; d=ast.parse(p['declarativa']); errors=[]
 signatures={x['firma'].split('(')[0]:ast.parse('def '+x['firma']+':\n pass').body[0].args for x in p['modulos']}
 classes={x.name:next((a.args for a in x.body if isinstance(a,ast.FunctionDef) and a.name=='__init__'),None) for x in d.body if isinstance(x,ast.ClassDef)}
 calls={n.func.id for n in ast.walk(f) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
 global_names=names(p['declarativa']); declared=set(global_names)|set(signatures)|set(classes)
 for n in d.body:
  if isinstance(n,(ast.Import,ast.ImportFrom)): declared.update(a.asname or a.name.split('.')[0] for a in n.names)
 import builtins
 table=symtable.symtable(code,'<modulo>','exec').get_children()[0]
 for s in table.get_symbols():
  if s.is_global() and s.is_referenced() and s.get_name() not in declared and not hasattr(builtins,s.get_name()): errors.append('Nombre global no declarado: '+s.get_name())
 for n in ast.walk(f):
  if isinstance(n,ast.Global):
   for name in n.names:
    if name not in global_names: errors.append('Global no declarada: '+name)
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
   name=n.func.id; args=classes.get(name) if name in classes else signatures.get(name)
   if args is not None and not args.vararg and not args.kwarg:
    total=len(args.args)-(name in classes); minimum=total-len(args.defaults); actual=len(n.args)+len(n.keywords)
    if not minimum<=actual<=total: errors.append('Aridad incompatible: '+name)
   if name=='open' and f.name!='principal': errors.append('Solo principal abre archivos')
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='close' and f.name!='principal': errors.append('Solo principal cierra archivos')
  if isinstance(n,ast.While):
   reads={a.id for a in ast.walk(n.test) if isinstance(a,ast.Name)}; writes={a.id for b in n.body for a in ast.walk(b) if isinstance(a,ast.Name) and isinstance(a.ctx,ast.Store)}
   if reads and not reads&writes and not any(isinstance(a,ast.Call) for a in ast.walk(n.test)): errors.append('Ciclo sin actualización visible de condición')
  if isinstance(n,ast.ExceptHandler) and any(isinstance(a,ast.While) and n in list(ast.walk(a)) for a in ast.walk(f)):
   loops=[a for a in ast.walk(f) if isinstance(a,ast.While) and n in list(ast.walk(a))]; loop=loops[-1]
   testnames={a.id for a in ast.walk(loop.test) if isinstance(a,ast.Name)}
   if not any(isinstance(a,ast.Call) and isinstance(a.func,ast.Name) and a.func.id=='input' for a in ast.walk(loop)) and not any(isinstance(a,ast.Name) and isinstance(a.ctx,ast.Store) and a.id in testnames for a in ast.walk(n)): errors.append('Excepción dentro de ciclo sin cambio visible de condición')
 required=m.get('requiere',[])
 for name in required:
  if name not in calls: errors.append('Falta llamada requerida: '+name)
 if f.name=='principal':
  for name in signatures:
   if name!='principal' and not next(x for x in p['modulos'] if x['firma'].split('(')[0]==name).get('externo') and not signatures[name].args and name.startswith(('nueva_','recarga_','registrar_','reporte_')) and name not in calls: errors.append('Falta opción: '+name)
 if errors: raise Invalid('Contrato: '+' | '.join(dict.fromkeys(errors)))
