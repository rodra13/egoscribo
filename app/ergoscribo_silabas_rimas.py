# -*- coding: utf-8 -*-
"""
ErgoScribo — motor de sílabas y rima para español (prototipo v0.3)
=================================================================

API:
  silabear(palabra)                 -> ['ca','nción']
  silaba_tonica(palabra)            -> índice 0-based
  contar_silabas_palabra(palabra)   -> int
  contar_silabas_verso(verso, ...)  -> int (sinalefa opcional)
  clave_consonante(palabra)         -> 'on'
  clave_asonante(palabra)           -> 'o'
  tipo_rima(a, b)                   -> 'consonante' | 'asonante' | None
  indice_vocal_tonica(palabra)      -> índice de la vocal tónica
  buscar_rimas(palabra, vocab, ...) -> [palabras]

Limitaciones conocidas (v0.2):
  * Fonética simplificada (seseo; v->b; c/z->s; g/j; x->ks; h muda).
  * Tónica sin tilde deducida por regla ortográfica (n/s/vocal -> llana).
  * 'tl'/'dl' según criterio castellano (at-las).
  * Sin diccionario: buscar_rimas necesita un vocabulario externo.
"""

VOCALES = "aeiouáéíóúü"
FUERTES = "aeoáéó"
ACENTO_DEBIL = "íú"


def _es_hiato(a, b):
    a = "u" if a == "ü" else ("i" if a == "y" else a)
    b = "u" if b == "ü" else ("i" if b == "y" else b)
    if b in ACENTO_DEBIL:
        return True
    if a in ACENTO_DEBIL:
        return True
    if a in FUERTES and b in FUERTES:
        return True
    return False


def _es_onset(a, b):
    if b == "l":
        return a in "pbcfg"
    if b == "r":
        return a in "pbcfgtd"
    return False


def _tokenizar(p):
    p = p.strip().lower()
    tokens = []
    i, n = 0, len(p)
    while i < n:
        c = p[i]
        inicio = i
        if c in VOCALES:
            tokens.append(("V", c, inicio)); i += 1; continue
        if c == "y":
            tokens.append(("V" if i == n - 1 else "C", "y", inicio)); i += 1; continue
        if c == "q":
            tokens.append(("C", "qu", inicio)); i += 1
            if i < n and p[i] == "u":
                i += 1
            continue
        if c == "g":
            if i + 1 < n and p[i + 1] == "u" and i + 2 < n and p[i + 2] in "ei":
                tokens.append(("C", "gu", inicio)); i += 2
                continue
            tokens.append(("C", "g", inicio)); i += 1
            continue
        if c == "c":
            if i + 1 < n and p[i + 1] == "h":
                tokens.append(("C", "ch", inicio)); i += 2
                continue
            tokens.append(("C", "c", inicio)); i += 1
            continue
        if c == "l":
            if i + 1 < n and p[i + 1] == "l":
                tokens.append(("C", "ll", inicio)); i += 2
                continue
            tokens.append(("C", "l", inicio)); i += 1
            continue
        if c == "r":
            if i + 1 < n and p[i + 1] == "r":
                tokens.append(("C", "rr", inicio)); i += 2
                continue
            tokens.append(("C", "r", inicio)); i += 1
            continue
        tokens.append(("C", c, inicio)); i += 1
    return tokens


def _dividir_vocales_tokens(toks):
    grupos, cur = [], [toks[0]]
    for t in toks[1:]:
        if _es_hiato(cur[-1][1], t[1]):
            grupos.append(cur); cur = [t]
        else:
            cur.append(t)
    grupos.append(cur)
    return grupos


def _dividir_consonantes(run):
    if len(run) <= 1:
        return [], run
    a, b = run[-2][1], run[-1][1]
    if _es_onset(a, b):
        return run[:-2], [run[-2], run[-1]]
    return run[:-1], [run[-1]]


def _silabear_tokens(palabra):
    tokens = _tokenizar(palabra)
    runs = []
    for t in tokens:
        if runs and runs[-1][0] == t[0]:
            runs[-1][1].append(t)
        else:
            runs.append([t[0], [t]])
    silabas, pendientes = [], []
    for tipo, toks in runs:
        if tipo == "C":
            pendientes.extend(toks)
        else:
            for j, grupo in enumerate(_dividir_vocales_tokens(toks)):
                if j == 0:
                    coda, onset = _dividir_consonantes(pendientes)
                    if silabas:
                        silabas[-1].extend(coda)
                    silabas.append(onset + grupo)
                else:
                    silabas.append(grupo)
                pendientes = []
    if pendientes and silabas:
        silabas[-1].extend(pendientes)
    return silabas


def silabear(palabra):
    return ["".join(t[1] for t in s) for s in _silabear_tokens(palabra)]


def _silaba_tonica_index(palabra, sil):
    if not sil:
        return 0
    if len(sil) == 1:
        return 0
    for i, s in enumerate(sil):
        if any(c in "áéíóú" for c in "".join(t[1] for t in s)):
            return i
    p = palabra.strip().lower()
    if p[-1] in VOCALES or p[-1] in "ns":
        return len(sil) - 2
    return len(sil) - 1


def silaba_tonica(palabra):
    return _silaba_tonica_index(palabra, _silabear_tokens(palabra))


def _vocal_tonica_silaba(silaba_str):
    vocales = [c for c in silaba_str if c in VOCALES]
    if not vocales:
        return silaba_str[0] if silaba_str else "a"
    for c in vocales:
        if c in "áéíóú":
            return c
    fuertes = [c for c in vocales if c in "aeo"]
    if fuertes:
        return fuertes[-1]
    return vocales[-1]


def indice_vocal_tonica(palabra):
    """Índice (en la palabra) donde empieza la vocal tónica."""
    p = palabra.strip().lower()
    sil = _silabear_tokens(p)
    if not sil:
        return 0
    ti = _silaba_tonica_index(p, sil)
    silaba = sil[ti]
    vt = _vocal_tonica_silaba("".join(t[1] for t in silaba))
    for t in silaba:
        if t[0] == "V" and t[1] == vt:
            return t[2]
    return silaba[0][2]


def _sufijo_desde_tonica(palabra):
    p = palabra.strip().lower()
    return p[indice_vocal_tonica(p):]


def _transcribir(txt):
    out, i, n = [], 0, len(txt)
    while i < n:
        c = txt[i]
        if c == "h":
            i += 1; continue
        if c in "áéíóú":
            c = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u"}[c]
        if c == "ü":
            c = "u"
        if c in "aeiou":
            out.append(c); i += 1; continue
        if c == "c":
            if i + 1 < n and txt[i + 1] == "h":
                out.append("ch"); i += 2; continue
            if i + 1 < n and txt[i + 1] in "ei":
                out.append("s"); i += 1; continue
            out.append("k"); i += 1; continue
        if c == "z":
            out.append("s"); i += 1; continue
        if c == "g":
            if i + 1 < n and txt[i + 1] in "ei":
                out.append("j"); i += 1; continue
            if i + 1 < n and txt[i + 1] == "u" and i + 2 < n and txt[i + 2] in "ei":
                out.append("g"); i += 2; continue
            out.append("g"); i += 1; continue
        if c == "q":
            out.append("k"); i += 1
            if i < n and txt[i] == "u":
                i += 1
            continue
        if c == "j":
            out.append("j"); i += 1; continue
        if c == "v":
            out.append("b"); i += 1; continue
        if c == "x":
            out.append("ks"); i += 1; continue
        if c == "r":
            if i + 1 < n and txt[i + 1] == "r":
                out.append("rr"); i += 2; continue
            out.append("r"); i += 1; continue
        if c == "l":
            if i + 1 < n and txt[i + 1] == "l":
                out.append("y"); i += 2; continue
            out.append("l"); i += 1; continue
        if c == "y":
            out.append("y"); i += 1; continue
        if c == "w":
            out.append("u"); i += 1; continue
        out.append(c); i += 1
    return "".join(out)


def clave_consonante(palabra):
    return _transcribir(_sufijo_desde_tonica(palabra))


def clave_asonante(palabra):
    return "".join(c for c in clave_consonante(palabra) if c in "aeiou")


def tipo_rima(a, b):
    a, b = a.strip().lower(), b.strip().lower()
    if a == b:
        return None
    if clave_consonante(a) == clave_consonante(b):
        return "consonante"
    if clave_asonante(a) == clave_asonante(b):
        return "asonante"
    return None


def contar_silabas_palabra(p):
    return len(silabear(p))


def _empieza_vocal(p):
    p = p.strip().lower()
    if not p:
        return False
    if p[0] in VOCALES:
        return True
    return p[0] == "h" and len(p) > 1 and p[1] in VOCALES


def _termina_vocal(p):
    p = p.strip().lower()
    if not p:
        return False
    return p[-1] in VOCALES or p[-1] == "y"


def contar_silabas_verso(verso, sinalefa=True):
    palabras = [p for p in verso.strip().split() if p]
    total = sum(contar_silabas_palabra(p) for p in palabras)
    if sinalefa:
        for i in range(len(palabras) - 1):
            if _termina_vocal(palabras[i]) and _empieza_vocal(palabras[i + 1]):
                total -= 1
    return total


def buscar_rimas(palabra, vocabulario, tipo="consonante"):
    return [w for w in vocabulario if tipo_rima(palabra, w) == tipo]
