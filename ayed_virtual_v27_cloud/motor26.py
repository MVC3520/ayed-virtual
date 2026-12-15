"""Deterministic scaffolding and static integration gates. Never execute candidate code."""
import ast, re
from final_v14 import Invalid

def calls(code):
    return {n.func.id for n in ast.walk(ast.parse(code)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}

def plan_contract(p):
    mods=p['modulos']; names={m['firma'].split('(')[0]:m for m in mods}
    for m in mods:
        m['requiere']=list(dict.fromkeys(m.get('requiere',[])))
    if 'menu' in names:
        names['principal']['requiere']=['menu']
        names['menu']['requiere']=list(dict.fromkeys(names['menu']['requiere']+[n for n,m in names.items() if n.startswith(('alta_','cambio_','entrega_','torta_mas_','recarga_','registrar_','reporte_','nueva_')) and m['firma']==n+'()' and not m.get('externo')]))
    if 'alta_pedido' in names and 'calcular_precio' in names:
        names['alta_pedido']['requiere']=list(dict.fromkeys(names['alta_pedido']['requiere']+['calcular_precio']))
    return p

def handles(decl):
    return {n.targets[0].id for n in ast.parse(decl).body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and isinstance(n.value,ast.Constant) and n.value.value is None and (n.targets[0].id.lower().endswith('_file') or n.targets[0].id in ('AE','AS','AM'))}

def check(code,p,m):
    t=ast.parse(code); f=t.body[0]; errors=[]; name=f.name
    for n in ast.walk(f):
        if isinstance(n,ast.While):
            if any(isinstance(a,ast.Call) and isinstance(a.func,ast.Attribute) and a.func.attr=='seek' for a in ast.walk(n.test)): errors.append('NOR-047: seek dentro de condición de ciclo')
            if isinstance(n.test,ast.Compare) and any(isinstance(a,ast.BinOp) and isinstance(a.op,ast.Mult) and any(isinstance(v,ast.Constant) and v.value==0 for v in (a.left,a.right)) for a in ast.walk(n.test)): errors.append('NOR-048: límite de recorrido multiplicado por cero')
        if isinstance(n,ast.Return) and not m.get('retorna', bool(re.match(r'calcular_|buscar_|contar_|generar_|obtener_',name))): errors.append('NOR-008: procedimiento sin return')
    if name=='principal':
        hs=handles(p['declarativa']); opened=set(); closed=set()
        for n in ast.walk(f):
            if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='open': opened.update(x.id for x in n.targets if isinstance(x,ast.Name))
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='close' and isinstance(n.func.value,ast.Name): closed.add(n.func.value.id)
        if hs-opened: errors.append('NOR-009: faltan aperturas '+', '.join(sorted(hs-opened)))
        if hs-closed: errors.append('NOR-009: faltan cierres '+', '.join(sorted(hs-closed)))
        if 'menu' in {x['firma'].split('(')[0] for x in p['modulos']} and any(isinstance(n,ast.While) for n in ast.walk(f)): errors.append('NOR-028: menú duplicado en principal')
    if errors: raise Invalid(' | '.join(dict.fromkeys(errors)))

def integration(p,codes):
    graph={k.split('(')[0]:calls(v) for k,v in codes.items()}; seen=set(); pending=['principal']
    while pending:
        n=pending.pop()
        if n not in seen: seen.add(n); pending.extend(graph.get(n,set()) & graph.keys())
    missing=set(graph)-seen
    if missing: raise Invalid('Módulos inaccesibles desde principal: '+', '.join(sorted(missing)))

def scaffold(statement,p,m):
    # Explicit profile only; no silent matching of unrelated exams.
    s=statement.lower(); hs=handles(p['declarativa']); names={x['firma'] for x in p['modulos']}
    options=['alta_torta()','alta_pedido()','cambio_estado()','entrega_torta()','torta_mas_vendida()']
    if not all(x in s for x in ('ingredientes.dat','torta.dat','pedido.dat')) or not set(options)<=names or not {'ingredientes_file','tortas_file','pedidos_file'}<=hs: return None
    if m['firma']=='principal()':
        base = '''def principal():
    global ingredientes_file, tortas_file, pedidos_file
    ingredientes_file = open("Ingredientes.dat", "rb")
    try:
        tortas_file = open("Torta.dat", "r+b")
    except FileNotFoundError:
        tortas_file = open("Torta.dat", "w+b")
    try:
        pedidos_file = open("Pedido.dat", "r+b")
    except FileNotFoundError:
        pedidos_file = open("Pedido.dat", "w+b")
    menu()
    pedidos_file.close()
    tortas_file.close()
    ingredientes_file.close()'''
        if 'menu()' not in names:
            body=scaffold(statement,p,{'firma':'menu()'}).split('\n',1)[1]
            base=base.replace('    menu()',body)
        return base
    if m['firma']=='menu()':
        lines=['def menu():','    opcion = 0','    while opcion != 6:']
        for i,n in enumerate(options,1): lines.append(f'        print("{i}. {n[:-2].replace("_"," ")}")')
        lines += ['        print("6. Salir")','        dato = input("Opcion: ").strip()','        opcion = 0','        if dato.isdigit():','            opcion = int(dato)']
        for i,n in enumerate(options,1): lines += [f'        {"if" if i==1 else "elif"} opcion == {i}:',f'            {n}']
        lines += ['        elif opcion != 6:','            print("Opcion invalida")']
        return '\n'.join(lines)
    return None
