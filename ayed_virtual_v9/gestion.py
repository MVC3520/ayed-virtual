import sqlite3, hashlib, secrets, hmac
from pathlib import Path
DB=Path(__file__).parent/'gestion_v5.db'
def connect():
 c=sqlite3.connect(DB,timeout=15); c.execute('PRAGMA foreign_keys=ON'); return c
def init():
 with connect() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS comisiones(nombre TEXT PRIMARY KEY); CREATE TABLE IF NOT EXISTS usuarios(nombre TEXT PRIMARY KEY, salt TEXT NOT NULL, clave TEXT NOT NULL, rol TEXT NOT NULL, comision TEXT REFERENCES comisiones(nombre)); CREATE TABLE IF NOT EXISTS actividad(id TEXT PRIMARY KEY, usuario TEXT REFERENCES usuarios(nombre), modalidad TEXT, tema TEXT, segundos REAL, retenida INTEGER, fecha TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS diagnostico(usuario TEXT REFERENCES usuarios(nombre), aciertos INTEGER, total INTEGER, fecha TEXT DEFAULT CURRENT_TIMESTAMP);''')
def digest(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600000).hex()
def create(name,password,role,group=None):
 if not name.strip() or len(password)<10 or role not in ('docente','estudiante'): raise ValueError('Usuario válido y contraseña de al menos 10 caracteres requeridos')
 salt=secrets.token_hex(16)
 with connect() as c: c.execute('INSERT INTO usuarios VALUES(?,?,?,?,?)',(name.strip(),salt,digest(password,salt),role,group))
def login(name,password):
 with connect() as c: row=c.execute('SELECT salt,clave,rol,comision FROM usuarios WHERE nombre=?',(name,)).fetchone()
 if row and hmac.compare_digest(digest(password,row[0]),row[1]): return (name,row[2],row[3])
def has_teacher():
 with connect() as c: return bool(c.execute("SELECT 1 FROM usuarios WHERE rol='docente'").fetchone())

def bootstrap(name,password):
 if not name.strip() or len(password)<10: raise ValueError('Usuario y contraseña de al menos 10 caracteres requeridos')
 salt=secrets.token_hex(16); hashed=digest(password,salt)
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  if c.execute("SELECT 1 FROM usuarios WHERE rol='docente'").fetchone(): raise ValueError('Administrador ya creado')
  c.execute('INSERT INTO usuarios VALUES(?,?,?,?,?)',(name.strip(),salt,hashed,'docente',None))
