# -*- coding: utf-8 -*-
"""ErgoScribo — API FastAPI."""
import os
import re
import shutil
import sqlite3
import hashlib
import secrets
import time
import base64
import hmac
import struct
from pathlib import Path

from fastapi import FastAPI, HTTPException, File, UploadFile, Header
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import ergoscribo_analisis as analisis
import ergoscribo_figuras as figuras
import ergoscribo_ingles as ingles
from ergoscribo_silabas_rimas import clave_consonante, clave_asonante

VERSION = "0.2.0"

app = FastAPI(title="ErgoScribo", version=VERSION)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DATA_DIR = Path(os.environ.get("ERGOSCRIBO_DATA", "/data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "ergoscribo.db"


def _init_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            lang TEXT NOT NULL DEFAULT 'en',
            totp_secret TEXT,
            totp_activo INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS settings (
            user_id INTEGER NOT NULL,
            key TEXT NOT NULL,
            value TEXT,
            PRIMARY KEY (user_id, key)
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            expires_at INTEGER NOT NULL
        );
    """)
    cols = [r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
    if 'lang' not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN lang TEXT NOT NULL DEFAULT 'en'")
    if 'totp_secret' not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN totp_secret TEXT")
    if 'totp_activo' not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN totp_activo INTEGER NOT NULL DEFAULT 0")
    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    h = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1)
    return f"scrypt${salt}${h.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt, hx = stored.split("$")
        if scheme != "scrypt":
            return False
        h = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1)
        return secrets.compare_digest(h.hex(), hx)
    except Exception:
        return False

def _pad_b32(s):
    return s + "=" * ((8 - len(s) % 8) % 8)


def _generar_secreto_totp() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _verificar_totp(secret: str, codigo: str) -> bool:
    try:
        if len(codigo) != 6 or not codigo.isdigit():
            return False
        clave = base64.b32decode(_pad_b32(secret))
        ahora = int(time.time()) // 30
        for i in (-1, 0, 1):
            contador = (ahora + i).to_bytes(8, "big")
            h = hmac.new(clave, contador, hashlib.sha1).digest()
            offset = h[-1] & 0x0F
            parte = struct.unpack(">I", h[offset:offset + 4])[0] & 0x7FFFFFFF
            if parte % 1000000 == int(codigo):
                return True
        return False
    except Exception:
        return False


_init_db()


class RegistroRequest(BaseModel):
    username: str
    email: str
    password: str
    lang: str = "en"


class LoginRequest(BaseModel):
    usuario: str
    password: str
    codigo: str = ""


class CambiarPasswordRequest(BaseModel):
    password_actual: str
    password_nueva: str


class CambiarEmailRequest(BaseModel):
    email: str
    password_actual: str


class EliminarCuentaRequest(BaseModel):
    password: str


class Desactivar2FARequest(BaseModel):
    password: str


class Codigo2FARequest(BaseModel):
    codigo: str


def _crear_sesion(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expira = int(time.time()) + 30 * 24 * 3600
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)", (token, user_id, expira))
    conn.commit()
    conn.close()
    return token


def _usuario_por_token(token: str):
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute(
        "SELECT u.id, u.username, u.email, u.lang, u.totp_activo, u.created_at FROM users u JOIN sessions s ON s.user_id = u.id WHERE s.token = ? AND s.expires_at > ?",
        (token, int(time.time()))
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "username": row[1], "email": row[2] or "", "lang": row[3] or "en", "dos_fa": bool(row[4]), "created_at": row[5] or ""}


@app.post("/api/auth/register")
def register(req: RegistroRequest):
    username = req.username.strip().lower()
    email = req.email.strip().lower()
    if len(username) < 3 or not req.password:
        raise HTTPException(status_code=400, detail="username (min 3) y password requeridos")
    if not all(c.isalnum() or c in "_-" for c in username):
        raise HTTPException(status_code=400, detail="username solo puede contener letras, números, guiones y guiones bajos")
    if not email or "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="email válido requerido")
    conn = sqlite3.connect(str(DB_PATH))
    if conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail="ese nombre de usuario ya existe")
    if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail="ese email ya existe")
    h = hash_password(req.password)
    cur = conn.execute("INSERT INTO users (username, email, password_hash, lang) VALUES (?, ?, ?, ?)", (username, email or None, h, req.lang))
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    token = _crear_sesion(user_id)
    return {"token": token, "user": {"id": user_id, "username": username, "email": email or "", "lang": req.lang}}


@app.post("/api/auth/login")
def login(req: LoginRequest):
    usuario = req.usuario.strip().lower()
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT id, username, email, lang, password_hash, totp_secret, totp_activo FROM users WHERE username = ? OR email = ?", (usuario, usuario)).fetchone()
    conn.close()
    if not row or not verify_password(req.password, row[4]):
        raise HTTPException(status_code=401, detail="credenciales inválidas")
    if row[6] and row[5]:
        if not req.codigo:
            return {"requiere_2fa": True}
        if not _verificar_totp(row[5], req.codigo):
            raise HTTPException(status_code=401, detail="código 2FA inválido")
    token = _crear_sesion(row[0])
    return {"token": token, "user": {"id": row[0], "username": row[1], "email": row[2] or "", "lang": row[3] or "en"}}


@app.get("/api/auth/me")
def auth_me(authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    return {"user": user}


@app.post("/api/auth/logout")
def logout(authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/auth/password")
def cambiar_password(req: CambiarPasswordRequest, authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not row or not verify_password(req.password_actual, row[0]):
        conn.close()
        raise HTTPException(status_code=401, detail="contraseña actual incorrecta")
    if len(req.password_nueva) < 6:
        conn.close()
        raise HTTPException(status_code=400, detail="la contraseña nueva debe tener al menos 6 caracteres")
    nuevo_hash = hash_password(req.password_nueva)
    conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (nuevo_hash, user["id"]))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/auth/email")
def cambiar_email(req: CambiarEmailRequest, authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not row or not verify_password(req.password_actual, row[0]):
        conn.close()
        raise HTTPException(status_code=401, detail="contraseña actual incorrecta")
    email = req.email.strip().lower()
    if not email or "@" not in email or "." not in email:
        conn.close()
        raise HTTPException(status_code=400, detail="email válido requerido")
    if conn.execute("SELECT 1 FROM users WHERE email = ? AND id != ?", (email, user["id"])).fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail="ese email ya está en uso")
    conn.execute("UPDATE users SET email = ? WHERE id = ?", (email, user["id"]))
    conn.commit()
    conn.close()
    return {"ok": True, "email": email}


@app.post("/api/auth/eliminar")
def eliminar_cuenta(req: EliminarCuentaRequest, authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not row or not verify_password(req.password, row[0]):
        conn.close()
        raise HTTPException(status_code=401, detail="contraseña incorrecta")
    conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
    conn.execute("DELETE FROM settings WHERE user_id = ?", (user["id"],))
    conn.execute("DELETE FROM users WHERE id = ?", (user["id"],))
    conn.commit()
    conn.close()
    notas_dir = DATA_DIR / "users" / user["username"] / "notes"
    if notas_dir.exists():
        shutil.rmtree(str(notas_dir))
    return {"ok": True}



@app.post("/api/auth/2fa/generar")
def generar_2fa(authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    secret = _generar_secreto_totp()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("UPDATE users SET totp_secret = ?, totp_activo = 0 WHERE id = ?", (secret, user["id"]))
    conn.commit()
    conn.close()
    return {"secret": secret}


@app.post("/api/auth/2fa/confirmar")
def confirmar_2fa(req: Codigo2FARequest, authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT totp_secret FROM users WHERE id = ?", (user["id"],)).fetchone()
    conn.close()
    if not row or not row[0]:
        raise HTTPException(status_code=400, detail="no hay secreto pendiente")
    if not _verificar_totp(row[0], req.codigo):
        raise HTTPException(status_code=401, detail="código 2FA inválido")
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("UPDATE users SET totp_activo = 1 WHERE id = ?", (user["id"],))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/auth/2fa/desactivar")
def desactivar_2fa(req: Desactivar2FARequest, authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not row or not verify_password(req.password, row[0]):
        conn.close()
        raise HTTPException(status_code=401, detail="contraseña incorrecta")
    conn.execute("UPDATE users SET totp_secret = NULL, totp_activo = 0 WHERE id = ?", (user["id"],))
    conn.commit()
    conn.close()
    return {"ok": True}


def _cargar_diccionario():
    dic = {"consonante": {}, "asonante": {}}
    path = Path(__file__).parent / "palabras.txt"
    if path.exists():
        for w in path.read_text(encoding="utf-8").split():
            w = w.strip().lower()
            if not w:
                continue
            try:
                dic["consonante"].setdefault(clave_consonante(w), set()).add(w)
                dic["asonante"].setdefault(clave_asonante(w), set()).add(w)
            except Exception:
                continue
    for modo in dic:
        for k in dic[modo]:
            dic[modo][k] = sorted(dic[modo][k])
    return dic


DICCIONARIO = _cargar_diccionario()


def _cargar_diccionario_en():
    dic = {"consonante": {}, "asonante": {}}
    path = Path(__file__).parent / "palabras_en.txt"
    if path.exists():
        for w in path.read_text(encoding="utf-8").split():
            w = w.strip().lower()
            if not w:
                continue
            dic["consonante"].setdefault(ingles.clave_consonante(w), set()).add(w)
            dic["asonante"].setdefault(ingles.clave_asonante(w), set()).add(w)
    for modo in dic:
        for k in dic[modo]:
            dic[modo][k] = sorted(dic[modo][k])
    return dic


DICCIONARIO_EN = _cargar_diccionario_en()


def _sin_tildes(s):
    return (s.replace("á", "a").replace("é", "e").replace("í", "i")
             .replace("ó", "o").replace("ú", "u").replace("ü", "u"))


def _levenshtein(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _cargar_corrector():
    tildes = {}
    norm = {}
    path = Path(__file__).parent / "palabras_corrector.txt"
    if path.exists():
        for w in path.read_text(encoding="utf-8").split():
            w = w.strip().lower()
            if not w:
                continue
            sin = _sin_tildes(w)
            if sin != w:
                tildes.setdefault(sin, set()).add(w)
                norm[sin] = w
            elif sin not in norm:
                norm[sin] = w
    for k in tildes:
        tildes[k] = sorted(tildes[k])
    return tildes, norm


TILDES, NORM = _cargar_corrector()


def detectar_tildes(texto):
    out = []
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", texto):
        w = m.group(0)
        wl = w.lower()
        sin = _sin_tildes(wl)
        if wl == sin and sin in TILDES:
            out.append({"inicio": m.start(), "fin": m.end(), "palabra": w, "sugerencia": TILDES[sin][0]})
        elif wl == sin and sin not in NORM and len(sin) >= 5:
            best, best_d = None, 99
            for key in NORM:
                d = _levenshtein(sin, key)
                if d < best_d:
                    best_d, best = d, key
            if best is not None and best_d <= 1:
                out.append({"inicio": m.start(), "fin": m.end(), "palabra": w, "sugerencia": NORM[best]})
    return out


def _cargar_vocab_en():
    vocab = set()
    path = Path(__file__).parent / "palabras_en_corrector.txt"
    if path.exists():
        for w in path.read_text(encoding="utf-8").split():
            w = w.strip().lower()
            if w:
                vocab.add(w)
    return vocab


VOCAB_EN = _cargar_vocab_en()


def detectar_correcciones_en(texto):
    out = []
    for m in re.finditer(r"[A-Za-z']+", texto):
        w = m.group(0)
        wl = re.sub(r"[^a-z]", "", w.lower())
        if not wl or wl in VOCAB_EN or len(wl) < 5:
            continue
        best, best_d = None, 99
        for key in VOCAB_EN:
            d = _levenshtein(wl, key)
            if d < best_d:
                best_d, best = d, key
        if best is not None and best_d <= 1:
            out.append({"inicio": m.start(), "fin": m.end(), "palabra": w, "sugerencia": best})
    return out


class TextoRequest(BaseModel):
    texto: str
    idioma: str = "es"


class NotaRequest(BaseModel):
    path: str
    content: str = ""


class CarpetaRequest(BaseModel):
    path: str


class MoverNotaRequest(BaseModel):
    de: str
    a: str


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "ErgoScribo", "version": VERSION, "data_dir": str(DATA_DIR)}


@app.get("/api/version")
def version():
    return {"current": VERSION}


@app.post("/api/analizar")
def analizar_endpoint(req: TextoRequest):
    if req.idioma == "en":
        return {"estrofas": ingles.analizar(req.texto)}
    return {"estrofas": analisis.analizar(req.texto)}


@app.post("/api/analizar_editor")
def analizar_editor_endpoint(req: TextoRequest):
    if req.idioma == "en":
        result = ingles.analizar_editor(req.texto)
        lineas = req.texto.split("\n")
        for idx, lin in enumerate(result["lineas"]):
            if lin.get("silabas") is not None and idx < len(lineas):
                pf = ingles.palabra_final(lineas[idx])
                lin["ultima"] = pf
                lin["clave_cons"] = ingles.clave_consonante(pf) if pf else ""
                lin["clave_as"] = ingles.clave_asonante(pf) if pf else ""
        result["figuras"] = ingles.detectar_figuras(req.texto)
        result["tildes"] = detectar_correcciones_en(req.texto)
        return result
    result = analisis.analizar_editor(req.texto)
    lineas = req.texto.split("\n")
    for idx, lin in enumerate(result["lineas"]):
        if lin.get("silabas") is not None and idx < len(lineas):
            pf = analisis.palabra_final(lineas[idx])
            lin["ultima"] = pf
            lin["clave_cons"] = clave_consonante(pf) if pf else ""
            lin["clave_as"] = clave_asonante(pf) if pf else ""
    result["figuras"] = figuras.detectar_figuras(req.texto)
    result["tildes"] = detectar_tildes(req.texto)
    return result


@app.get("/api/rimas_diccionario")
def rimas_diccionario(idioma: str = "es"):
    return DICCIONARIO_EN if idioma == "en" else DICCIONARIO


@app.get("/api/rimas_palabra")
def rimas_palabra(palabra: str, idioma: str = "es"):
    w = (palabra or "").strip().lower()
    if not w:
        return {"palabra": w, "rimas": []}
    if idioma == "en":
        cl = ingles.clave_consonante(w)
        dic = DICCIONARIO_EN
    else:
        cl = clave_consonante(w)
        dic = DICCIONARIO
    rimas = sorted(x for x in dic["consonante"].get(cl, []) if x != w)
    return {"palabra": w, "rimas": rimas}


def _rel(path: str) -> str:
    return (path or "").strip().strip("/")


def _base_notas(authorization: str) -> Path:
    token = authorization.replace("Bearer ", "").strip()
    user = _usuario_por_token(token) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="no autorizado")
    base = DATA_DIR / "users" / user["username"] / "notes"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _resolve(rel: str, base: Path = None) -> Path:
    base = (base or DATA_DIR).resolve()
    p = (base / rel).resolve()
    if p != base and not str(p).startswith(str(base) + os.sep):
        raise HTTPException(status_code=400, detail="invalid path")
    return p


@app.get("/api/tree")
def notebook_tree(authorization: str = Header(default="")):
    base = _base_notas(authorization)
    def walk(d: Path):
        out = []
        for c in sorted(d.iterdir(), key=lambda x: (x.is_file(), x.name.lower())):
            if c.name.startswith("."):
                continue
            if c.is_dir():
                out.append({"name": c.name, "type": "folder", "children": walk(c)})
            elif c.suffix.lower() == ".md":
                out.append({"name": c.stem, "type": "note", "path": str(c.relative_to(base))})
        return out
    return {"tree": walk(base)}


@app.post("/api/notes")
def save_note(req: NotaRequest, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    rel = _rel(req.path)
    if not rel or not rel.endswith(".md"):
        raise HTTPException(status_code=400, detail="path must end with .md")
    p = _resolve(rel, base)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(req.content, encoding="utf-8")
    return {"ok": True, "path": rel}


@app.get("/api/notes")
def load_note(path: str, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    rel = _rel(path)
    p = _resolve(rel, base)
    if not p.exists() or not p.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return {"path": rel, "name": p.stem, "content": p.read_text(encoding="utf-8")}


@app.delete("/api/notes")
def delete_note(path: str, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    p = _resolve(_rel(path), base)
    if p.exists() and p.is_file():
        p.unlink()
    return {"ok": True}


@app.post("/api/folders")
def create_folder(req: CarpetaRequest, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    rel = _rel(req.path)
    if not rel:
        raise HTTPException(status_code=400, detail="empty path")
    p = _resolve(rel, base)
    p.mkdir(parents=True, exist_ok=True)
    return {"ok": True, "path": rel}


@app.delete("/api/folders")
def delete_folder(path: str, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    rel = _rel(path)
    if not rel:
        raise HTTPException(status_code=400, detail="empty path")
    p = _resolve(rel, base)
    if p.exists() and p.is_dir() and p != base:
        shutil.rmtree(p)
    return {"ok": True}


@app.post("/api/notes/move")
def move_note(req: MoverNotaRequest, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    src = _resolve(_rel(req.de), base)
    dst = _resolve(_rel(req.a), base)
    if not src.exists() or not src.is_file():
        raise HTTPException(status_code=404, detail="not found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return {"ok": True, "from": _rel(req.de), "to": _rel(req.a)}


@app.post("/api/folders/rename")
def rename_folder(req: MoverNotaRequest, authorization: str = Header(default="")):
    base = _base_notas(authorization)
    src = _resolve(_rel(req.de), base)
    dst = _resolve(_rel(req.a), base)
    if not src.exists() or not src.is_dir():
        raise HTTPException(status_code=404, detail="not found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return {"ok": True, "from": _rel(req.de), "to": _rel(req.a)}


@app.get("/api/notes/export")
def export_notes(authorization: str = Header(default="")):
    import io
    import zipfile
    base = _base_notas(authorization)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(base.rglob("*.md")):
            z.write(p, arcname=str(p.relative_to(base)))
    buf.seek(0)
    return Response(
        content=buf.read(),
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="ergoscribo-notas.zip"'}
    )


@app.post("/api/notes/import")
async def import_notes(files: list[UploadFile] = File(...), authorization: str = Header(default="")):
    import io
    import zipfile
    base = _base_notas(authorization).resolve()
    importados = 0

    def a_md(nombre):
        if nombre.lower().endswith(".txt"):
            return nombre[:-4] + ".md"
        return nombre

    for f in files:
        nombre = Path(f.filename or "").name
        if not nombre:
            continue
        data = await f.read()
        low = nombre.lower()
        if low.endswith(".zip"):
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    for info in z.infolist():
                        if info.is_dir() or info.filename.startswith("__MACOSX"):
                            continue
                        if not info.filename.lower().endswith((".md", ".txt")):
                            continue
                        rel = a_md(info.filename.replace("\\", "/"))
                        p = (base / rel).resolve()
                        if p != base and not str(p).startswith(str(base) + os.sep):
                            continue
                        p.parent.mkdir(parents=True, exist_ok=True)
                        p.write_bytes(z.read(info.filename))
                        importados += 1
            except Exception:
                continue
        elif low.endswith((".md", ".txt")):
            p = base / a_md(nombre)
            p.write_bytes(data)
            importados += 1
    return {"ok": True, "importados": importados}


def _frontend_dir() -> Path:
    docker_dir = Path("/frontend")
    if docker_dir.exists():
        return docker_dir
    return Path(__file__).resolve().parent.parent / "frontend"


app.mount("/", StaticFiles(directory=str(_frontend_dir()), html=True), name="frontend")
