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
