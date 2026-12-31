# -*- coding: utf-8 -*-
"""Detección de figuras literarias (retóricas) por reglas."""
import re
from collections import Counter

_PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")

_STOP = {"la","las","los","el","un","una","unos","unas","de","del","que","y","o","u",
         "en","con","por","para","a","al","se","su","sus","mi","mis","tu","tus","es",
         "son","no","si","sí","lo","le","me","te","nos","os","ya","muy","tan","hay",
         "he","ha","han","pero","pues","ni","como","cuando","donde","más","mas",
         "este","esta","ese","esa","eso","aquel","aún","aun","también","entre"}

DEFINICIONES = {
    "aliteración": "Repetición de un mismo sonido (normalmente consonante) en un verso.",
    "anáfora": "Repetición de una o más palabras al principio de versos seguidos.",
    "epífora": "Repetición de una o más palabras al final de versos seguidos.",
    "anadiplosis": "Repetición de la última palabra de un verso al comienzo del siguiente.",
    "símil": "Comparación explícita entre dos cosas mediante «como», «cual», «parece»…",
    "hipérbole": "Exageración desmedida de una idea o realidad.",
    "antítesis": "Contraposición de dos ideas o palabras de significado opuesto.",
    "onomatopeya": "Palabra que imita un sonido real.",
    "personificación": "Atribución de acciones o cualidades humanas a seres inanimados o abstractos.",
    "pregunta retórica": "Pregunta que no espera respuesta; se usa para afirmar o enfatizar.",
}

ANTONIMOS = [
    ("amor", "odio"), ("vida", "muerte"), ("blanco", "negro"), ("día", "noche"),
    ("luz", "oscuridad"), ("cielo", "infierno"), ("guerra", "paz"),
    ("alegría", "tristeza"), ("rico", "pobre"), ("subir", "bajar"),
    ("entrar", "salir"), ("llorar", "reír"), ("ganar", "perder"),
    ("principio", "final"), ("verdad", "mentira"), ("lleno", "vacío"),
]

HIPERBOLES = ["mil", "millón", "millones", "nunca", "jamás", "siempre", "infinito",
              "eterno", "eterna", "inmenso", "inmensa", "todo el mundo"]

SIMILES = ["como", "cual", "parece", "parecía", "parecen", "igual que", "semejante a", "asemeja"]

ONOMATOPEYAS = ["boom", "bang", "pum", "clic", "tic", "tac", "zas", "crack", "ring",
                "miau", "guau", "plash", "crash", "bum", "bip", "glup"]

VERBOS_HUMANOS = ["habla", "llora", "ríe", "siente", "piensa", "sueña", "recuerda",
                  "mira", "escucha", "camina", "abraza", "canta", "susurra", "grita",
                  "dice", "cuenta", "besa", "acompaña", "respira", "espera"]

SUSTANTIVOS_INANIMADOS = ["noche", "luna", "viento", "ciudad", "mar", "cielo", "corazón",
                          "alma", "tiempo", "sombra", "lluvia", "sol", "estrella", "tierra",
                          "fuego", "destino", "montaña", "río", "luz", "silencio"]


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


def _estrofas(tipos):
    estrofas, actual = [], []
    for i, t in enumerate(tipos):
        if t == "verso":
            actual.append(i)
        else:
            if actual:
                estrofas.append(actual); actual = []
    if actual:
        estrofas.append(actual)
    return estrofas


def detectar_figuras(texto):
    lineas = texto.split("\n")
    tipos = _tipos(lineas)
    palabras = [_PALABRA.findall(ln.lower()) for ln in lineas]
    estrofas = _estrofas(tipos)
    figs = []

    for i in range(len(lineas)):
        if tipos[i] != "verso":
            continue
        ini = Counter(w[0] for w in palabras[i] if w and w[0] in "bcdfghjklmnñpqrstvwxyz" and w not in _STOP)
        for letra, cnt in ini.items():
            if cnt >= 3:
                figs.append({"figura": "aliteración", "versos": [i], "detalle": "sonido «%s» repetido" % letra})

    for est in estrofas:
        for j in range(len(est)):
            i = est[j]
            if not palabras[i]:
                continue
            if j > 0 and palabras[est[j - 1]] and palabras[i][0] == palabras[est[j - 1]][0]:
                figs.append({"figura": "anáfora", "versos": [est[j - 1], i], "detalle": "«%s» al inicio" % palabras[i][0]})
            if j > 0 and palabras[est[j - 1]] and palabras[i][-1] == palabras[est[j - 1]][-1]:
                figs.append({"figura": "epífora", "versos": [est[j - 1], i], "detalle": "«%s» al final" % palabras[i][-1]})
            if j > 0 and palabras[est[j - 1]] and palabras[i][0] == palabras[est[j - 1]][-1]:
                figs.append({"figura": "anadiplosis", "versos": [est[j - 1], i], "detalle": "«%s» enlaza ambos versos" % palabras[i][0]})

    for i in range(len(lineas)):
        if tipos[i] != "verso":
            continue
        t = lineas[i].lower()
        for m in SIMILES:
            if re.search(r"\b" + re.escape(m) + r"\b", t):
                figs.append({"figura": "símil", "versos": [i], "detalle": "«%s»" % m})
        for h in HIPERBOLES:
            if re.search(r"\b" + re.escape(h) + r"\b", t):
                figs.append({"figura": "hipérbole", "versos": [i], "detalle": "«%s»" % h})
        for a, b in ANTONIMOS:
            if a in palabras[i] and b in palabras[i]:
                figs.append({"figura": "antítesis", "versos": [i], "detalle": "«%s» vs «%s»" % (a, b)})
        for o in ONOMATOPEYAS:
            if o in palabras[i]:
                figs.append({"figura": "onomatopeya", "versos": [i], "detalle": "«%s»" % o})
        if any(v in palabras[i] for v in VERBOS_HUMANOS) and any(s in palabras[i] for s in SUSTANTIVOS_INANIMADOS):
            figs.append({"figura": "personificación", "versos": [i], "detalle": "acción humana atribuida a un ser inanimado"})
        if lineas[i].strip().endswith("?"):
            figs.append({"figura": "pregunta retórica", "versos": [i], "detalle": "?"})

    visto, out = set(), []
    for f in figs:
        clave = (f["figura"], tuple(f["versos"]), f["detalle"])
        if clave in visto:
            continue
        visto.add(clave)
        f = dict(f)
        f["definicion"] = DEFINICIONES[f["figura"]]
        out.append(f)
    return out
