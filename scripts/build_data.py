"""Construye los datos de las dos páginas a partir del reporte de Salesforce.

Uso: python scripts/build_data.py <carpeta_con_xlsx>

Entrada: "Productiva Automatización reportes-*.xlsx" (hoja "Data Source", encabezados en la
fila que empieza por "Journey Name", última fila "Totals"). Trae aperturas/clics únicos, bajas
y una fila por cada motivo de fallo de WhatsApp.

Salidas:
  data/data.json         versión del equipo (banca productiva, todo el año)
  data/companero.json    datos para la página original del compañero (companero/index.html)

En producción esto lo hace apps-script/Code.gs; este script sirve para correrlo localmente.
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "alcance.json").read_text(encoding="utf-8"))
COMP = json.loads((ROOT / "config" / "companero.json").read_text(encoding="utf-8"))


def norm(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()


def tokens(s):
    return [t for t in re.split(r"[^a-z0-9]+", norm(s)) if t]


def clean(s):
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return ""
    s = re.sub(r"\s+", " ", str(s)).strip()
    return "" if s.lower() == "n/a" else s


def raw(s):
    return "" if s is None or (isinstance(s, float) and pd.isna(s)) else str(s)


def num(v):
    try:
        f = float(v)
        return 0.0 if pd.isna(f) else f
    except (TypeError, ValueError):
        return 0.0


def seg_of(t):
    for tok, seg in CFG["segmentos_naming"].items():
        if any(x == tok or re.fullmatch(r"j?\d*" + tok, x) for x in t):
            return seg
    return None


PRUEBAS = [re.compile(p, re.I) for p in CFG.get("excluir_pruebas", [])]


def es_prueba(s):
    return any(p.search(norm(s)) for p in PRUEBAS)


def classify(x):
    """Devuelve el segmento de banca productiva de una fila (journey + contenido) o None."""
    j = x["j"]
    if j in CFG["excluir_journeys"]:
        return None
    forz = CFG.get("segmento_forzado", {})
    if j and isinstance(forz.get(j), str):
        return forz[j]
    # Pruebas internas: nombre de prueba/test y poco volumen. Los tests A/B reales (con volumen) sí entran.
    if (es_prueba(j) or es_prueba(x["name"])) and x["s"] < CFG.get("pruebas_max_envios", 100):
        return None
    t = tokens(j)
    s = seg_of(t)
    if s:
        return s
    if j and j in CFG["incluir_journeys"]:
        return "Legacy"
    if any(e in t for e in CFG["excluir_si_contiene"]):
        return None
    for n in (x["name"], x["activity"]):
        tc = tokens(n)
        if any(e in tc for e in CFG["excluir_si_contiene"]):
            return None
        sc = seg_of(tc)
        if sc:
            return sc
    if any(w in t for w in CFG["palabras_legacy"]):
        return "Legacy"
    return None


def newest(folder, pattern):
    files = [p for p in Path(folder).glob("*.xlsx") if norm(pattern) in norm(p.name)]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def read_report(path):
    head = pd.read_excel(path, header=None, nrows=15)
    info = {str(head.iloc[i, 0]).rstrip(":"): str(head.iloc[i, 1]) for i in range(6) if pd.notna(head.iloc[i, 0])}
    hrow = next(i for i in range(len(head)) if str(head.iloc[i, 0]).strip() == "Journey Name")
    df = pd.read_excel(path, header=hrow)
    totals = df[df["Journey Name"].astype(str).str.strip() == "Totals"]
    df = df[pd.to_datetime(df["Send Date"], errors="coerce").notna()].copy()
    df["Send Date"] = pd.to_datetime(df["Send Date"])
    return df, info, totals


def parse(df):
    """Una fila por (journey, versión, actividad, contenido, canal, fecha) + lista de errores WA."""
    acc, errors = {}, []
    for _, r in df.iterrows():
        jraw = raw(r["Journey Name"])
        jid = raw(r["Journey ID"])
        date = r["Send Date"].strftime("%Y-%m-%d")
        common = {"jraw": jraw, "j": clean(jraw), "id": jid, "ver": clean(r["Journey Version"]),
                  "activity": raw(r["Journey Activity Name"]), "date": date, "wd": clean(r["Send Weekday"]),
                  "aud": clean(r["Audience Name"]), "camp": clean(r["Campaign"])}
        wa = raw(r["WhatsApp Content Name"])
        em = raw(r["Email Content Name"])
        if wa.strip():
            reason = clean(r["WhatsApp Failure Reason"])
            key = ("WhatsApp", jid, common["ver"], common["activity"], wa, date)
            row = acc.setdefault(key, {**common, "ch": "WhatsApp", "name": wa, "subject": "",
                                       "s": 0, "d": 0, "o": 0, "c": 0, "u": 0, "b": 0, "f": 0, "ns": 0})
            if reason:
                b, f, ns = int(num(r["WhatsApp Bounces"])), int(num(r["WhatsApp Bounce - Failures"])), int(num(r["WhatsApp Bounce - Not Sent"]))
                row["b"] += b; row["f"] += f; row["ns"] += ns
                m = re.match(r"(\d{5,6})", reason)
                errors.append({"jraw": jraw, "j": common["j"], "id": jid, "name": wa, "date": date,
                               "code": m.group(1) if m else "N/A", "reason": reason, "b": b, "f": f, "ns": ns})
            else:
                row["s"] += int(num(r["WhatsApp Sends"])); row["d"] += int(num(r["WhatsApp Deliveries"]))
                row["o"] += int(num(r["WhatsApp Opens"])); row["b"] += int(num(r["WhatsApp Bounces"]))
        elif em.strip():
            key = ("Email", jid, common["ver"], common["activity"], em, date)
            row = acc.setdefault(key, {**common, "ch": "Email", "name": em, "subject": raw(r["Email Subject"]),
                                       "s": 0, "d": 0, "o": 0, "c": 0, "u": 0, "b": 0, "f": 0, "ns": 0})
            row["s"] += int(num(r["Email Sends"])); row["d"] += int(num(r["Email Deliveries"]))
            row["o"] += int(num(r["Email Unique Opens"])); row["c"] += int(num(r["Email Unique Clicks"]))
            row["u"] += int(num(r["Email Unique Unsubscribes"])); row["b"] += int(num(r["Email Bounces"]))
    return list(acc.values()), errors


def build_companero(rows, errors, info):
    """Mismo esquema de datos que usaba el HTML original (DATA / ERR)."""
    ids = {k.upper(): v for k, v in COMP.get("journeys", {}).items()}
    patron = re.compile(COMP["patron_journey"], re.I) if COMP.get("patron_journey") else None

    def etiqueta(x):
        if x["id"].upper() in ids:
            return ids[x["id"].upper()]
        if not patron or not patron.search(x["j"]):
            return None
        t = tokens(x["j"])
        return next((lab for tok, lab in COMP.get("etiquetas", []) if tok in t), x["j"])

    keep = lambda x: etiqueta(x) is not None
    data = [{"j": etiqueta(x), "ch": x["ch"], "name": x["name"], "id": x["id"], "date": x["date"],
             "activity": x["activity"], "subject": x["subject"], "s": x["s"], "d": x["d"], "o": x["o"],
             "c": x["c"], "u": x["u"], "b": x["b"], "f": x["f"] if x["ch"] == "WhatsApp" else 0, "ns": x["ns"]}
            for x in rows if keep(x) and (x["s"] or x["d"])]
    err = [{"j": etiqueta(e), "id": e["id"], "name": e["name"], "date": e["date"], "code": e["code"],
            "reason": e["reason"], "b": e["b"], "f": e["f"], "ns": e["ns"]} for e in errors if keep(e) and e["code"] != "N/A"]
    out = ROOT / "data" / "companero.json"
    out.write_text(json.dumps({"meta": {"generado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                                        "salesforce_generado": info.get("Date/Time Generated(UTC)", "")},
                               "DATA": data, "ERR": err}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(data), len(err)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "raw"
    src = newest(folder, CFG["patron_reporte_principal"])
    if not src:
        sys.exit(f"No se encontró '{CFG['patron_reporte_principal']}' en {folder}")
    df, info, totals = read_report(src)
    rows, errors = parse(df)

    checks = {}
    if len(totals):
        t = totals.iloc[0]
        for col in ["Email Sends", "Email Deliveries", "Email Unique Opens", "WhatsApp Sends", "WhatsApp Deliveries", "WhatsApp Bounces"]:
            checks[col] = {"archivo": int(df[col].fillna(0).sum()), "totals": int(num(t[col]))}

    comp = build_companero(rows, errors, info)

    team, skipped = [], set()
    for x in rows:
        seg = classify(x)
        if not seg:
            skipped.add(x["j"]); continue
        if not (x["s"] or x["d"] or x["b"]):
            continue
        y = {k: v for k, v in x.items() if k != "jraw"}
        y["seg"] = seg
        if not y["j"]:
            y["j"] = "Sin nombre de journey"
        team.append(y)
    team_keys = {(x["id"], x["name"], x["date"]) for x in team}
    team_err = [{**{k: v for k, v in e.items() if k != "jraw"}, "j": e["j"] or "Sin nombre de journey"} for e in errors
                if (e["id"], e["name"], e["date"]) in team_keys and e["code"] != "N/A"]
    team.sort(key=lambda r: (r["date"], r["j"], r["ch"], r["name"]), reverse=True)

    meta = {
        "generado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "reporte": src.name,
        "salesforce_generado": info.get("Date/Time Generated(UTC)", ""),
        "rango_reporte": info.get("Date Range", ""),
        "filas_archivo": int(len(df)),
        "filas_productiva": len(team),
        "fecha_min": min((r["date"] for r in team), default=""),
        "fecha_max": max((r["date"] for r in team), default=""),
        "conciliacion": checks,
        "reporte_errores": src.name,
        "hasErrors": bool(team_err),
        "hasUnsubs": True,
        "journeys_excluidos": len(skipped),
        "companero": {"filas": comp[0], "errores": comp[1]},
    }
    out = ROOT / "data" / "data.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"meta": meta, "rows": team, "errors": team_err}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))
    bad = [k for k, v in checks.items() if v["archivo"] != v["totals"]]
    if bad:
        print("ADVERTENCIA: no concilia con Totals:", bad)


if __name__ == "__main__":
    main()
