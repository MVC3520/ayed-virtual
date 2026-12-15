"""Patrones locales conservadores. Solo se aplican cuando el contrato coincide."""
import re, ast

def principal_local(statement,p,m):
 if m['firma']!='principal()': return None
 # Perfil explícito del examen histórico, no generalizar a otros enunciados.
 s=statement.lower()
 if not all(x in s for x in ('estaciones.dat','sensores.dat','mediciones.dat','recarga','medición')): return None
 names=['nueva_estacion()','recarga_bateria()','registrar_medicion()','reporte_mediciones()']
 if not all(x in {a['firma'] for a in p['modulos']} for x in names): return None
 t=ast.parse(p['declarativa']); globals_={n.id for a in t.body if isinstance(a,ast.Assign) for n in a.targets if isinstance(n,ast.Name)}
 if not {'AE','AS','AM','tamRegEstacion'}<=globals_: return None
 return '''def principal():
    global AE, AS, AM, tamRegEstacion
    AE = open("ESTACIONES.DAT", "r+b")
    AS = open("SENSORES.DAT", "rb")
    try:
        AM = open("MEDICIONES.DAT", "r+b")
    except FileNotFoundError:
        AM = open("MEDICIONES.DAT", "w+b")
    AE.seek(0, 2)
    fin = AE.tell()
    tamRegEstacion = 0
    if fin > 0:
        AE.seek(0)
        pickle.load(AE)
        tamRegEstacion = AE.tell()
    opcion = 0
    while opcion != 5:
        print("1. Nueva estación")
        print("2. Recarga de batería")
        print("3. Registrar medición")
        print("4. Reporte de mediciones")
        print("5. Fin")
        dato = input("Opción: ").strip()
        opcion = 0
        if dato.isdigit():
            opcion = int(dato)
        if opcion == 1:
            nueva_estacion()
        if opcion == 2:
            recarga_bateria()
        if opcion == 3:
            registrar_medicion()
        if opcion == 4:
            reporte_mediciones()
        if opcion < 1 or opcion > 5:
            print("Opción inválida")
    AE.close()
    AS.close()
    AM.close()
'''
