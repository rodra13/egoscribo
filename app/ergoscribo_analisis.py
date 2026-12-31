# -*- coding: utf-8 -*-
"""
ErgoScribo — análisis de verso completo y esquema de rima (v0.1)
===============================================================

Depende de: ergoscribo_silabas_rimas.py

API:
  extraer_palabras(verso)          -> lista de palabras (sin signos)
  palabra_final(verso)             -> última palabra del verso
  tipo_acento(palabra)             -> 'aguda' | 'llana' | 'esdrújula'
  silabas_metricas(verso)          -> sílabas con compensación final
  clasificar_metrica(n)            -> 'octosílabo', 'endecasílabo', ...
  esquema_rima(versos, modo)       -> ['A','B','A','B']  (consonante/asonante)
  analizar(texto)                  -> estructura por estrofas con todo
  formatear(resultado)             -> texto legible
"""

import re
from collections import Counter

from ergoscribo_silabas_rimas import (
    silabear, silaba_tonica, contar_silabas_verso,
    clave_consonante, clave_asonante, indice_vocal_tonica,
)

_PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")

_METRICA = {
    4: "tetrasílabo", 5: "pentasílabo", 6: "hexasílabo", 7: "heptasílabo",
    8: "octosílabo", 9: "eneasílabo", 10: "decasílabo", 11: "endecasílabo",
    12: "dodecasílabo", 13: "tridecasílabo", 14: "alejandrino",
}


def extraer_palabras(verso):
    return _PALABRA.findall(verso)


def palabra_final(verso):
    ws = extraer_palabras(verso)
    return ws[-1] if ws else ""


def tipo_acento(palabra):
    sil = silabear(palabra)
    ti = silaba_tonica(palabra)
    if ti == len(sil) - 1:
        return "aguda"
    if ti == len(sil) - 2:
        return "llana"
    return "esdrújula"


def silabas_metricas(verso):
    n = contar_silabas_verso(verso, sinalefa=True)
    pf = palabra_final(verso)
    if pf:
        ta = tipo_acento(pf)
        if ta == "aguda":
            n += 1
        elif ta == "esdrújula":
            n -= 1
    return n


def clasificar_metrica(n):
    return _METRICA.get(n, f"{n} sílabas")


def _letra(i):
    """0 -> A, 1 -> B, ..., 25 -> Z, 26 -> AA, ..."""
    s, i = "", i + 1
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def esquema_rima(versos, modo="consonante"):
    letras, mapa, n = [], {}, 0
    for v in versos:
        pf = palabra_final(v)
        if not pf:
            letras.append(None)
            continue
        clave = clave_consonante(pf) if modo == "consonante" else clave_asonante(pf)
        if clave not in mapa:
            mapa[clave] = _letra(n)
            n += 1
        letras.append(mapa[clave])
    return letras


def _es_cabecera(linea):
    return linea.startswith("[") and linea.endswith("]")


def analizar(texto):
    estrofas, bloque, cabecera = [], [], None
    for linea_raw in texto.splitlines():
        linea = linea_raw.strip()
        if not linea:
            if bloque:
                estrofas.append((cabecera, bloque))
                bloque, cabecera = [], None
            continue
        if _es_cabecera(linea):
            cabecera = linea
            continue
        bloque.append(linea)
    if bloque:
        estrofas.append((cabecera, bloque))

    resultado = []
    for cab, versos in estrofas:
        cons = esquema_rima(versos, "consonante")
        ason = esquema_rima(versos, "asonante")
        info = []
        for v, lc, la in zip(versos, cons, ason):
            pf = palabra_final(v)
            info.append({
                "texto": v,
                "palabra_final": pf,
                "silabas": contar_silabas_verso(v, sinalefa=True),
                "metricas": silabas_metricas(v),
                "clasificacion": clasificar_metrica(silabas_metricas(v)),
                "clave_cons": clave_consonante(pf) if pf else "",
                "clave_as": clave_asonante(pf) if pf else "",
                "letra_cons": lc,
                "letra_as": la,
            })
        resultado.append({
            "cabecera": cab,
            "versos": info,
            "esquema_cons": "".join(l for l in cons if l),
            "esquema_as": "".join(l for l in ason if l),
        })
    return resultado


def formatear(resultado):
    lineas = []
    for estrofa in resultado:
        if estrofa["cabecera"]:
            lineas.append(estrofa["cabecera"])
        for i, v in enumerate(estrofa["versos"], 1):
            lineas.append(
                f"  {i:>2}. {v['texto']}  "
                f"[{v['metricas']} ({v['clasificacion']}), rima {v['letra_cons']}]"
            )
        lineas.append(
            f"      esquema consonante: {estrofa['esquema_cons']}   "
            f"asonante: {estrofa['esquema_as']}"
        )
        lineas.append("")
    return "\n".join(lineas)


STOPWORDS = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al",
    "a", "o", "u", "y", "e", "en", "por", "para", "con", "sin", "sobre",
    "entre", "hasta", "desde", "que", "quien", "quién", "cual", "cuales",
    "cuáles", "se", "su", "sus", "mi", "mis", "tu", "tus", "le", "les", "lo",
    "me", "te", "nos", "os", "no", "si", "sí", "es", "son", "ser", "estar",
    "está", "están", "fue", "fui", "va", "voy", "ya", "tan", "más", "mas",
    "muy", "hay", "he", "ha", "han", "este", "esta", "esto", "ese", "esa",
    "eso", "aquel", "aquella", "pero", "pues", "ni", "como", "cómo",
    "cuando", "donde", "porque", "aún", "aun", "también", "tambien",
}


def analizar_editor(texto):
    """Análisis por líneas y palabras para resaltar rimas en tiempo real."""
    lineas = texto.split("\n")
    n = len(lineas)

    tipos = []
    for ln in lineas:
        s = ln.strip()
        if s == "":
            tipos.append("vacia")
        elif s.startswith("[") and s.endswith("]"):
            tipos.append("header")
        else:
            tipos.append("verso")

    palabras_linea = [[] for _ in range(n)]
    for i in range(n):
        if tipos[i] != "verso":
            continue
        for m in _PALABRA.finditer(lineas[i]):
            w = m.group(0)
            if w.lower() in STOPWORDS:
                continue
            palabras_linea[i].append((m.start(), m.end(), w))

    grupos_por_linea = [{} for _ in range(n)]
    i = 0
    while i < n:
        if tipos[i] != "verso":
            i += 1
            continue
        j = i
        palabras = []
        while j < n and tipos[j] == "verso":
            for (s, e, w) in palabras_linea[j]:
                palabras.append((j, s, e, w))
            j += 1
        claves = [clave_consonante(w) for (_, s, e, w) in palabras]
        cnt = Counter(claves)
        gmap, gid = {}, 0
        for cl in claves:
            if cnt[cl] >= 2 and cl not in gmap:
                gmap[cl] = gid
                gid += 1
        for (li, s, e, w), cl in zip(palabras, claves):
            grupos_por_linea[li][s] = gmap.get(cl, -1)
        i = j

    res = []
    for i in range(n):
        if tipos[i] != "verso":
            res.append({"es_header": tipos[i] == "header", "silabas": None, "palabras": []})
            continue
        pals = []
        for (s, e, w) in palabras_linea[i]:
            pals.append({
                "inicio": s,
                "fin": e,
                "inicio_tonica": s + indice_vocal_tonica(w),
                "grupo": grupos_por_linea[i].get(s, -1),
            })
        res.append({
            "es_header": False,
            "silabas": contar_silabas_verso(lineas[i], sinalefa=True),
            "palabras": pals,
        })
    return {"lineas": res}
