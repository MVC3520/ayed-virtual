"""Controles locales y diagnóstico de instalación; no certifica seguridad."""
import hashlib, json, os, sqlite3, time
from pathlib import Path
from motor import ROOT, Index, URL, requests

TIMEOUT=1800

def expired(last, now):
    return now-last >= TIMEOUT

def safe_excel(ws):
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value,str) and cell.value.startswith(('=','+','-','@')):
                cell.data_type='s'

def health(root=ROOT):
    rows=json.loads((root/'indice.json').read_text(encoding='utf8'))
    names={r['file'] for r in rows}
    missing=sorted(n for n in names if not (root/'material'/n).is_file())
    return {'documentos indexados':len(names),'fragmentos':len(rows),'PDF faltantes':missing}

def fingerprint(root=ROOT):
    return hashlib.sha256((root/'indice.json').read_bytes()).hexdigest()

def render(st):
    st.subheader('Validación institucional · V11.0 Cloud')
    st.write(health()); st.caption('SHA-256 del índice: '+fingerprint())
    if os.getenv('AYED_BACKEND')=='groq': st.info('Modo externo Groq: comprobá con una consulta ficticia.')
    elif st.button('Comprobar servicio Ollama'):
        try:
            r=requests.get(URL+'/tags',timeout=5); r.raise_for_status()
            st.write([m['name'] for m in r.json()['models']])
        except Exception as e: st.error(str(e))
    st.warning('Prototipo piloto. No habilitar acceso público sin HTTPS, revisión de seguridad y autorización institucional.')
    for name in ['MANUAL_V10.md','PROTOCOLO_PILOTO.md']:
        st.download_button(name,(ROOT/name).read_bytes(),name,key='doc10'+name)
