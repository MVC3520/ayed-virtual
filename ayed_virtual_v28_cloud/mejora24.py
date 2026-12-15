"""Conservative AST repair and compatible memory reuse. No execution of generated code."""
import ast, re, hashlib

def repair(code):
    tree=ast.parse(code); changes=[]
    class Fix(ast.NodeTransformer):
        def visit_Compare(self,n):
            self.generic_visit(n)
            if len(n.ops)==1 and isinstance(n.ops[0],(ast.In,ast.NotIn)) and isinstance(n.left,ast.Name) and isinstance(n.comparators[0],(ast.Tuple,ast.List,ast.Set)):
                vals=n.comparators[0].elts
                if vals and all(isinstance(v,ast.Constant) for v in vals):
                    neg=isinstance(n.ops[0],ast.NotIn)
                    parts=[ast.Compare(left=ast.Name(id=n.left.id,ctx=ast.Load()),ops=[ast.NotEq() if neg else ast.Eq()],comparators=[v]) for v in vals]
                    changes.append('Pertenencia reemplazada por comparaciones explícitas')
                    return ast.copy_location(ast.BoolOp(op=ast.And() if neg else ast.Or(),values=parts) if len(parts)>1 else parts[0],n)
            return n
    tree=Fix().visit(tree)
    return (ast.unparse(tree) if changes else code),changes

def adapt(code,p):
    from contrato import names
    declared=names(p['declarativa']); tree=ast.parse(code)
    def norm(s): return re.sub(r'[^a-z0-9]','',s.lower()).removesuffix('es') if s.lower().endswith('ciones') else re.sub(r'[^a-z0-9]','',s.lower()).removesuffix('s')
    mapping={}
    for n in ast.walk(tree):
        if isinstance(n,ast.Name) and n.id not in declared and n.id.startswith('tam'):
            matches=[x for x in declared if norm(x)==norm(n.id)]
            if len(matches)==1: mapping[n.id]=matches[0]
    class Rename(ast.NodeTransformer):
        def visit_Name(self,n):
            n.id=mapping.get(n.id,n.id); return n
        def visit_Global(self,n):
            n.names=[mapping.get(x,x) for x in n.names]; return n
    return ast.unparse(Rename().visit(tree)) if mapping else code

def reference(statement,p,m,status):
    import memoria,modular
    h=hashlib.sha256(statement.encode()).hexdigest()
    for e in memoria.entries():
        # Never silently reuse an unbound historical example on another exam.
        if e['hash']!=h or e['firma']!=m['firma'] or e['estado'] not in ('docente','referencia vinculada'): continue
        try:
            code=adapt(e['codigo'],p); code,_=repair(code)
            modular.check_module(code,p,m)
            status('Referencia compatible recuperada; sin API. Revisar lógica y formato de datos.')
            return {'codigo':code,'origen':'memoria compatible','referencia':e['firma']}
        except (ValueError,KeyError,SyntaxError): continue
    return None

def correct(model,statement,p,m,status,edited,error,codes):
    import modular,memoria
    memoria.record(statement,m,edited,error,'fallido')
    from motor28 import reference as ref28
    known=ref28(statement,p,m)
    if known:
        modular.check_module(known,p,m)
        return dict(codigo=known,origen="referencia docente V28")
    candidate,changes=repair(edited)
    if changes:
        try:
            modular.check_module(candidate,p,m)
            status('Corrección AST local: '+', '.join(changes))
            return {'codigo':candidate,'origen':'corrección local'}
        except modular.Invalid: pass
    ref=reference(statement,p,m,status)
    if ref: return ref
    raw=modular.module_raw(model,statement,p,m,status,error+'\nCódigo anterior:\n'+candidate,codes=codes)
    code=raw.get('codigo','') if isinstance(raw,dict) else raw
    if isinstance(code,str):
        try: code,changes=repair(code)
        except SyntaxError: pass
        if code.strip()==edited.strip() or (ast_equal(code,edited)):
            memoria.record(statement,m,code,error,'sin progreso')
            raise modular.Invalid('Respuesta idéntica. No repetir consulta: revisar referencia o editar localmente.')
        return dict(codigo=code,origen='modelo + control local')
    return raw

def ast_equal(a,b):
    try: return ast.dump(ast.parse(a))==ast.dump(ast.parse(b))
    except SyntaxError: return False
