# Informes Journeys · Banca productiva

Tablero de rendimiento de medios directos (WhatsApp y Email) de Salesforce Marketing Cloud para banca productiva (MIC, PYM, PRD) de Banco Caja Social. Se actualiza solo, todos los días.

| Página | Enlace | Alcance |
|---|---|---|
| Versión del equipo | https://bcscro.github.io/prd_reportes/ | Diseño nuevo (Edición Clara). Toda banca productiva, todos los meses; segmento con `?seg=MIC` / `PYM` / `PRD` / `Legacy` |
| Versión del compañero | https://bcscro.github.io/prd_reportes/companero/ | Diseño nuevo con sus journeys (`config/companero.json`) |
| Clásica (respaldo) | https://bcscro.github.io/prd_reportes/companero-clasico/ | Primer HTML del compañero, sin cambios, con sus journeys |

Las tres leen los mismos datos diarios. Las páginas del diseño nuevo se generan con
`python scripts/build_v2.py templates/companero_v2_original.html index.html equipo` (o `companero/index.html companero`):
separan el código de los datos y vuelven dinámicos los meses (el original los tenía fijos en noviembre y diciembre).

> ⚠️ El repo y las páginas son públicos (GitHub gratuito). Contienen datos agregados de envíos, sin datos de clientes. Comparte los enlaces solo internamente.

## Cómo funciona

| Paso | Qué pasa | Dónde |
|---|---|---|
| 1 | Salesforce deja a diario "Productiva Automatización reportes" en la carpeta **SALESFORCE** de Drive | Salesforce → Drive |
| 2 | A las 8 a. m. (Bogotá) Apps Script toma el archivo más reciente, lo lee y calcula las métricas | `apps-script/Code.gs` |
| 3 | Valida contra la fila *Totals* y sube `data/data.json` y `data/companero.json` al repo | API de GitHub |
| 4 | GitHub Pages publica; las páginas leen esos JSON | `index.html`, `companero/index.html` |

## Configuración única (sin Google Cloud ni facturación)

1. **Token de GitHub**: github.com → Settings → Developer settings → *Fine-grained tokens* → Generate.
   Repository access: *Only select repositories* → `prd_reportes`. Permissions → Repository → **Contents: Read and write**. Copia el token.
2. **Apps Script**: entra a https://script.google.com con la cuenta que ve la carpeta SALESFORCE → *Nuevo proyecto* → nómbralo `Informes Journeys`.
   - Pega el contenido de `apps-script/Code.gs` en `Código.gs`.
   - *Servicios* (+) → **Drive API** → Agregar.
   - ⚙️ Configuración del proyecto → *Propiedades del script* → `GITHUB_TOKEN` = el token.
3. Ejecuta **`actualizar`** una vez (autoriza los permisos) y revisa el registro.
4. Ejecuta **`crearDisparadorDiario`** una vez. Desde ahí corre solo todos los días.
5. **GitHub Pages**: repo → Settings → Pages → *Deploy from a branch* → `main` → `/ (root)`.

## Alcance de banca productiva (`config/alcance.json`)

- Segmento del naming: `mic`, `pym`, `prd` en el nombre del journey.
- Journeys antes del naming: palabras `micro`, `empresarios`, `emp`, `pymes`, `cmi`, `equipemos`, `siigo`, `negocio`, excluyendo los que tienen `per`, `pen`, `pensionados` o `personas`.
- `incluir_journeys` / `excluir_journeys`: nombres exactos para casos puntuales.
- `segmento_forzado`: journey exacto → segmento (MIC/PYM/PRD), manda sobre el naming. Ej.: Hola perdido j8/j9 (contenidos `pym_hoprea`) son MIC.

Apps Script lee estos archivos del repo en cada corrida: edítalos en GitHub y el cambio se aplica en la siguiente actualización.

## Métricas

| Métrica | Fuente |
|---|---|
| WhatsApp envíos, entregas, lecturas, rebotes y motivo de fallo | Reporte diario (dato directo) |
| Email envíos, entregas, rebotes, aperturas y clics únicos, bajas | Reporte diario (acumulado a la fecha del reporte) |

## Correr localmente (opcional)

```bash
pip install -r requirements.txt
python scripts/build_data.py carpeta_con_el_xlsx
python -m http.server 8000   # abrir http://localhost:8000
```

`scripts/build_data.py` produce exactamente lo mismo que `apps-script/Code.gs` (verificado contra el reporte del 10-dic-2026).
