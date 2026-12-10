# Informes Journeys · Banca productiva

Tablero de rendimiento de medios directos (WhatsApp y Email) de Salesforce Marketing Cloud para banca productiva (MIC, PYM, PRD) de Banco Caja Social. Se actualiza solo, todos los días.

**Tablero:** https://bcscro.github.io/informes-medios-directos/

> ⚠️ El repo y la página son públicos (GitHub gratuito). Contienen datos agregados de envíos, sin datos de clientes. Comparte el enlace solo internamente.

## Cómo funciona

| Paso | Qué pasa | Dónde |
|---|---|---|
| 1 | Salesforce deja el reporte diario "Reporte efectividad histórica de medios" en la carpeta **SALESFORCE** de Drive (≈7:10 a. m.) | Salesforce → Drive |
| 2 | A las 8:20 a. m. GitHub Actions descarga el reporte más reciente | `scripts/fetch_drive.py` |
| 3 | Filtra banca productiva, calcula métricas y valida contra la fila *Totals* | `scripts/build_data.py` → `data/data.json` |
| 4 | Si hay datos nuevos, hace commit y GitHub Pages publica | `.github/workflows/actualizar-datos.yml` |
| 5 | El tablero (`index.html`) lee `data/data.json` | Navegador |

## Configuración única (una vez)

1. **Cuenta de servicio de Google**
   - En https://console.cloud.google.com crea un proyecto (por ejemplo `medios-directos`) con la cuenta dueña de la carpeta (`datacrobcs@gmail.com`).
   - Activa **Google Drive API** (APIs y servicios → Biblioteca).
   - En IAM → Cuentas de servicio → *Crear cuenta de servicio* (sin roles). Luego, en *Claves* → *Agregar clave* → JSON. Se descarga un archivo.
2. **Compartir la carpeta**: en Drive, comparte la carpeta **SALESFORCE** con el correo de la cuenta de servicio (`…@….iam.gserviceaccount.com`) como **Lector**.
3. **GitHub** (repo → Settings):
   - *Secrets and variables → Actions → Secrets*: nuevo secreto `GDRIVE_SA_JSON` con **todo el contenido** del archivo JSON.
   - *Secrets and variables → Actions → Variables*: nueva variable `GDRIVE_FOLDER_ID` = `1uYu52e5FqwnHL1vUeN3shYu2e0lovq9A`.
   - *Pages*: Source = *Deploy from a branch*, rama `main`, carpeta `/ (root)`.
4. Prueba: *Actions → Actualizar datos diarios → Run workflow*.

## Alcance de banca productiva

Las reglas están en `config/alcance.json`:
- Segmento del naming: `mic`, `pym`, `prd` en el nombre del journey.
- Journeys antes del naming: palabras `micro`, `empresarios`, `emp`, `pymes`, `cmi`, `equipemos`, `siigo`, `negocio`, excluyendo los que tienen `per`, `pen`, `pensionados` o `personas`.
- `incluir_journeys` / `excluir_journeys`: listas de nombres exactos para casos puntuales.

## Métricas

| Métrica | Fuente |
|---|---|
| WhatsApp envíos, entregas, lecturas, rebotes | Reporte diario (dato directo) |
| Email envíos, entregas, rebotes (duros/blandos) | Reporte diario (dato directo) |
| Email aperturas y clics únicos | Tasa × entregas (estimado); se reemplaza por el dato real si llega el reporte complementario |
| Códigos de error WhatsApp, bajas email | Reporte complementario ("Journeys profundización"), pendiente de programar |

## Correr localmente

```bash
pip install -r requirements.txt
python scripts/build_data.py carpeta_con_los_xlsx data/data.json
python -m http.server 8000   # abrir http://localhost:8000
```

Tablero original: diseño del equipo CRO (Tablero Financiero V2.0).
