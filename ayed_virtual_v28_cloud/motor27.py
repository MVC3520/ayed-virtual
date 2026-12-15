"""Static regression gates. No execution of candidate source."""
import ast,re
from final_v14 import Invalid

def audit(code,p,m):
    t=ast.parse(code); f=t.body[0]; errors=[]
    def flag(n,i,msg): errors.append(f'NOR-{i:03d} línea {n.lineno}: {msg}')
    def call(n,name): return isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id',''))==name
    def receiver(n): return ast.unparse(n.func.value) if isinstance(n.func,ast.Attribute) else ''
    for n in ast.walk(f):
        if call(n,'open') and len(n.args)>=2 and isinstance(n.args[1],ast.Constant):
            mode=n.args[1].value
            if mode in ('rb','wb') and isinstance(n.args[0],ast.Constant) and str(n.args[0].value).lower() in ('torta.dat','pedido.dat'): flag(n,31,'archivo modificable requiere r+b o w+b')
            if mode in ('wb','w+b','ab','a+b') and isinstance(n.args[0],ast.Constant) and str(n.args[0].value).lower()=='ingredientes.dat': flag(n,34,'no crear archivo maestro de ingredientes')
        if isinstance(n,ast.While):
            for a in ast.walk(n.test):
                if isinstance(a,ast.Compare) and call(a.left,'tell') and any(isinstance(x,ast.Name) and re.match(r'tam_?reg',x.id,re.I) for x in a.comparators): flag(a,35,'recorrido limitado al tamaño de un registro')
        if call(n,'seek') and n.args and isinstance(n.args[0],ast.Name) and re.match(r'tam_?reg',n.args[0].id,re.I) and f.name.startswith('alta_'): flag(n,38,'alta posicionada por tamaño de registro, no al final')
        if call(n,'write') and f.name.startswith('alta_'): flag(n,39,'escritura de bytes en alta: revisar desplazamiento de registros pickle')
        if call(n,'int') and n.args and call(n.args[0],'input'):
            guarded=any(isinstance(a,ast.Try) and n in list(ast.walk(a)) and a.handlers for a in ast.walk(f))
            if not guarded: flag(n,41,'conversión directa de entrada sin control de excepción')
        if call(n,'date') and n.args:
            guarded=any(isinstance(a,ast.Try) and n in list(ast.walk(a)) and a.handlers for a in ast.walk(f))
            if not guarded: flag(n,42,'construcción de fecha sin control de excepción')
    for parent in ast.walk(f):
        for field,body in ast.iter_fields(parent):
            if not isinstance(body,list): continue
            for a,b in zip(body,body[1:]):
                if isinstance(a,ast.Expr) and call(a.value,'seek') and len(a.value.args)==1 and isinstance(a.value.args[0],ast.Constant) and a.value.args[0].value==0 and isinstance(b,ast.Assign) and call(b.value,'tell') and receiver(a.value)==receiver(b.value) and any(isinstance(x,ast.Name) and re.match(r'tam_?reg',x.id,re.I) for x in b.targets): flag(b,33,'tell después de seek(0) devuelve cero; falta load')
    return list(dict.fromkeys(errors))

def check(code,p,m):
    errors=audit(code,p,m)
    if errors: raise Invalid(' | '.join(errors))
