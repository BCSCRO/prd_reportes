"""Construye data/data.json a partir de los reportes de Salesforce descargados.

Uso: python scripts/build_data.py <carpeta_con_xlsx> [salida.json]

- Reporte principal (obligatorio): "Reporte efectividad histórica de medios-*.xlsx"
  (hoja "Data Source", encabezados en la fila 7, última fila "Totals").
- Reporte de errores (opcional): el de "Journeys profundización". Si existe, aporta
  códigos de error de WhatsApp y, si los trae, aperturas/clics únicos y bajas de email.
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


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return s


def tokens(s):
    return [t for t in re.split(r"[^a-z0-9]+", norm(s)) if t]


def clean(s):
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return ""
    return re.sub(r"\s+", " ", str(s)).strip()


def classify(journey):
    """Devuelve el segmento de banca productiva o None si no aplica."""
    if journey in CFG["excluir_journeys"]:
        return None
    t = tokens(journey)
    for tok, seg in CFG["segmentos_naming"].items():
        if tok in t:
            return seg
    if journey in CFG["incluir_journeys"]:
        return "Legacy"
    if any(x in t for x in CFG["excluir_si_contiene"]):
        return None
    if any(x in t for x in CFG["palabras_legacy"]):
        return "Legacy"
    return None


def newest(folder, pattern):
    files = [p for p in Path(folder).glob("*.xlsx") if norm(pattern) in norm(p.name)]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def num(v):
    try:
        f = float(v)
        return 0.0 if pd.isna(f) else f
    except (TypeError, ValueError):
        return 0.0


def read_main(path):
    head = pd.read_excel(path, header=None, nrows=6)
    info = {str(head.iloc[i, 0]).rstrip(":"): str(head.iloc[i, 1]) for i in range(len(head)) if pd.notna(head.iloc[i, 0])}
    hdr = pd.read_excel(path, header=None, nrows=15)
    hrow = next(i for i in range(len(hdr)) if str(hdr.iloc[i, 0]).strip() == "Send Date")
    df = pd.read_excel(path, header=hrow)
    totals = df[df["Send Date"].astype(str).str.strip() == "Totals"]
    df = df[pd.to_datetime(df["Send Date"], errors="coerce").notna()].copy()
    df["Send Date"] = pd.to_datetime(df["Send Date"])
    return df, info, totals


def build_rows(df):
    rows, skipped = [], {}
    for _, r in df.iterrows():
        j = clean(r["Journey Name"])
        seg = classify(j)
        if not seg:
            skipped[j] = skipped.get(j, 0) + 1
            continue
        date = r["Send Date"].strftime("%Y-%m-%d")
        base = {"j": j, "seg": seg, "id": "", "date": date, "subject": ""}
        wa = clean(r["WhatsApp Content Name"])
        if wa and (num(r["WhatsApp Sends"]) or num(r["WhatsApp Deliveries"])):
            b = int(num(r["WhatsApp Bounces"]))
            rows.append({**base, "ch": "WhatsApp", "name": wa, "activity": wa,
                         "s": int(num(r["WhatsApp Sends"])), "d": int(num(r["WhatsApp Deliveries"])),
                         "o": int(num(r["WhatsApp Opens"])), "c": 0, "u": 0, "b": b, "f": b, "ns": 0})
        em = clean(r["Email Content Name"])
        if em and (num(r["Email Sends"]) or num(r["Email Deliveries"])):
            d = int(num(r["Email Deliveries"]))
            rows.append({**base, "ch": "Email", "name": em, "activity": em,
                         "s": int(num(r["Email Sends"])), "d": d,
                         "o": int(round(num(r["Email Open Rate"]) * d)),
                         "ot": int(num(r["Email Total Opens"])),
                         "c": int(round(num(r["Email Click Rate"]) * d)), "u": 0,
                         "b": int(num(r["Email Bounces"])), "bh": int(num(r["Email Bounces - Hard"])),
                         "bs": int(num(r["Email Bounces - Soft"])), "f": 0, "ns": 0, "est": 1})
    return rows, skipped


def find_col(cols, *pats):
    for c in cols:
        n = norm(c)
        if all(re.search(p, n) for p in pats):
            return c
    return None


def read_errors(path, rows):
    """Lector flexible del reporte de tu compañero. Ajustar cuando tengamos el formato exacto."""
    raw = pd.read_excel(path, header=None, nrows=20)
    hrow = next((i for i in range(len(raw)) if any("journey" in norm(x) for x in raw.iloc[i].tolist())), 0)
    df = pd.read_excel(path, header=hrow)
    df = df[~df.iloc[:, 0].astype(str).str.strip().str.lower().isin(["total", "totals"])]
    cols = list(df.columns)
    c_j = find_col(cols, "journey", "name") or find_col(cols, "journey")
    c_date = find_col(cols, "send", "date") or find_col(cols, "fecha")
    c_wa = find_col(cols, "whatsapp", "content")
    c_em = find_col(cols, "email", "content")
    c_reason = find_col(cols, "error") or find_col(cols, "reason") or find_col(cols, "motivo")
    c_bounce = find_col(cols, "whatsapp", "bounce") or find_col(cols, "whatsapp", "fail")
    c_uo = find_col(cols, "unique", "open")
    c_uc = find_col(cols, "unique", "click")
    c_un = find_col(cols, "unsub")
    errors, uniq, has_unsub = [], {}, False
    for _, r in df.iterrows():
        j = clean(r[c_j]) if c_j else ""
        date = pd.to_datetime(r[c_date], errors="coerce").strftime("%Y-%m-%d") if c_date and pd.notna(pd.to_datetime(r[c_date], errors="coerce")) else ""
        if c_wa and c_reason and clean(r[c_wa]):
            reason = clean(r[c_reason])
            m = re.match(r"(\d{5,6})", reason)
            if m and num(r[c_bounce] if c_bounce else 0):
                errors.append({"j": j, "id": "", "name": clean(r[c_wa]), "date": date, "code": m.group(1),
                               "reason": reason, "b": int(num(r[c_bounce])), "f": int(num(r[c_bounce])), "ns": 0})
        if c_em and clean(r[c_em]):
            key = (j, clean(r[c_em]), date)
            u = uniq.setdefault(key, {})
            if c_uo: u["o"] = int(num(r[c_uo]))
            if c_uc: u["c"] = int(num(r[c_uc]))
            if c_un: u["u"] = int(num(r[c_un])); has_unsub = True
    for r in rows:
        u = uniq.get((r["j"], r["name"], r["date"])) if r["ch"] == "Email" else None
        if u:
            r.update(u)
            r.pop("est", None)
    return errors, has_unsub, {"journey": c_j, "fecha": c_date, "wa": c_wa, "motivo": c_reason, "rebotes": c_bounce,
                               "aperturas_unicas": c_uo, "clics_unicos": c_uc, "bajas": c_un}


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "raw"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "data.json"
    main_file = newest(folder, CFG["patron_reporte_principal"])
    if not main_file:
        sys.exit(f"No se encontró el reporte principal en {folder}")
    df, info, totals = read_main(main_file)
    rows, skipped = build_rows(df)

    # Control: la suma del archivo completo debe cuadrar con la fila Totals de Salesforce.
    checks = {}
    if len(totals):
        t = totals.iloc[0]
        for col in ["WhatsApp Sends", "WhatsApp Deliveries", "Email Sends", "Email Deliveries"]:
            checks[col] = {"archivo": int(df[col].fillna(0).sum()), "totals": int(num(t[col]))}

    err_file = newest(folder, CFG["patron_reporte_errores"])
    errors, has_unsub, err_cols = [], False, None
    if err_file:
        errors, has_unsub, err_cols = read_errors(err_file, rows)

    rows.sort(key=lambda r: (r["date"], r["j"], r["ch"], r["name"]), reverse=True)
    meta = {
        "generado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "reporte": main_file.name,
        "salesforce_generado": info.get("Date/Time Generated(UTC)", ""),
        "rango_reporte": info.get("Date Range", ""),
        "filas_archivo": int(len(df)),
        "filas_productiva": len(rows),
        "fecha_min": min(r["date"] for r in rows) if rows else "",
        "fecha_max": max(r["date"] for r in rows) if rows else "",
        "conciliacion": checks,
        "reporte_errores": err_file.name if err_file else None,
        "columnas_errores": err_cols,
        "hasErrors": bool(errors),
        "hasUnsubs": has_unsub,
        "journeys_excluidos": len(skipped),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"meta": meta, "rows": rows, "errors": errors}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))
    bad = [k for k, v in checks.items() if v["archivo"] != v["totals"]]
    if bad:
        print("ADVERTENCIA: no concilia con Totals:", bad)


if __name__ == "__main__":
    main()
