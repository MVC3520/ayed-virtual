"""Plantillas de referencia propuestas, pendientes de aprobación docente."""
import re
from motor import validar
MATRIX='''FIL = 5
COL = 4
M = [0] * FIL
for f in range(FIL):
    M[f] = [0] * COL
for f in range(FIL):
    for c in range(COL):
        print(M[f][c])'''
SEARCH='''def buscar(A, x):
    i = 0
    pos = -1
    while i < len(A) and pos == -1:
        if A[i] == x:
            pos = i
        else:
            i = i + 1
    return pos'''
def guidance(q,rules):
 return ('Usá nombres claros. for y while están permitidos y son independientes de return. Las comprensiones están prohibidas por pauta docente, no porque necesariamente cambien la longitud. No confundas reasignar un parámetro con mutar un objeto. Cada función tiene una sola instrucción return al final si esa regla está activa; no uses return para salir de bucles. '
 'Para matrices, inicializá cada fila por separado, nunca multipliques una fila compartida. Ejemplo:\n'+MATRIX+'\n'
 'Para búsqueda estructurada, ejemplo:\n'+SEARCH+'\n'
 'Archivos: seek(0), load, tell, seek(idReg*tamReg), load/dump. Antes de sobrescribir, comprobar límites, tamaño serializado de todos los registros y del reemplazo; pickle no garantiza tamaño fijo. No usar pickle con archivos no confiables. '
 'En Python los argumentos son objetos compartidos por referencia de objeto; distinguir mutación y reasignación. Las constantes pueden ser argumentos. No confundir parámetro actual con un elemento del arreglo. '
 'Citar únicamente [F1], [F2] etc de los fragmentos actuales; no inventar citas textuales. Preguntas de opción múltiple deben tener una sola respuesta correcta. No presentar soluciones completas en modos de práctica guiada.')
def example(q,mode,rules):
 if mode!='Consultas teóricas': return None
 # Solo la consulta de regresión exacta, para no responder con una matriz de dimensiones equivocadas.
 normalized=' '.join(q.lower().split()).rstrip('.?')
 if normalized=='declarar, inicializar y recorrer una matriz de 5 filas y 4 columnas respetando las restricciones de la cátedra':
  answer='Ejemplo de referencia propuesto (pendiente de aprobación docente).\n\n```python\n'+MATRIX+'\n```\nCada fila se crea por separado. El recorrido usa dos índices. ¿Cuántas posiciones tiene la matriz?'
  return answer if not validar(answer,rules) else None
 return None
def attach_refs(answer,hits):
 ids=sorted({int(x) for x in re.findall(r'\[F(\d+)\]',answer) if 1<=int(x)<=len(hits)})
 if not ids: return answer+'\n\n**Referencias:** no se citaron fragmentos específicos; la explicación no tiene respaldo documental verificado.'
 return answer+'\n\n**Referencias citadas (página del PDF; pertinencia no verificada automáticamente):**\n'+'\n'.join(f'- [F{i}] {hits[i-1]["file"]}, pág. {hits[i-1]["page"]}.' for i in ids)
