"""Conservative regression checks; never execute model output."""
import ast,json,re,unicodedata
from pathlib import Path
from final_v14 import Invalid
ROOT=Path(__file__).parent

def profile(statement):
    s=unicodedata.normalize('NFKD',statement.lower()).encode('ascii','ignore').decode()
    # Narrow known-exam profile; do not match merely on module names.
    required=('ingredientes.dat','torta.dat','pedido.dat','precio_100grs','cod_torta','dni_cliente','20%','100grs','mas vendida','alta de torta','alta de pedidos','cambio de estado','entrega de torta')
    if all(x in s for x in required) and re.search(r'10\s*(?:al|a|-)\s*99',s):
        return json.loads((ROOT/'referencia_v28_tortas.json').read_text())

def reference(statement,p,m):
    r=profile(statement)
    if r and ast.dump(ast.parse(p['declarativa']))==ast.dump(ast.parse(r['plan']['declarativa'])) and {x['firma'] for x in p['modulos']}==set(r['codes']):
        original=next((x for x in r['plan']['modulos'] if x['firma']==m['firma']),None)
        if original and original['tarea']==m['tarea']: return r['codes'].get(m['firma'])

def audit(code):
    t=ast.parse(code); errors=[]
    def call(n,name): return isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id',''))==name
    def receiver(n): return ast.unparse(n.func.value) if isinstance(n.func,ast.Attribute) else ''
    def flag(n,msg): errors.append(f'Línea {n.lineno}: {msg}')
    for n in ast.walk(t):
        if isinstance(n,ast.While):
            for a in ast.walk(n.test):
                if isinstance(a,ast.Compare) and any(isinstance(x,ast.Name) and re.match(r'tam_?reg',x.id,re.I) for x in ast.walk(a)):
                    if any(call(x,'tell') for x in ast.walk(a)) or isinstance(a.left,ast.Name) and re.match(r'pos',a.left.id,re.I): flag(a,'NOR-035: límite de recorrido basado en tamaño de registro')
        if call(n,'write') and any(call(x,'dumps') for x in ast.walk(n)): flag(n,'Revisar escritura directa de pickle')
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Mult) and isinstance(n.left,ast.List) and not isinstance(n.right,ast.Constant):
            constants={a.targets[0].id for a in ast.walk(t) if isinstance(a,ast.Assign) and len(a.targets)==1 and isinstance(a.targets[0],ast.Name) and isinstance(a.value,ast.Constant) and isinstance(a.value.value,int)}
            if not isinstance(n.right,ast.Name) or n.right.id not in constants: flag(n,'Capacidad de arreglo no constante')
    for parent in ast.walk(t):
        for _,body in ast.iter_fields(parent):
            if not isinstance(body,list): continue
            for a,b in zip(body,body[1:]):
                if isinstance(a,ast.Expr) and call(a.value,'seek') and len(a.value.args)==1 and isinstance(a.value.args[0],ast.Constant) and a.value.args[0].value==0 and isinstance(b,ast.Assign) and call(b.value,'tell') and receiver(a.value)==receiver(b.value):
                    if any(isinstance(x,ast.Name) and re.match(r'(fin|tam|eof|end)',x.id,re.I) for x in b.targets): flag(b,'NOR-033: límite cero tras seek(0); usar seek(0,2) para EOF')
    return list(dict.fromkeys(errors))

def check(code,p,m):
    e=audit(code)
    if e: raise Invalid(' | '.join(e))
