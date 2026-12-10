"""Genera las páginas del diseño nuevo (Edición Clara) a partir del HTML del compañero.

Uso: python build_v2.py original.html salida.html <modo>   (modo: equipo | companero)

- Separa el código del tablero de los datos (MASTER / MASTERERR) y lo ejecuta con data/*.json.
- Vuelve dinámicos los meses (antes fijos en noviembre y diciembre de 2026).
"""
import re
import sys

src_path, out_path, modo = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src_path, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"Esperaba {count} coincidencia(s) y hay {n}: {old[:90]!r}")
    s = s.replace(old, new)


def rex(pat, new):
    global s
    s2, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"Patrón no encontrado: {pat[:90]!r}")
    s = s2


# ---------- HTML estático ----------
rep('<title>Informes Journeys · Banca Productiva | Comparativo noviembre y diciembre 2026</title>',
    '<meta name="robots" content="noindex,nofollow"/><title>Informes Journeys · Banca Productiva | Efectividad de medios directos</title>')
rep('<span class="pill">Medios directos · Noviembre y diciembre 2026</span>',
    '<span class="sitelinks">__SITELINKS__</span><span class="pill" id="pillScope">Medios directos</span>')
rep('<small>Fechas de envío observadas: noviembre 20–27 · diciembre 3–7 de 2026</small>', '<small id="heroRange">Cargando datos…</small>')
rep('<select id="period"><option value="2026-12">Diciembre 2026</option><option value="2026-11">Noviembre 2026</option></select>',
    '<select id="period"></select>')
rex(r'<p>Journeys noviembre\.xlsx.*?No se observan datos de frecuencia por persona\.</p>', '<p id="methodSource">Cargando fuente…</p>')
rep('El corte de diciembre es parcial;', 'El mes en curso es un corte parcial;')
rep('<footer>Informes Journeys · Noviembre y diciembre · Banca productiva · Tablero Financiero V2.0 · Datos agregados · Sin dependencias externas</footer>',
    '<footer>Informes Journeys · Banca productiva · Tablero Financiero V2.0 · Datos agregados · <span id="updated"></span></footer>')

# ---------- Código: datos fuera, meses dinámicos ----------
rex(r'<script>const MASTER=\[.*?\];const MASTERERR=\[.*?\];let DATA=MASTER\.filter\(x=>x\.date\.startsWith\(\'2026-12\'\)\),ERR=MASTERERR\.filter\(x=>x\.date\.startsWith\(\'2026-12\'\)\);',
    '<script type="text/plain" class="app">'
    "document.getElementById('period').innerHTML=PERIODS.slice().reverse().map(p=>`<option value=\"${p}\">${PNAME(p)}</option>`).join('');document.getElementById('period').value=LAST;"
    "let DATA=MASTER.filter(x=>x.date.startsWith(LAST)),ERR=MASTERERR.filter(x=>x.date.startsWith(LAST));")
rep('WhatsApp noviembre: envíos reconstruidos; diciembre: reportados.', 'Envíos de WhatsApp reportados por Salesforce.')
rep("'WhatsApp noviembre estimado; diciembre reportado'", "'Reportados por Salesforce'")
rep("const months=['2026-11','2026-12'],monthNames=['Noviembre','Diciembre'];", "const months=[PREV,LAST],monthNames=[PNAME(PREV),PNAME(LAST)];")
rep('<th>Noviembre</th><th>Diciembre</th><th>Variación dic. vs nov.</th>', '<th>${monthNames[0]}</th><th>${monthNames[1]}</th><th>Variación</th>')
rep("compareExport=[['Indicador','Noviembre','Diciembre',", "compareExport=[['Indicador',monthNames[0],monthNames[1],")
rep('Toques de campaña: 4 en noviembre y 2 en diciembre, según la referencia del equipo. Como aún no están identificados por contenido, aquí usamos los días de envío en orden como aproximación.',
    'Los toques de campaña aún no están identificados por contenido; aquí usamos los días de envío en orden como aproximación.')
rep("...['BAU','BREB','PAM','PYM'].map(x=>[x,x])", "...[...new Set(MASTER.map(x=>x.j))].sort().map(x=>[x,x])")
rep('Diciembre es un corte parcial.</p>', 'El mes en curso es un corte parcial.</p>')
rep("${!i&&ch==='WhatsApp'?'<small>Envíos reconstruidos desde tasa de entrega.</small>':''}", '')
rep("'comparativo_noviembre_diciembre.csv'", "'comparativo_meses.csv'", 2)
rex(r"\$\{\$\('period'\)\.value==='2026-11'\?'Noviembre · envíos WhatsApp reconstruidos':'Diciembre · envíos WhatsApp reportados'\}",
    "${PNAME($('period').value)} · envíos WhatsApp reportados por Salesforce")
rep("const mc={ref:'2026-11',cur:'2026-12',", "const mc={ref:PREV,cur:LAST,")
rep("const mcPeriods=[['2026-11','Noviembre 2026'],['2026-12','Diciembre 2026']];", "const mcPeriods=PERIODS.map(p=>[p,PNAME(p)]);")
rex(r"Diciembre es un corte parcial \(envíos observados hasta el 7\)\..*?\$\{wa\?'Envíos de noviembre reconstruidos; diciembre reportados directamente\.':''\}",
    'El mes en curso es un corte parcial. Un día de envío no necesariamente equivale a un toque de campaña; los toques aún no tienen correspondencia confirmada con los contenidos.')
rep("const es={month:'2026-12',", "const es={month:LAST,")
rep("const enames={'2026-11':'Noviembre 2026','2026-12':'Diciembre 2026'};const periods=['2026-11','2026-12'];",
    "const enames=Object.fromEntries(PERIODS.map(p=>[p,PNAME(p)]));const periods=[PREV,LAST];")
rex(r"return `Datos de Salesforce\. Noviembre: envíos observados del 20 al 27; diciembre: del 3 al 7 \(corte parcial\)\. \$\{es\.ch==='WhatsApp'\?'Envíos de noviembre reconstruidos; diciembre reportados\. ':''\}",
    "return `Datos de Salesforce por fecha de envío; el mes en curso es un corte parcial. ")
rep("'Noviembre frente a diciembre: qué cambió y qué necesita atención.'", "'Mes anterior frente al actual: qué cambió y qué necesita atención.'")
rep('Los 4 toques de noviembre y 2 de diciembre indicados por el equipo aún no están asociados a contenidos específicos. No se presentan como toques confirmados.',
    'Los toques de campaña aún no están asociados a contenidos específicos; no se presentan como toques confirmados.')
rep("'Comparar con noviembre →'", "'Comparar con el mes anterior →'")
rep(":'Noviembre y diciembre'))", ":'Comparativo mensual'))")
rep("const px={month:'2026-12',j:'',mode:'month',ref:'2026-11',cur:'2026-12',weekA:'2026-11-30',weekB:'2026-12-07',",
    "const px={month:LAST,j:'',mode:'month',ref:PREV,cur:LAST,weekA:'',weekB:'',")
rex(r"pnames=\{'2026-11':'Noviembre','2026-12':'Diciembre'\};", "pnames=Object.fromEntries(PERIODS.map(p=>[p,PNAME(p)]));")
rep("const weeks=[...new Set(MASTER.map(x=>monday(x.date)))].sort();",
    "const weeks=[...new Set(MASTER.map(x=>monday(x.date)))].sort();px.weekB=weeks[weeks.length-1]||'';px.weekA=weeks[weeks.length-2]||px.weekB;")
rep("const mopts=Object.entries(pnames).map(([v,t])=>[v,t+' 2026']);", "const mopts=Object.entries(pnames);")
rep(' Noviembre: denominador reconstruido.', '')
rep(' Los envíos de WhatsApp de noviembre son estimados.', '')

# Los tres bloques de código se ejecutan juntos con los datos del JSON.
s = s.replace('<script>\n// Executive layer', '<script type="text/plain" class="app">\n// Executive layer', 1)
s = s.replace('<script>\n// Executive redesign', '<script type="text/plain" class="app">\n// Executive redesign', 1)
if s.count('<script type="text/plain" class="app">') != 3:
    raise SystemExit("No se encontraron los 3 bloques de código")

left = [m for m in re.findall(r"2026-1[12]|[Nn]oviembre|[Dd]iciembre|reconstru", s)]
if left:
    raise SystemExit(f"Quedan referencias fijas: {left}")

# ---------- Cargador ----------
if modo == "equipo":
    data_url, sitelinks = "data/data.json", '<a href="companero/">Versión del compañero</a> · <a href="companero-clasico/">Clásica</a> · <label style="display:inline">Segmento <select id="segSel"><option value="">Toda banca productiva</option><option value="MIC">MIC</option><option value="PYM">PYM</option><option value="PRD">PRD</option><option value="Legacy">Antes del naming</option></select></label>'
else:
    data_url, sitelinks = "../data/companero.json", '<a href="../">Versión del equipo</a> · <a href="../companero-clasico/">Clásica</a>'
s = s.replace("__SITELINKS__", sitelinks)
loader = """<style>.sitelinks{font-size:13px;margin-right:auto;margin-left:14px}.sitelinks a{font-weight:650}.sitelinks select{padding:4px 8px;margin-left:4px}</style>
<script>
/* Cargador: lee los datos del día (Apps Script los actualiza cada mañana) y ejecuta el tablero. */
(function(){
  const M=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  const PNAME=p=>M[+p.slice(5,7)-1]+' '+p.slice(0,4);
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const seg=new URLSearchParams(location.search).get('seg')||'';
  const segSel=document.getElementById('segSel');
  if(segSel){segSel.value=seg;segSel.onchange=()=>{const u=new URL(location.href);segSel.value?u.searchParams.set('seg',segSel.value):u.searchParams.delete('seg');location.href=u.toString()};}
  fetch('__DATA__?v='+Date.now(),{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(J=>{
    let rows=J.rows||J.DATA,errs=J.errors||J.ERR,meta=J.meta||{};
    if(seg){rows=rows.filter(r=>r.seg===seg);const k=new Set(rows.map(r=>r.id+'|'+r.name+'|'+r.date));errs=errs.filter(e=>k.has(e.id+'|'+e.name+'|'+e.date));}
    const PERIODS=[...new Set(rows.map(r=>r.date.slice(0,7)))].sort();
    if(!PERIODS.length)throw new Error('sin envíos para esta selección');
    const LAST=PERIODS[PERIODS.length-1],PREV=PERIODS[PERIODS.length-2]||LAST;
    const dates=rows.map(r=>r.date).sort();
    document.getElementById('heroRange').textContent='Envíos del '+dates[0]+' al '+dates[dates.length-1]+' · Salesforce '+(meta.salesforce_generado||'')+' UTC';
    document.getElementById('pillScope').textContent='Medios directos · '+(PERIODS.length>1?PNAME(PERIODS[0])+' – ':'')+PNAME(LAST)+(seg?' · '+seg:'');
    document.getElementById('updated').textContent='Actualizado '+(meta.generado||'');
    const ms=document.getElementById('methodSource');
    if(ms)ms.innerHTML='<b>Fuente:</b> '+esc(meta.reporte||'Reporte diario de Salesforce')+' (generado '+esc(meta.salesforce_generado||'')+' UTC), leído a diario desde la carpeta SALESFORCE de Drive. '+rows.length+' filas de contenido y '+errs.length+' registros de error de WhatsApp en esta página. Envíos de WhatsApp reportados por Salesforce (ya no se reconstruyen). Aperturas, clics y bajas de email son acumulados a la fecha del reporte. Las filas de motivo de fallo se agregan sin duplicar envíos.';
    const code=[...document.querySelectorAll('script.app')].map(x=>x.textContent).join('\\n;\\n');
    new Function('MASTER','MASTERERR','PERIODS','PNAME','PREV','LAST',code)(rows,errs,PERIODS,PNAME,PREV,LAST);
  }).catch(e=>{document.querySelector('main').insertAdjacentHTML('afterbegin','<div class="panel" style="border-left:4px solid #b66b32"><b>No se pudieron cargar los datos</b> ('+esc(e.message)+'). Abre el tablero desde su enlace web.</div>')});
})();
</script>""".replace("__DATA__", data_url)
head, sep, tail = s.rpartition("</body></html>")
if not sep:
    raise SystemExit("Falta </body></html> al final")
s = head + loader + sep + tail
open(out_path, "w", encoding="utf-8").write(s)
print("OK", out_path, len(s))
