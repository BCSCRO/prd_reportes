"""Convierte el mapa de la operación (Excel 'Journeys') en config/nombres.json.

Uso: python scripts/build_nombres.py mapa_journeys.xlsx

Cada fila del mapa con un journey queda como:
  "<journey normalizado>": {"campana": "NBE Premio Amigo", "iniciativa": "prof", "audiencia": "...", "tecnico": "..."}
Si un journey aparece en varias iniciativas, se queda en Profundización.
Todas las versiones de una campaña (j18, j19, j20…) llevan el mismo nombre de campaña.
El archivo resultante se puede editar a mano en GitHub.
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SECCIONES = {"conservacion": "con", "profundizacion": "prof", "adquisicion": "adq"}
LIMPIEZA = {
    "conservacion - hola perdido inactivos": "Hola perdido Premio Amigo",
    "nbe activos conservados - empresarios_prioridad_1": "NBE BAU",
    "negocio amigo (conservacion)": "Negocio Amigo conservación",
    "negocio amigo (profundizacion)": "Negocio Amigo",
    "pymes breb - empresas": "Pymes Bre-B Empresas",
    "premio amigo nbe": "NBE Premio Amigo",
    "camara de comercio de cali": "Cámara de Comercio de Cali",
    "bonos_cmi_pymes": "Bonos CMI Pymes",
}


def norm(s):
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower().strip()


def clave(j):
    """Clave para cruzar el journey del mapa con el de Salesforce: sin espacios ni notas '(antes …)'."""
    j = str(j or "").replace("\xa0", " ")
    j = re.split(r"\(", j)[0]
    return re.sub(r"\s+", "", j).lower()


def familia(j):
    return re.sub(r"_+", "_", re.sub(r"[_\s]*\d{6,8}$", "", re.sub(r"^j\d+[_\s]*", "", clave(j))))


def limpiar(t):
    n = norm(t)
    if n in LIMPIEZA:
        return LIMPIEZA[n]
    t = re.sub(r"_+", " ", str(t)).strip()
    t = re.sub(r"^nbe\b", "NBE", t, flags=re.I)
    t = re.sub(r"\bbreb\b", "Bre-B", t, flags=re.I)
    t = re.sub(r"\bbau\b", "BAU", t, flags=re.I)
    t = re.sub(r"^prd\b", "PRD", t, flags=re.I)
    return t[:1].upper() + t[1:]


def main():
    wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
    ws = wb.worksheets[0]
    merged = {r.min_row for r in ws.merged_cells.ranges}
    seccion, grupo, filas = None, None, []
    for i, row in enumerate(ws.iter_rows(values_only=True), 1):
        a = (str(row[0]).strip() if row[0] is not None else "")
        resto = [v for v in row[1:9] if v not in (None, "")]
        if norm(a) in SECCIONES and not resto:
            seccion, grupo = SECCIONES[norm(a)], None
            continue
        if norm(a) == "campana":
            continue
        if i in merged or (a and not resto):
            grupo = a or None
            continue
        jour = row[2]
        if not jour or not str(jour).strip():
            continue
        filas.append({"seccion": seccion, "grupo": grupo, "campana": a, "journey": str(jour).strip(),
                      "audiencia": str(row[3]).strip() if row[3] else ""})
    por_journey = {}
    for f in filas:
        k = clave(f["journey"])
        prev = por_journey.get(k)
        if prev is None or (f["seccion"] == "prof" and prev["seccion"] != "prof"):
            por_journey[k] = f
    # Un nombre por campaña: el más frecuente entre sus versiones
    etiquetas = {}
    for k, f in por_journey.items():
        etiquetas.setdefault(familia(k), Counter())[limpiar(f["grupo"] or f["campana"])] += 1
    salida = {}
    for k, f in sorted(por_journey.items()):
        aud = f["audiencia"]
        aud = "" if re.fullmatch(r"[0-9a-f-]{30,}|\d+", aud or "") else re.sub(r"_+", " ", aud)
        salida[k] = {"campana": etiquetas[familia(k)].most_common(1)[0][0], "iniciativa": f["seccion"],
                     "audiencia": aud, "tecnico": re.split(r"\(", f["journey"].replace("\xa0", " "))[0].strip()}
    doc = {"_comentario": "Nombres amigables por journey, tomados del mapa de la operación. Clave = nombre técnico en minúsculas y sin espacios. "
                          "campana: nombre que se muestra; iniciativa: adq / prof / con (manda sobre las reglas automáticas); audiencia: data extension. "
                          "Los journeys que no estén aquí se traducen con config/catalogo.json (catálogo de la herramienta de naming).",
           "journeys": salida,
           "campanas": {fam: {"campana": c.most_common(1)[0][0],
                              "iniciativa": Counter(por_journey[k]["seccion"] for k in por_journey if familia(k) == fam).most_common(1)[0][0]}
                        for fam, c in sorted(etiquetas.items())},
           "materiales": {}}
    out = ROOT / "config" / "nombres.json"
    # Conserva lo que se mantiene a mano en el archivo (materiales y descripción de pruebas A/B)
    if out.exists():
        prev = json.loads(out.read_text(encoding="utf-8"))
        for k in ("materiales", "pruebas"):
            if prev.get(k):
                doc[k] = prev[k]
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in salida.items():
        print(f"{v['iniciativa']:5} {v['campana']:28} {v['audiencia'][:26]:26} {v['tecnico']}")


if __name__ == "__main__":
    main()
