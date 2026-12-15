"""Trusted, reusable source templates. Never execute model output."""
import ast

def busqueda_dicotomica(nombre, archivo, campo, tam, parametro='cod'):
    return f'''def {nombre}({parametro}):
    {archivo}.seek(0, 2)
    fin = {archivo}.tell()
    pos = -1
    if {tam} > 0:
        inferior = 0
        superior = fin // {tam} - 1
        while inferior <= superior and pos == -1:
            medio = (inferior + superior) // 2
            {archivo}.seek(medio * {tam})
            reg = pickle.load({archivo})
            if reg.{campo} == {parametro}:
                pos = medio * {tam}
            elif reg.{campo} < {parametro}:
                inferior = medio + 1
            else:
                superior = medio - 1
    return pos
'''

def busqueda_secuencial(nombre, archivo, campo, parametro='cod'):
    return f'''def {nombre}({parametro}):
    {archivo}.seek(0, 2)
    fin = {archivo}.tell()
    {archivo}.seek(0)
    pos = -1
    while {archivo}.tell() < fin and pos == -1:
        actual = {archivo}.tell()
        reg = pickle.load({archivo})
        if reg.{campo} == {parametro}:
            pos = actual
    return pos
'''

REFERENCIA = busqueda_dicotomica('buscar_ordenado','AF','codigo','tamReg') + '\n' + busqueda_secuencial('buscar_no_ordenado','AF','codigo')

def local(statement,p,m):
    # Only explicit historical contract, with compatible declarative and signature.
    s=statement.lower(); d=p['declarativa']; f=m['firma']
    if not all(x in s for x in ('estaciones.dat','sensores.dat','mediciones.dat')): return None
    if f=='buscar_estacion(cod)' and all(x in d for x in ('AE','codEstacion','tamRegEstacion')):
        return busqueda_dicotomica('buscar_estacion','AE','codEstacion','tamRegEstacion')
    if f=='buscar_sensor(cod)' and all(x in d for x in ('AS','codSensor')):
        return busqueda_secuencial('buscar_sensor','AS','codSensor')
    return None

def ampliar_plan(p,statement):
    s=statement.lower()
    if not all(x in s for x in ('estaciones.dat','sensores.dat','mediciones.dat','recarga')): return p
    mods=p.get('modulos',[])
    if not isinstance(mods,list): return p
    names={str(x.get('firma','')).split('(')[0] for x in mods if isinstance(x,dict)}
    for name,task in [('buscar_estacion','Búsqueda dicotómica en AE ordenado; devolver posición en bytes o -1.'),('buscar_sensor','Búsqueda secuencial en AS no ordenado; devolver posición en bytes o -1.')]:
        if name not in names: mods.append({'firma':name+'(cod)','tarea':task})
    return p

# Generic explicit binding, inferred only when the declaration and task are unambiguous.
def local(statement,p,m):
    import re, unicodedata
    from contrato import names
    def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
    task=norm(m['tarea']); f=ast.parse('def '+m['firma']+':\n pass').body[0]; args=f.args.args
    d=p['declarativa']; globals_=names(d)
    fields={n.attr for n in ast.walk(ast.parse(d)) if isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Store)}
    # Explicit pattern binding can be added to the editable plan for any exam.
    b=m.get('patron',{})
    if not b:
        if f.name=='buscar_estacion' and 'dicotom' in task: b={'tipo':'dicotomica','archivo':'AE','campo':'codEstacion','tam':'tamRegEstacion'}
        elif f.name=='buscar_sensor' and 'secuencial' in task: b={'tipo':'secuencial','archivo':'AS','campo':'codSensor'}
        elif f.name=='contar_mediciones': b={'tipo':'contador','archivo':'AM','campo':'codEstacion'}
        elif f.name=='generar_nro_medicion': b={'tipo':'siguiente','archivo':'AM','campo':'nroMedicion'}
    if not isinstance(b,dict) or not b: return None
    a=b.get('archivo'); c=b.get('campo'); tipo=b.get('tipo'); tam=b.get('tam')
    if a not in globals_ or c not in fields: return None
    if tipo=='dicotomica' and len(args)==1 and tam in globals_: return busqueda_dicotomica(f.name,a,c,tam,args[0].arg)
    if tipo=='secuencial' and len(args)==1: return busqueda_secuencial(f.name,a,c,args[0].arg)
    if tipo=='contador' and len(args)==1:
        return f'''def {f.name}({args[0].arg}):
    {a}.seek(0, 2)
    fin = {a}.tell()
    {a}.seek(0)
    cantidad = 0
    while {a}.tell() < fin:
        reg = pickle.load({a})
        if reg.{c} == {args[0].arg}:
            cantidad += 1
    return cantidad
'''
    if tipo=='siguiente' and not args:
        return f'''def {f.name}():
    {a}.seek(0, 2)
    fin = {a}.tell()
    {a}.seek(0)
    nro = 1
    while {a}.tell() < fin:
        reg = pickle.load({a})
        if reg.{c} >= nro:
            nro = reg.{c} + 1
    return nro
'''
    return None
