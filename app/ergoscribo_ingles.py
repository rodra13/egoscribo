# -*- coding: utf-8 -*-
"""ErgoScribo — English syllable, rhyme and literary-device engine (heuristic)."""
import re
from collections import Counter

VOWELS = "aeiouy"
_PALABRA = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "to", "of", "in", "on", "at", "for",
    "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "am",
    "it", "its", "this", "that", "these", "those", "i", "you", "he", "she", "we",
    "they", "me", "him", "her", "us", "them", "my", "your", "his", "our", "their",
    "do", "does", "did", "have", "has", "had", "not", "no", "yes", "so", "if",
    "then", "than", "when", "where", "why", "how", "can", "will", "would",
    "could", "should", "may", "might", "just", "like", "up", "down", "out",
    "over", "under", "all", "some", "any", "every", "one", "two", "there",
    "here", "what", "who", "whom", "which",
}

def _solo_letras(p):
    return re.sub(r"[^a-z]", "", p.strip().lower())

def contar_silabas_palabra(p):
    w = _solo_letras(p)
    if not w:
        return 0
    if w.endswith("es") and len(w) > 3 and w[-3] not in "sxz" and w[-3] not in VOWELS:
        w = w[:-2] + "s"
    if w.endswith("e") and len(w) > 2 and not w.endswith("le") and w[-2] not in VOWELS:
        w = w[:-1]
    if w.endswith("ed") and len(w) > 2 and w[-3] not in "td":
        w = w[:-2] + "d"
    n = 0
    prev = False
    for ch in w:
        v = ch in VOWELS
        if v and not prev:
            n += 1
        prev = v
    return max(1, n)

def contar_silabas_verso(verso):
    return sum(contar_silabas_palabra(p) for p in _PALABRA.findall(verso))

def indice_vocal_tonica(p):
    w = p.strip().lower()
    letters = list(w)
    if len(letters) > 2 and letters[-1] == "e" and not w.endswith("le") and letters[-2] not in VOWELS:
        letters[-1] = "."
    idx = -1
    prev = False
    for i, ch in enumerate(letters):
        v = ch in VOWELS
        if v and not prev:
            idx = i
        prev = v
    return idx if idx != -1 else 0

def _sufijo_desde_tonica(p):
    w = p.strip().lower()
    return _solo_letras(w[indice_vocal_tonica(w):])

def _fonetizar(s):
    s = (s.replace("tion", "shun").replace("sion", "shun")
           .replace("ph", "f").replace("gh", "").replace("ck", "k")
           .replace("qu", "kw").replace("x", "ks"))
    out = []
    for i, c in enumerate(s):
        if c == "c":
            nxt = s[i + 1] if i + 1 < len(s) else ""
            out.append("s" if nxt in "eiy" else "k")
        elif c == "g":
            nxt = s[i + 1] if i + 1 < len(s) else ""
            out.append("j" if nxt in "eiy" else "g")
        elif c == "y":
            out.append("i")
        else:
            out.append(c)
    return "".join(out)

def clave_consonante(p):
    return _fonetizar(_sufijo_desde_tonica(p))

def clave_asonante(p):
    return "".join(c for c in clave_consonante(p) if c in "aeiou")

def tipo_rima(a, b):
    a, b = _solo_letras(a), _solo_letras(b)
    if not a or not b or a == b:
        return None
    if clave_consonante(a) == clave_consonante(b):
        return "consonante"
    if clave_asonante(a) == clave_asonante(b):
        return "asonante"
    return None

def extraer_palabras(verso):
    return _PALABRA.findall(verso)

def palabra_final(verso):
    ws = extraer_palabras(verso)
    return ws[-1] if ws else ""

def _tipos(lineas):
    out = []
    for ln in lineas:
        s = ln.strip()
        if s == "":
            out.append("vacia")
        elif s.startswith("[") and s.endswith("]"):
            out.append("header")
        else:
            out.append("verso")
    return out

def analizar_editor(texto):
    lineas = texto.split("\n")
    n = len(lineas)
    tipos = _tipos(lineas)
    palabras_linea = [[] for _ in range(n)]
    for i in range(n):
        if tipos[i] != "verso":
            continue
        for m in _PALABRA.finditer(lineas[i]):
            w = m.group(0)
            if _solo_letras(w) in STOPWORDS:
                continue
            palabras_linea[i].append((m.start(), m.end(), w))

    estrofas, actual = [], []
    for i in range(n):
        if tipos[i] == "verso":
            actual.append(i)
        else:
            if actual:
                estrofas.append(actual)
                actual = []
    if actual:
        estrofas.append(actual)

    grupos_fin = [{} for _ in range(n)]
    grupos_int = [{} for _ in range(n)]

    for ids in estrofas:
        finales = []
        for i in ids:
            if palabras_linea[i]:
                s, e, w = palabras_linea[i][-1]
                finales.append((i, s, w))
        cnt = Counter(clave_consonante(w) for (_, _, w) in finales)
        gmap, gid = {}, 0
        for cl in cnt:
            if cnt[cl] >= 2:
                gmap[cl] = gid
                gid += 1
        for (i, s, w) in finales:
            grupos_fin[i][s] = gmap.get(clave_consonante(w), -1)

        internas = []
        for i in ids:
            pals = palabras_linea[i]
            if not pals:
                continue
            for (s, e, w) in pals[:-1]:
                if contar_silabas_palabra(_solo_letras(w)) >= 2 and len(clave_consonante(w)) >= 3:
                    internas.append((i, s, w))
        cnt2 = Counter(clave_consonante(w) for (_, _, w) in internas)
        gmap2, gid2 = {}, 0
        for cl in cnt2:
            if cnt2[cl] >= 2:
                gmap2[cl] = gid2
                gid2 += 1
        for (i, s, w) in internas:
            grupos_int[i][s] = gmap2.get(clave_consonante(w), -1)

    res = []
    for i in range(n):
        if tipos[i] != "verso":
            res.append({"es_header": tipos[i] == "header", "silabas": None, "palabras": []})
            continue
        pals = []
        for (s, e, w) in palabras_linea[i]:
            pals.append({"inicio": s, "fin": e, "texto": w, "inicio_tonica": s + indice_vocal_tonica(w),
                         "grupo": grupos_fin[i].get(s, -1),
                         "grupo_interno": grupos_int[i].get(s, -1),
                         "clave_cons": clave_consonante(w),
                         "clave_as": clave_asonante(w)})
        res.append({"es_header": False, "silabas": contar_silabas_verso(lineas[i]), "palabras": pals})
    return {"lineas": res}

def _letra(i):
    s, i = "", i + 1
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

def _es_cabecera(linea):
    return linea.startswith("[") and linea.endswith("]")

def esquema_rima(versos):
    letras, mapa, n = [], {}, 0
    for v in versos:
        pf = palabra_final(v)
        if not pf:
            letras.append(None)
            continue
        cl = clave_consonante(pf)
        if cl not in mapa:
            mapa[cl] = _letra(n)
            n += 1
        letras.append(mapa[cl])
    return letras

def analizar(texto):
    estrofas, bloque, cabecera = [], [], None
    for raw in texto.splitlines():
        ln = raw.strip()
        if not ln:
            if bloque:
                estrofas.append((cabecera, bloque))
                bloque, cabecera = [], None
            continue
        if _es_cabecera(ln):
            cabecera = ln
            continue
        bloque.append(ln)
    if bloque:
        estrofas.append((cabecera, bloque))
    res = []
    for cab, versos in estrofas:
        cons = esquema_rima(versos)
        info = []
        for v, lc in zip(versos, cons):
            pf = palabra_final(v)
            n = contar_silabas_verso(v)
            info.append({"texto": v, "palabra_final": pf, "silabas": n, "metricas": n,
                         "clasificacion": "%d syllables" % n,
                         "clave_cons": clave_consonante(pf) if pf else "",
                         "clave_as": clave_asonante(pf) if pf else "",
                         "letra_cons": lc, "letra_as": lc})
        res.append({"cabecera": cab, "versos": info,
                    "esquema_cons": "".join(l for l in cons if l),
                    "esquema_as": "".join(l for l in cons if l)})
    return res

DEFINICIONES = {
    "alliteration": "Repetition of the same consonant sound at the start of nearby words.",
    "anaphora": "Repetition of a word at the beginning of successive lines.",
    "epiphora": "Repetition of a word at the end of successive lines.",
    "anadiplosis": "Repetition of the last word of a line at the start of the next.",
    "simile": "Explicit comparison using «like» or «as».",
    "hyperbole": "Deliberate exaggeration for emphasis.",
    "antithesis": "Contrast of two opposite ideas.",
    "onomatopoeia": "A word that imitates a real sound.",
    "personification": "Attributing human qualities to inanimate things.",
    "rhetorical question": "A question asked for effect, not expecting an answer.",
}

ANTONIMOS = [("love", "hate"), ("life", "death"), ("day", "night"), ("light", "dark"),
    ("black", "white"), ("war", "peace"), ("heaven", "hell"), ("rich", "poor"),
    ("up", "down"), ("win", "lose"), ("truth", "lie"), ("beginning", "end"),
    ("happy", "sad"), ("friend", "enemy"), ("good", "evil"), ("hot", "cold"),
    ("high", "low"), ("right", "wrong")]

HIPERBOLES = ["never", "always", "forever", "million", "billions", "thousand",
    "endless", "infinite", "eternal", "everything", "nothing", "everyone",
    "impossible"]

ONOMATOPEYAS = ["boom", "bang", "crash", "click", "clack", "tick", "tock", "pop",
    "splash", "buzz", "zoom", "pow", "snap", "crack", "zip", "wham", "beep", "ding"]

VERBOS_HUMANOS = ["speaks", "cries", "laughs", "feels", "thinks", "dreams",
    "remembers", "looks", "listens", "walks", "hugs", "sings", "whispers",
    "screams", "says", "tells", "kisses", "breathes", "waits", "speak", "cry",
    "laugh", "feel", "think", "dream", "remember", "look", "listen", "walk", "hug",
    "sing", "whisper", "scream", "say", "tell", "kiss", "breathe", "wait"]

SUSTANTIVOS_INANIMADOS = ["night", "moon", "wind", "city", "sea", "sky", "heart",
    "soul", "time", "shadow", "rain", "sun", "star", "earth", "fire", "fate",
    "mountain", "river", "light", "silence", "storm", "ocean", "street", "wall",
    "door", "window"]

def _simil(t):
    if re.search(r"\blike (a|an|the)\b", t):
        return "like"
    m = re.search(r"\bas \w+ as\b", t)
    return m.group(0) if m else None

def _estrofas(tipos):
    estrofas, actual = [], []
    for i, t in enumerate(tipos):
        if t == "verso":
            actual.append(i)
        else:
            if actual:
                estrofas.append(actual)
                actual = []
    if actual:
        estrofas.append(actual)
    return estrofas

def detectar_figuras(texto):
    lineas = texto.split("\n")
    tipos = _tipos(lineas)
    palabras = [[_solo_letras(w) for w in _PALABRA.findall(ln)] for ln in lineas]
    estrofas = _estrofas(tipos)
    figs = []
    for i in range(len(lineas)):
        if tipos[i] != "verso":
            continue
        ini = Counter(w[0] for w in palabras[i] if w and w[0] in "bcdfghjklmnpqrstvwxyz" and w not in STOPWORDS)
        for letra, cnt in ini.items():
            if cnt >= 3:
                figs.append({"figura": "alliteration", "versos": [i],
                             "detalle": "sound «%s» repeated" % letra})
    for est in estrofas:
        for j in range(len(est)):
            i = est[j]
            if not palabras[i]:
                continue
            if j > 0 and palabras[est[j - 1]] and palabras[i][0] == palabras[est[j - 1]][0]:
                figs.append({"figura": "anaphora", "versos": [est[j - 1], i],
                             "detalle": "«%s» at the start" % palabras[i][0]})
            if j > 0 and palabras[est[j - 1]] and palabras[i][-1] == palabras[est[j - 1]][-1]:
                figs.append({"figura": "epiphora", "versos": [est[j - 1], i],
                             "detalle": "«%s» at the end" % palabras[i][-1]})
            if j > 0 and palabras[est[j - 1]] and palabras[i][0] == palabras[est[j - 1]][-1]:
                figs.append({"figura": "anadiplosis", "versos": [est[j - 1], i],
                             "detalle": "«%s» links both lines" % palabras[i][0]})
    for i in range(len(lineas)):
        if tipos[i] != "verso":
            continue
        t = lineas[i].lower()
        sm = _simil(t)
        if sm:
            figs.append({"figura": "simile", "versos": [i], "detalle": "«%s»" % sm})
        for h in HIPERBOLES:
            if re.search(r"\b" + re.escape(h) + r"\b", t):
                figs.append({"figura": "hyperbole", "versos": [i], "detalle": "«%s»" % h})
        for a, b in ANTONIMOS:
            if a in palabras[i] and b in palabras[i]:
                figs.append({"figura": "antithesis", "versos": [i],
                             "detalle": "«%s» vs «%s»" % (a, b)})
        for o in ONOMATOPEYAS:
            if o in palabras[i]:
                figs.append({"figura": "onomatopoeia", "versos": [i], "detalle": "«%s»" % o})
        if any(v in palabras[i] for v in VERBOS_HUMANOS) and any(s in palabras[i] for s in SUSTANTIVOS_INANIMADOS):
            figs.append({"figura": "personification", "versos": [i],
                         "detalle": "human action attributed to an inanimate thing"})
        if lineas[i].strip().endswith("?"):
            figs.append({"figura": "rhetorical question", "versos": [i], "detalle": "?"})
    visto, out = set(), []
    for f in figs:
        k = (f["figura"], tuple(f["versos"]), f["detalle"])
        if k in visto:
            continue
        visto.add(k)
        f = dict(f)
        f["definicion"] = DEFINICIONES[f["figura"]]
        out.append(f)
    return out
