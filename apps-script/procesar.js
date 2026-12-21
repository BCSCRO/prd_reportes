/**
 * Lógica de cálculo de los tableros. Apps Script descarga este archivo del repo en cada corrida,
 * así que cualquier cambio aquí se aplica sin volver a pegar código en script.google.com.
 */

function procesar(values, alcance, comp, fmtDate, nombreArchivo, generado) {
  const isEmpty = v => v === null || v === undefined || v === '' || (typeof v === 'number' && isNaN(v));
  const raw = v => isEmpty(v) || /^n\/a$/i.test(String(v).trim()) ? '' : String(v);
  const clean = v => { const s = raw(v).replace(/\s+/g, ' ').trim(); return /^n\/a$/i.test(s) ? '' : s; };
  const num = v => { const f = Number(v); return isEmpty(v) || isNaN(f) ? 0 : f; };
  const norm = s => String(s).normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase();
  const tokens = s => norm(s).split(/[^a-z0-9]+/).filter(Boolean);
  const asDate = v => v instanceof Date ? v : null;

  function segOf(t) {
    for (const tok in alcance.segmentos_naming) {
      const re = new RegExp('^j?\\d*' + tok + '$');
      if (t.some(x => x === tok || re.test(x))) return alcance.segmentos_naming[tok];
    }
    return null;
  }
  const pruebas = (alcance.excluir_pruebas || []).map(p => new RegExp(p, 'i'));
  const esPrueba = s => pruebas.some(re => re.test(norm(s)));
  function classify(x) {
    const j = x.j;
    if (alcance.excluir_journeys.indexOf(j) >= 0) return null;
    const forz = alcance.segmento_forzado || {};
    if (j && typeof forz[j] === 'string') return forz[j];
    // Pruebas internas: nombre de prueba/test y poco volumen. Los tests A/B reales (con volumen) sí entran.
    if ((esPrueba(j) || esPrueba(x.name)) && x.s < (alcance.pruebas_max_envios || 100)) return null;
    const t = tokens(j);
    const s = segOf(t);
    if (s) return s;
    if (j && alcance.incluir_journeys.indexOf(j) >= 0) return 'Legacy';
    if (alcance.excluir_si_contiene.some(e => t.indexOf(e) >= 0)) return null;
    for (const n of [x.name, x.activity]) {
      const tc = tokens(n);
      if (alcance.excluir_si_contiene.some(e => tc.indexOf(e) >= 0)) return null;
      const sc = segOf(tc);
      if (sc) return sc;
    }
    if (alcance.palabras_legacy.some(w => t.indexOf(w) >= 0)) return 'Legacy';
    return null;
  }

  // Encabezado del reporte y fila de títulos
  const info = {};
  for (let i = 0; i < 6 && i < values.length; i++) {
    if (!isEmpty(values[i][0])) {
      const v = values[i][1];
      info[String(values[i][0]).replace(/:$/, '')] = v instanceof Date
        ? Utilities.formatDate(v, 'UTC', 'dd-MMM-yyyy HH:mm:ss') : raw(v);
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
  const ids = {}; Object.keys(comp.journeys || {}).forEach(k => ids[k.toUpperCase()] = comp.journeys[k]);
  const patron = comp.patron_journey ? new RegExp(comp.patron_journey, 'i') : null;
  const etiqueta = x => {
    if (ids.hasOwnProperty(x.id.toUpperCase())) return ids[x.id.toUpperCase()];
    if (!patron || !patron.test(x.j)) return null;
    const t = tokens(x.j), e = (comp.etiquetas || []).find(p => t.indexOf(p[0]) >= 0);
    return e ? e[1] : x.j;
  };
  const inComp = x => etiqueta(x) !== null;
  const compData = rows.filter(x => inComp(x) && (x.s || x.d)).map(x => ({ j: etiqueta(x), ch: x.ch, name: x.name,
    id: x.id, date: x.date, activity: x.activity, subject: x.subject, s: x.s, d: x.d, o: x.o, c: x.c, u: x.u, b: x.b,
    f: x.ch === 'WhatsApp' ? x.f : 0, ns: x.ns }));
  const compErr = errors.filter(e => inComp(e) && e.code !== 'N/A').map(e => ({ j: etiqueta(e), id: e.id,
    name: e.name, date: e.date, code: e.code, reason: e.reason, b: e.b, f: e.f, ns: e.ns }));

  // Versión del equipo: banca productiva
  const skipped = new Set(), team = [];
  rows.forEach(x => {
    const seg = classify(x);
    if (!seg) { skipped.add(x.j); return; }
    if (!(x.s || x.d || x.b)) return;
    const y = Object.assign({}, x); delete y.jraw; y.seg = seg; if (!y.j) y.j = 'Sin nombre de journey'; team.push(y);
  });
  const keys = new Set(team.map(x => x.id + '\u0001' + x.name + '\u0001' + x.date));
  const teamErr = errors.filter(e => e.code !== 'N/A' && keys.has(e.id + '\u0001' + e.name + '\u0001' + e.date))
    .map(e => { const y = Object.assign({}, e); delete y.jraw; if (!y.j) y.j = 'Sin nombre de journey'; return y; });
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

if (typeof module !== 'undefined') module.exports = { procesar: procesar };
