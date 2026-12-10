"""Descarga desde Drive el reporte más reciente de cada tipo a la carpeta raw/.

Variables de entorno:
  GDRIVE_SA_JSON   contenido JSON de la cuenta de servicio de Google (secreto de GitHub)
  GDRIVE_FOLDER_ID id de la carpeta SALESFORCE en Drive
"""
import io
import json
import os
import sys
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "alcance.json").read_text(encoding="utf-8"))
OUT = ROOT / "raw"


def main():
    creds = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GDRIVE_SA_JSON"]), scopes=["https://www.googleapis.com/auth/drive.readonly"])
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    folder = os.environ["GDRIVE_FOLDER_ID"]
    OUT.mkdir(exist_ok=True)
    found_main = False
    for key in ("patron_reporte_principal", "patron_reporte_errores"):
        pattern = CFG[key].replace("'", "\\'")
        res = drive.files().list(
            q=f"'{folder}' in parents and name contains '{pattern}' and trashed = false",
            orderBy="createdTime desc", pageSize=1, fields="files(id,name,createdTime,mimeType)",
            supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
        files = res.get("files", [])
        if not files:
            print(f"Sin archivo para '{CFG[key]}'")
            continue
        f = files[0]
        if f["mimeType"] == "application/vnd.google-apps.spreadsheet":
            req = drive.files().export_media(fileId=f["id"], mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            name = f["name"] + ".xlsx"
        else:
            req = drive.files().get_media(fileId=f["id"], supportsAllDrives=True)
            name = f["name"]
        buf = io.FileIO(OUT / name, "wb")
        dl = MediaIoBaseDownload(buf, req)
        done = False
        while not done:
            _, done = dl.next_chunk()
        print(f"Descargado: {name} (creado {f['createdTime']})")
        found_main |= key == "patron_reporte_principal"
    if not found_main:
        sys.exit("No se encontró el reporte principal en la carpeta de Drive")


if __name__ == "__main__":
    main()
