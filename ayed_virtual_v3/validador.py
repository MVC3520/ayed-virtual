import ast

def revisar(codigo):
    try:
        tree = ast.parse(codigo)
    except SyntaxError as e:
        return [f'Error de sintaxis en línea {e.lineno}: {e.msg}']
    avisos = []
    formas = {id(arg) for call in ast.walk(tree) if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id in {'np', 'numpy'} and call.func.attr in {'zeros', 'ones', 'empty', 'full'} for arg in call.args[:1] if isinstance(arg, ast.Tuple)}
    for n in ast.walk(tree):
        motivo = None
        if isinstance(n, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
            motivo = 'Estructura no permitida; revisar si corresponde a una excepción de la cátedra.'
        elif isinstance(n, ast.Tuple) and id(n) not in formas and not isinstance(n.ctx, ast.Load):
            motivo = 'Desempaquetado no permitido.'
        elif isinstance(n, ast.Tuple) and id(n) not in formas and not any(isinstance(s, ast.Subscript) and s.slice is n for s in ast.walk(tree)):
            motivo = 'Tupla no permitida.'
        elif isinstance(n, (ast.Break, ast.Continue, ast.Slice)):
            motivo = 'Instrucción o slicing no permitido.'
        elif isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and n.test.value is True:
            motivo = 'while True no permitido.'
        elif isinstance(n, ast.Call) and ((isinstance(n.func, ast.Attribute) and n.func.attr in {'append','pop','shuffle'}) or (isinstance(n.func, ast.Name) and n.func.id in {'list','tuple','dict','set','shuffle'})):
            motivo = 'Operación no permitida.'
        elif isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple):
            motivo = 'Retorno múltiple no permitido.'
        if motivo:
            avisos.append(f'Línea {n.lineno}: {motivo}')
    return list(dict.fromkeys(avisos))

