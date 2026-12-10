/**
 * Informes Journeys · Banca productiva — actualización diaria
 * -----------------------------------------------------------
 * 1. Busca en la carpeta SALESFORCE el reporte más reciente "Productiva Automatización reportes".
 * 2. Lo convierte a Google Sheets (temporal), lo lee y lo borra.
 * 3. Calcula los datos de las dos páginas y los sube al repo de GitHub:
 *      data/data.json        versión del equipo (banca productiva)
 *      data/companero.json   versión original del compañero (sus journeys)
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

/* ===================== Lógica (sin dependencias de Google) ===================== */

function procesar(values, alcance, comp, fmtDate, nombreArchivo, generado) {
  const isEmpty = v => v === null || v === undefined || v === '' || (typeof v === 'number' && isNaN(v));
  const raw = v => isEmpty(v) ? '' : String(v);
  const clean = v => { const s = raw(v).replace(/\s+/g, ' ').trim(); return /^n\/a$/i.test(s) ? '' : s; };
  const num = v => { const f = Number(v); return isEmpty(v) || isNaN(f) ? 0 : f; };
  const norm = s => String(s).normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase();
  const tokens = s => norm(s).split(/[^a-z0-9]+/).filter(Boolean);
  const asDate = v => v instanceof Date ? v : null;

  function classify(j) {
    if (alcance.excluir_journeys.indexOf(j) >= 0) return null;
    const t = tokens(j);
    for (const tok in alcance.segmentos_naming) if (t.indexOf(tok) >= 0) return alcance.segmentos_naming[tok];
    if (alcance.incluir_journeys.indexOf(j) >= 0) return 'Legacy';
    if (alcance.excluir_si_contiene.some(x => t.indexOf(x) >= 0)) return null;
    if (alcance.palabras_legacy.some(x => t.indexOf(x) >= 0)) return 'Legacy';
    return null;
  }

  // Encabezado del reporte y fila de títulos
  const info = {};
  for (let i = 0; i < 6 && i < values.length; i++) {
    if (!isEmpty(values[i][0])) {
      const v = values[i][1];
      info[String(values[i][0]).replace(/:$/, '')] = v instanceof Date
        ? Utilities_formatUTC_(v) : raw(v);
    }
  }
  const h = values.findIndex(r => String(r[0]).trim() === 'Journey Name');
  if (h < 0) throw new Error('No se encontró la fila de títulos "Journey Name"');
  const H = {}; values[h].forEach((n, i) => H[String(n).trim()] = i);
  const need = ['Journey Name', 'Journey Version', 'Journey Activity Name', 'Journey ID', 'Send Date', 'Send Weekday',
    'Email Content Name', 'Email Subject', 'WhatsApp Content Name', 'WhatsApp Failure Reason', 'Campaign', 'Audience Name',
    'Email Sends', 'Email Deliveries', 'Email Bounces', 'Email Unique Opens', 'Email Unique Clicks', 'Email Unique Unsubscribes',
    'WhatsApp Sends', 'WhatsApp Deliveries', 'WhatsApp Opens', 'WhatsApp Bounces', 'WhatsApp Bounce - Failures', 'WhatsApp Bounce - Not Sent'];
  const miss = need.filter(n => !(n in H));
  if (miss.length) throw new Error('Faltan columnas en el reporte: ' + miss.join(', '));
  const g = (r, n) => r[H[n]];

  const acc = new Map(), errors = [], data = [];
  let totals = null;
  for (let i = h + 1; i < values.length; i++) {
    const r = values[i];
    if (String(g(r, 'Journey Name')).trim() === 'Totals') { totals = r; continue; }
    const d = asDate(g(r, 'Send Date'));
    if (!d) continue;
    data.push(r);
    const jraw = raw(g(r, 'Journey Name')), jid = raw(g(r, 'Journey ID')), date = fmtDate(d);
    const common = { jraw: jraw, j: clean(jraw), id: jid, ver: clean(g(r, 'Journey Version')),
      activity: raw(g(r, 'Journey Activity Name')), date: date, wd: clean(g(r, 'Send Weekday')),
      aud: clean(g(r, 'Audience Name')), camp: clean(g(r, 'Campaign')) };
    const wa = raw(g(r, 'WhatsApp Content Name')), em = raw(g(r, 'Email Content Name'));
    if (wa.trim()) {
      let reason = clean(g(r, 'WhatsApp Failure Reason'));
      if (/^(na|none|-)$/i.test(reason)) reason = '';
      const key = ['WhatsApp', jid, common.ver, common.activity, wa, date].join('\u0001');
      if (!acc.has(key)) acc.set(key, Object.assign({}, common, { ch: 'WhatsApp', name: wa, subject: '',
        s: 0, d: 0, o: 0, c: 0, u: 0, b: 0, f: 0, ns: 0 }));
      const row = acc.get(key);
      if (reason) {
        const b = num(g(r, 'WhatsApp Bounces')), f = num(g(r, 'WhatsApp Bounce - Failures')), ns = num(g(r, 'WhatsApp Bounce - Not Sent'));
        row.b += b; row.f += f; row.ns += ns;
        const m = reason.match(/^(\d{5,6})/);
        errors.push({ jraw: jraw, j: common.j, id: jid, name: wa, date: date, code: m ? m[1] : 'N/A',
          reason: reason, b: b, f: f, ns: ns });
      } else {
        row.s += num(g(r, 'WhatsApp Sends')); row.d += num(g(r, 'WhatsApp Deliveries'));
        row.o += num(g(r, 'WhatsApp Opens')); row.b += num(g(r, 'WhatsApp Bounces'));
      }
    } else if (em.trim()) {
      const key = ['Email', jid, common.ver, common.activity, em, date].join('\u0001');
      if (!acc.has(key)) acc.set(key, Object.assign({}, common, { ch: 'Email', name: em, subject: raw(g(r, 'Email Subject')),
        s: 0, d: 0, o: 0, c: 0, u: 0, b: 0, f: 0, ns: 0 }));
      const row = acc.get(key);
      row.s += num(g(r, 'Email Sends')); row.d += num(g(r, 'Email Deliveries'));
      row.o += num(g(r, 'Email Unique Opens')); row.c += num(g(r, 'Email Unique Clicks'));
      row.u += num(g(r, 'Email Unique Unsubscribes')); row.b += num(g(r, 'Email Bounces'));
    }
  }
  const rows = Array.from(acc.values());

  // Conciliación contra la fila Totals de Salesforce
  const conciliacion = {};
  if (totals) ['Email Sends', 'Email Deliveries', 'Email Unique Opens', 'WhatsApp Sends', 'WhatsApp Deliveries', 'WhatsApp Bounces']
    .forEach(c => conciliacion[c] = { archivo: Math.round(data.reduce((s, r) => s + num(g(r, c)), 0)), totals: Math.round(num(g(totals, c))) });

  // Página del compañero: mismo esquema DATA / ERR que su HTML
  const ids = {}; Object.keys(comp.journeys).forEach(k => ids[k.toUpperCase()] = comp.journeys[k]);
  const inComp = x => ids.hasOwnProperty(x.id.toUpperCase());
  const compData = rows.filter(x => inComp(x) && (x.s || x.d)).map(x => ({ j: ids[x.id.toUpperCase()], ch: x.ch, name: x.name,
    id: x.id, date: x.date, activity: x.activity, subject: x.subject, s: x.s, d: x.d, o: x.o, c: x.c, u: x.u, b: x.b,
    f: x.ch === 'WhatsApp' ? x.f : 0, ns: x.ns }));
  const compErr = errors.filter(e => inComp(e) && e.code !== 'N/A').map(e => ({ j: ids[e.id.toUpperCase()], id: e.id,
    name: e.name, date: e.date, code: e.code, reason: e.reason, b: e.b, f: e.f, ns: e.ns }));

  // Versión del equipo: banca productiva
  const skipped = new Set(), team = [];
  rows.forEach(x => {
    const seg = classify(x.j);
    if (!seg) { skipped.add(x.j); return; }
    if (!(x.s || x.d || x.b)) return;
    const y = Object.assign({}, x); delete y.jraw; y.seg = seg; team.push(y);
  });
  const keys = new Set(team.map(x => x.id + '\u0001' + x.name + '\u0001' + x.date));
  const teamErr = errors.filter(e => e.code !== 'N/A' && keys.has(e.id + '\u0001' + e.name + '\u0001' + e.date))
    .map(e => { const y = Object.assign({}, e); delete y.jraw; return y; });
  const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0;
  team.sort((a, b) => cmp(b.date, a.date) || cmp(b.j, a.j) || cmp(b.ch, a.ch) || cmp(b.name, a.name));
  const dates = team.map(x => x.date).sort();

  const meta = {
    generado: generado, reporte: nombreArchivo,
    salesforce_generado: info['Date/Time Generated(UTC)'] || '', rango_reporte: info['Date Range'] || '',
    filas_archivo: data.length, filas_productiva: team.length,
    fecha_min: dates[0] || '', fecha_max: dates[dates.length - 1] || '',
    conciliacion: conciliacion, reporte_errores: nombreArchivo, hasErrors: teamErr.length > 0, hasUnsubs: true,
    journeys_excluidos: skipped.size, companero: { filas: compData.length, errores: compErr.length }
  };
  return {
    equipo: { meta: meta, rows: team, errors: teamErr },
    companero: { meta: { generado: generado, salesforce_generado: meta.salesforce_generado, reporte: nombreArchivo },
      DATA: compData, ERR: compErr }
  };
}

function Utilities_formatUTC_(d) {
  return Utilities.formatDate(d, 'UTC', 'dd-MMM-yyyy HH:mm:ss');
}

if (typeof module !== 'undefined') module.exports = { procesar: procesar };
