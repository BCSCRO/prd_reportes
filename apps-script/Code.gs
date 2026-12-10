/**
 * Informes Journeys · Banca productiva — actualización diaria
 * -----------------------------------------------------------
 * 1. Busca en la carpeta SALESFORCE el reporte más reciente "Productiva Automatización reportes".
 * 2. Lo convierte a Google Sheets (temporal), lo lee y lo borra.
 * 3. Calcula los datos de las dos páginas y los sube al repo de GitHub:
 *      data/data.json        versión del equipo (banca productiva)
 *      data/companero.json   versión original del compañero (sus journeys)
 *
 * La lógica de cálculo vive en el repo (apps-script/procesar.js) y se descarga en cada corrida:
 * los ajustes futuros se hacen en GitHub, sin tocar este código.
 *
 * Requisitos (una sola vez):
 *  - Servicios (+) → "Drive API" (v3) activado en este proyecto de Apps Script.
 *  - Propiedades del script → GITHUB_TOKEN = token fine-grained con permiso
 *    "Contents: Read and write" solo sobre el repo BCSCRO/prd_reportes.
 *  - Ejecutar una vez `crearDisparadorDiario`.
 */

const CONFIG = {
  FOLDER_ID: '1uYu52e5FqwnHL1vUeN3shYu2e0lovq9A',
  OWNER: 'BCSCRO',
  REPO: 'prd_reportes',
  BRANCH: 'main',
  TZ: 'America/Bogota',
  HORA: 8 // hora del día (Bogotá) en que corre la actualización
};

/* ===================== Punto de entrada ===================== */

function actualizar() {
  const alcance = JSON.parse(leerGithub_('config/alcance.json').text);
  const comp = JSON.parse(leerGithub_('config/companero.json').text);
  const procesar = new Function(leerGithub_('apps-script/procesar.js').text + '\nreturn procesar;')();
  const file = reporteMasReciente_(alcance.patron_reporte_principal);
  const values = leerXlsx_(file);
  const fmt = d => Utilities.formatDate(d, CONFIG.TZ, 'yyyy-MM-dd');
  const out = procesar(values, alcance, comp, fmt, file.getName(),
    Utilities.formatDate(new Date(), 'UTC', 'yyyy-MM-dd HH:mm') + ' UTC');
  const msg = 'Datos ' + Utilities.formatDate(new Date(), CONFIG.TZ, 'yyyy-MM-dd');
  escribirGithub_('data/data.json', JSON.stringify(out.equipo), msg);
  escribirGithub_('data/companero.json', JSON.stringify(out.companero), msg);
  console.log(JSON.stringify(out.equipo.meta, null, 1));
  const malos = Object.keys(out.equipo.meta.conciliacion).filter(k => {
    const c = out.equipo.meta.conciliacion[k]; return c.archivo !== c.totals;
  });
  if (malos.length) console.warn('No concilia con Totals: ' + malos.join(', '));
}

function crearDisparadorDiario() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'actualizar')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('actualizar').timeBased().atHour(CONFIG.HORA).everyDays(1)
    .inTimezone(CONFIG.TZ).create();
  console.log('Disparador diario creado: ' + CONFIG.HORA + ':00 ' + CONFIG.TZ);
}

/* ===================== Drive ===================== */

function reporteMasReciente_(patron) {
  const it = DriveApp.getFolderById(CONFIG.FOLDER_ID).getFiles();
  let best = null;
  while (it.hasNext()) {
    const f = it.next();
    if (f.getName().indexOf(patron) === -1 || f.isTrashed()) continue;
    if (!best || f.getDateCreated() > best.getDateCreated()) best = f;
  }
  if (!best) throw new Error('No hay archivos "' + patron + '" en la carpeta SALESFORCE');
  return best;
}

function leerXlsx_(file) {
  const tmp = Drive.Files.create({ name: 'tmp_informes_' + Date.now(), mimeType: MimeType.GOOGLE_SHEETS },
    file.getBlob());
  try {
    return SpreadsheetApp.openById(tmp.id).getSheets()[0].getDataRange().getValues();
  } finally {
    DriveApp.getFileById(tmp.id).setTrashed(true);
  }
}

/* ===================== GitHub ===================== */

function gh_(path, opts) {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('Falta la propiedad GITHUB_TOKEN');
  const url = 'https://api.github.com/repos/' + CONFIG.OWNER + '/' + CONFIG.REPO + '/contents/' + path;
  const res = UrlFetchApp.fetch(url + (opts && opts.method ? '' : '?ref=' + CONFIG.BRANCH), Object.assign({
    headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
    muteHttpExceptions: true, contentType: 'application/json'
  }, opts || {}));
  return { code: res.getResponseCode(), body: res.getContentText() };
}

function leerGithub_(path) {
  const r = gh_(path);
  if (r.code !== 200) throw new Error('GitHub ' + r.code + ' leyendo ' + path + ': ' + r.body);
  const j = JSON.parse(r.body);
  return { sha: j.sha, text: Utilities.newBlob(Utilities.base64Decode(j.content.replace(/\n/g, ''))).getDataAsString('UTF-8') };
}

function escribirGithub_(path, text, message) {
  const cur = gh_(path);
  let sha = null;
  if (cur.code === 200) {
    const j = JSON.parse(cur.body);
    sha = j.sha;
    const old = j.content ? Utilities.newBlob(Utilities.base64Decode(j.content.replace(/\n/g, ''))).getDataAsString('UTF-8') : null;
    if (old !== null && old === text) { console.log('Sin cambios: ' + path); return; }
  }
  const payload = { message: message, branch: CONFIG.BRANCH,
    content: Utilities.base64Encode(Utilities.newBlob(text, 'application/json').getBytes()) };
  if (sha) payload.sha = sha;
  const r = gh_(path, { method: 'put', payload: JSON.stringify(payload) });
  if (r.code !== 200 && r.code !== 201) throw new Error('GitHub ' + r.code + ' escribiendo ' + path + ': ' + r.body);
  console.log('Actualizado: ' + path);
}
