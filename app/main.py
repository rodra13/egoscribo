# -*- coding: utf-8 -*-
"""ErgoScribo — API FastAPI."""
import os
import re
import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import ergoscribo_analisis as analisis
import ergoscribo_figuras as figuras
import ergoscribo_ingles as ingles
from ergoscribo_silabas_rimas import clave_consonante, clave_asonante

VERSION = "0.1.0"

app = FastAPI(title="ErgoScribo", version=VERSION)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DATA_DIR = Path(os.environ.get("ERGOSCRIBO_DATA", "/data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

_SAFE = re.compile(r"[^A-Za-z0-9_\- ]")


def _clean(name: str) -> str:
    return _SAFE.sub("_", name.strip())[:100]


def _cargar_diccionario():
    dic = {"consonante": {}, "asonante": {}}
    path = Path(__file__).parent / "palabras.txt"
    if path.exists():
        for w in path.read_text(encoding="utf-8").split():
            w = w.strip().lower()
            if not w:
                continue
            dic["consonante"].setdefault(clave_consonante(w), set()).add(w)
            dic["asonante"].setdefault(clave_asonante(w), set()).add(w)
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
    path = Path(__file__).parent / "palabras.txt"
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
        elif wl == sin and sin not in NORM and len(sin) >= 4:
            best, best_d = None, 99
            for key in NORM:
                d = _levenshtein(sin, key)
                if d < best_d:
                    best_d, best = d, key
            maxd = 1 if len(sin) <= 5 else 2
            if best is not None and best_d <= maxd:
                out.append({"inicio": m.start(), "fin": m.end(), "palabra": w, "sugerencia": NORM[best]})
    return out


def _cargar_vocab_en():
    vocab = set()
    path = Path(__file__).parent / "palabras_en.txt"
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
        if not wl or wl in VOCAB_EN or len(wl) < 4:
            continue
        best, best_d = None, 99
        for key in VOCAB_EN:
            d = _levenshtein(wl, key)
            if d < best_d:
                best_d, best = d, key
        maxd = 1 if len(wl) <= 5 else 2
        if best is not None and best_d <= maxd:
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


class SongRequest(BaseModel):
    name: str
    content: str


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


def _rel(path: str) -> str:
    return (path or "").strip().strip("/")


def _resolve(rel: str) -> Path:
    base = DATA_DIR.resolve()
    p = (base / rel).resolve()
    if p != base and not str(p).startswith(str(base) + os.sep):
        raise HTTPException(status_code=400, detail="invalid path")
    return p


@app.get("/api/tree")
def notebook_tree():
    def walk(d: Path):
        out = []
        for c in sorted(d.iterdir(), key=lambda x: (x.is_file(), x.name.lower())):
            if c.name.startswith("."):
                continue
            if c.is_dir():
                out.append({"name": c.name, "type": "folder", "children": walk(c)})
            elif c.suffix.lower() == ".md":
                out.append({"name": c.stem, "type": "note", "path": str(c.relative_to(DATA_DIR))})
        return out
    return {"tree": walk(DATA_DIR)}


@app.post("/api/notes")
def save_note(req: NotaRequest):
    rel = _rel(req.path)
    if not rel or not rel.endswith(".md"):
        raise HTTPException(status_code=400, detail="path must end with .md")
    p = _resolve(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(req.content, encoding="utf-8")
    return {"ok": True, "path": rel}


@app.get("/api/notes")
def load_note(path: str):
    rel = _rel(path)
    p = _resolve(rel)
    if not p.exists() or not p.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return {"path": rel, "name": p.stem, "content": p.read_text(encoding="utf-8")}


@app.delete("/api/notes")
def delete_note(path: str):
    p = _resolve(_rel(path))
    if p.exists() and p.is_file():
        p.unlink()
    return {"ok": True}


@app.post("/api/folders")
def create_folder(req: CarpetaRequest):
    rel = _rel(req.path)
    if not rel:
        raise HTTPException(status_code=400, detail="empty path")
    p = _resolve(rel)
    p.mkdir(parents=True, exist_ok=True)
    return {"ok": True, "path": rel}


@app.delete("/api/folders")
def delete_folder(path: str):
    rel = _rel(path)
    if not rel:
        raise HTTPException(status_code=400, detail="empty path")
    p = _resolve(rel)
    if p.exists() and p.is_dir() and p != DATA_DIR.resolve():
        shutil.rmtree(p)
    return {"ok": True}


@app.post("/api/notes/move")
def move_note(req: MoverNotaRequest):
    src = _resolve(_rel(req.de))
    dst = _resolve(_rel(req.a))
    if not src.exists() or not src.is_file():
        raise HTTPException(status_code=404, detail="not found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return {"ok": True, "from": _rel(req.de), "to": _rel(req.a)}


@app.post("/api/folders/rename")
def rename_folder(req: MoverNotaRequest):
    src = _resolve(_rel(req.de))
    dst = _resolve(_rel(req.a))
    if not src.exists() or not src.is_dir():
        raise HTTPException(status_code=404, detail="not found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return {"ok": True, "from": _rel(req.de), "to": _rel(req.a)}


@app.get("/api/notes/export")
def export_notes():
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(DATA_DIR.rglob("*.md")):
            z.write(p, arcname=str(p.relative_to(DATA_DIR)))
    buf.seek(0)
    return Response(
        content=buf.read(),
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="ergoscribo-notas.zip"'}
    )


@app.get("/api/songs")
def list_songs():
    songs = []
    for p in sorted(DATA_DIR.glob("*.md")):
        songs.append({"name": p.stem, "modified": p.stat().st_mtime})
    return {"songs": songs}


@app.post("/api/songs")
def save_song(req: SongRequest):
    name = _clean(req.name)
    if not name:
        raise HTTPException(status_code=400, detail="invalid name")
    (DATA_DIR / f"{name}.md").write_text(req.content, encoding="utf-8")
    return {"ok": True, "name": name}


@app.get("/api/songs/{name}")
def load_song(name: str):
    name = _clean(name)
    p = DATA_DIR / f"{name}.md"
    if not p.exists():
        raise HTTPException(status_code=404, detail="not found")
    return {"name": name, "content": p.read_text(encoding="utf-8")}


@app.delete("/api/songs/{name}")
def delete_song(name: str):
    name = _clean(name)
    p = DATA_DIR / f"{name}.md"
    if p.exists():
        p.unlink()
    return {"ok": True}


def _frontend_dir() -> Path:
    docker_dir = Path("/frontend")
    if docker_dir.exists():
        return docker_dir
    return Path(__file__).resolve().parent.parent / "frontend"


app.mount("/", StaticFiles(directory=str(_frontend_dir()), html=True), name="frontend")
