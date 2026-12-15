"""Versioned teacher policy; data only, never execute imported examples."""
import ast,json,os,tempfile,threading,datetime
from pathlib import Path
ROOT=Path(__file__).parent
PATH=Path(os.getenv('AYED_NORMATIVA',str(ROOT/'normativa_ayed.json')))
LOCK=threading.RLock()
def load():
    return json.loads(PATH.read_text(encoding='utf8'))
def save_rule(text,actor,ident=None):
    text=text.strip()
    if not text or len(text)>500: raise ValueError('Regla vacía o superior a 500 caracteres')
    with LOCK:
        d=load(); old=None
        if ident:
            r=next(r for r in d['reglas'] if r['id']==ident); old=r.copy(); r['texto']=text
        else:
            ident='NOR-%03d'%(max(int(r['id'].split('-')[1]) for r in d['reglas'])+1)
            r={'id':ident,'texto':text,'activa':True,'origen':'Docente'}; d['reglas'].append(r)
        d['version']+=1; d['historial'].append({'version':d['version'],'fecha':datetime.datetime.now(datetime.timezone.utc).isoformat(),'actor':actor,'anterior':old,'nueva':r.copy()})
        atomic(d)
        return ident
def atomic(d):
    PATH.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=PATH.parent,delete=False) as f:
        json.dump(d,f,ensure_ascii=False,indent=2); name=f.name
    os.replace(name,PATH)
def prompt():
    return 'Normativa docente vigente (obligatoria):\n'+'\n'.join(r['id']+' '+r['texto'] for r in load()['reglas'] if r['activa'])
def patterns(task):
    d=json.loads((ROOT/'patrones_algoritmicos.json').read_text(encoding='utf8'))
    words=set(task.lower().replace('_',' ').split()); ranked=sorted(d,key=lambda k:len(words & set(k.split())),reverse=True)
    return '\n'.join(k+': '+d[k] for k in ranked[:5] if words & set(k.split()))
def check(code):
    errors=[]; t=ast.parse(code)
    for n in ast.walk(t):
        if isinstance(n,ast.Call):
            name=getattr(n.func,'attr',getattr(n.func,'id',''))
            if name=='truncate': errors.append('NOR-010: truncate no permitido')
            if name=='enumerate': errors.append('NOR-015: enumerate no permitido')
    return errors

def render(st,actor):
    st.subheader('Biblia Algorítmica · normativa docente')
    d=load(); st.caption(f"Versión {d['version']} · {len(d['reglas'])} reglas. Las nuevas reglas textuales orientan al modelo; no crean validadores AST automáticamente.")
    st.dataframe(d['reglas'])
    st.download_button('Exportar Biblia e historial',json.dumps(d,ensure_ascii=False,indent=2),'normativa_ayed.json')
    with st.form('norma25'):
        ident=st.selectbox('Regla',['Nueva']+[r['id'] for r in d['reglas']]); text=st.text_area('Texto completo de la regla',max_chars=500)
        if st.form_submit_button('Aprobar y registrar'):
            try: save_rule(text,actor,None if ident=='Nueva' else ident); st.rerun()
            except ValueError as e: st.error(str(e))
    st.write('Historial de cambios',d['historial'])
    st.download_button('Exportar patrones',(ROOT/'patrones_algoritmicos.json').read_bytes(),'patrones_algoritmicos.json')
    st.download_button('Exportar errores V24',(ROOT/'errores_historicos_v24.json').read_bytes(),'errores_historicos_v24.json')
    st.warning('Cloud: exportar después de cada cambio; usar AYED_NORMATIVA en almacenamiento persistente si está disponible.')
