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

# ---------- Bench interno productivo y journeys por mes ----------
HELPERS = r"""var BENCH_REF='auto';
function ini(x){if(x&&typeof x==='object'&&x.ini)return x.ini;const nm=v=>String(v||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();const r=typeof x==='string'?{j:x}:x,j=nm(r.j),t=j.split(/[^a-z0-9]+/),txt=nm(r.subject)+' '+nm(r.name);if(t.includes('con')||t.includes('hop')||j.includes('conservacion')||/hola[^a-z0-9]*perdid/.test(txt))return 'con';if(t.includes('adq')||t.includes('onb')||j.includes('onboarding'))return 'adq';return 'prof'}
var JINI=null;function jini(j){if(!JINI){JINI={};MASTER.forEach(r=>{const i=ini(r);if(!JINI[r.j]||i==='con'||(i==='adq'&&JINI[r.j]==='prof'))JINI[r.j]=i})}return JINI[j]||ini(j)}
function iniName(i){return {adq:'Adquisición',prof:'Profundización',con:'Conservación'}[i]||i}
function benchBase(x){if(BENCH_REF!=='auto')return BENCH_REF;return ini(x)==='con'?'ina':'act'}
function benchFor(base,ch,k){const B={act:{WhatsApp:{dr:[80,90],or:[60,64]},Email:{dr:[95,98],or:[18,20],ctr:[.5,1],ctor:[2.5,4.5]}},ina:{WhatsApp:{dr:[75,80],or:[60,64]},Email:{dr:[90,92],or:[14,18],ctr:[.5,1],ctor:[2.5,4.5]}}};return (B[base]&&B[base][ch]&&B[base][ch][k])||null}
function benchState(v,b){if(v==null||!b)return '';return v<b[0]?'low':v>b[1]?'high':'ok'}
function benchName(b){return b==='ina'?'rangos de Conservación':'rangos de Profundización'}
function benchSelect(attr){return `<div class="mediumChoice"><label>Referencia del bench</label><select ${attr}><option value="auto" ${BENCH_REF==='auto'?'selected':''}>Automática (conservación / profundización)</option><option value="act" ${BENCH_REF==='act'?'selected':''}>Profundización (Activos)</option><option value="ina" ${BENCH_REF==='ina'?'selected':''}>Conservación (Inactivos)</option></select></div>`}
function benchLegend(){return '<span class="status low">Bajo</span> <span class="status ok">Bien</span> <span class="status high">Destacado</span> <span class="status na">Sin rango en el bench</span>'}
function jsel(home){const g=[];const fd=d=>d.slice(8,10)+'/'+d.slice(5,7);const add=(label,rows)=>{const by={};rows.filter(r=>r.s>0||r.d>0).forEach(r=>{(by[r.j]=by[r.j]||new Set()).add(r.date)});const last=j=>[...by[j]].sort().pop();const js=Object.keys(by).sort((a,b)=>last(b).localeCompare(last(a))||a.localeCompare(b));if(js.length)g.push([label,js.map(j=>{const ds=[...by[j]].sort();return [j,j+' · '+(ds.length>4?fd(ds[0])+' a '+fd(ds[ds.length-1])+' ('+ds.length+' días)':ds.map(fd).join(', '))]})])};
if(home)px.month.split(',').slice().sort().reverse().forEach(m=>add(PNAME(m),MASTER.filter(r=>r.date.startsWith(m))));
else if(px.mode==='week')[px.weekB,px.weekA].filter((w,i,a)=>w&&a.indexOf(w)===i).forEach(w=>add('Semana '+fmtDate(w)+' – '+fmtDate(sunday(w)),MASTER.filter(r=>monday(r.date)===w)));
else [...new Set((px.cur+','+px.ref).split(',').filter(Boolean))].sort().reverse().forEach(m=>add(PNAME(m),MASTER.filter(r=>r.date.startsWith(m))));
return jpicker(g,'pro')}
var JSET=[],JPOPEN='',INI_SEL='',JWANT=[],JFAMSEL=[];
function jsync(){JWANT=JSET.slice();JFAMSEL=JFAMSEL.filter(f=>(JFAMALL[f]||[]).length&&(JFAMALL[f]||[]).every(j=>JSET.includes(j)))}
function jok(j){return (!INI_SEL||jini(j)===INI_SEL)&&(!JSET.length||JSET.includes(j))}
function jumb(f){return /^NBE /.test(f)||/^Pymes Bre-B/i.test(f)||/^MIC Pre(oferta|aprobad)/i.test(f)}
function jbody(groups){const X='\u0001',M={},ord=[];const DT={};groups.forEach(([l,os])=>os.forEach(([j,t])=>{const parts=t.split(' · '),last=parts.pop();if(!M[j]){M[j]=[j,parts.join(' · ')];ord.push(j)}const ds=DT[j]=DT[j]||new Set();const m=last.match(/^(\d\d\/\d\d) a (\d\d\/\d\d) \((\d+) días\)$/);if(m){ds.add(m[1]);ds.add(m[2]);ds.n=(ds.n||0)+(+m[3])-2}else (last.match(/\d\d\/\d\d/g)||[]).forEach(x=>ds.add(x))}));ord.forEach(j=>{const ds=[...DT[j]].sort((x,y)=>(x.slice(3)+x.slice(0,2)).localeCompare(y.slice(3)+y.slice(0,2))),n=ds.length+(DT[j].n||0);M[j][1]+=' · '+(n>4?ds[0]+' a '+ds[ds.length-1]+' ('+n+' días)':ds.join(', '))});
  const lastD=j=>{const ds=(M[j][1].match(/\d\d\/\d\d/g)||[]).map(x=>x.slice(3)+x.slice(0,2));return ds.sort().pop()||''};
  const os=ord.map(j=>M[j]),fl={};os.forEach(o=>{const f=famOf(o[0]);fl[f]=[lastD(o[0]),fl[f]?fl[f][0]:''].sort().pop()});
  const sortO=a=>a.slice().sort((x,y)=>{const fx=famOf(x[0]),fy=famOf(y[0]);return (fl[fy]||'').localeCompare(fl[fx]||'')||fx.localeCompare(fy)||lastD(y[0]).localeCompare(lastD(x[0]))});
  const nbe=sortO(os.filter(o=>jumb(famOf(o[0])))),rest=sortO(os.filter(o=>!jumb(famOf(o[0]))));
  const months=groups.length>1?`<div class="jpick-months"><span>Seleccionar por ${groups[0][0].startsWith('Semana')?'semana':'mes'}:</span>${groups.map(([l,g])=>`<label><input type="checkbox" data-jgroup="${esc(g.map(o=>o[0]).join(X))}" ${JSET.length&&g.every(o=>JSET.includes(o[0]))?'checked':''}> ${esc(l)} <small>(${g.length})</small></label>`).join('')}</div>`:groups.map(([l,g])=>`<label class="jpick-h"><input type="checkbox" data-jgroup="${esc(g.map(o=>o[0]).join(X))}" ${JSET.length&&g.every(o=>JSET.includes(o[0]))?'checked':''}> ${esc(l)} · ${g.length} journeys</label>`).join('');
  const nf=[...new Set(nbe.map(o=>famOf(o[0])))].length;
  const umb=nbe.length?`<div class="jpick-umb"><label class="jpick-h jpick-umbh"><input type="checkbox" data-jumb="1" data-jgroup="${esc(nbe.map(o=>o[0]).join(X))}" ${JSET.length&&nbe.every(o=>JSET.includes(o[0]))?'checked':''}> NBE · ${nf} campañas · ${nbe.length} journeys</label>${jfam(nbe)}</div>`:'';
  return months+umb+(rest.length?`<div class="jpick-group">${nbe.length?'<p class="jpick-h" style="margin-top:10px">Otras campañas</p>':''}${jfam(rest)}</div>`:'')}
function jlabel(){return (INI_SEL?iniName(INI_SEL)+' · ':'')+(!JSET.length?'Todos los journeys':JSET.join(', '))}
function jpicker(groups,id){const all0=[...new Set(groups.flatMap(g=>g[1].map(o=>o[0])))];const cnt={adq:0,prof:0,con:0};all0.forEach(j=>cnt[jini(j)]++);groups=groups.map(([l,os])=>[l,os.filter(o=>!INI_SEL||jini(o[0])===INI_SEL)]).filter(g=>g[1].length);const all=[...new Set(groups.flatMap(g=>g[1].map(o=>o[0])))];JFAMALL={};all.forEach(j=>{const f=famOf(j);(JFAMALL[f]=JFAMALL[f]||[]).push(j)});JSET=[...new Set([...JWANT.filter(j=>all.includes(j)),...all.filter(j=>JFAMSEL.includes(famOf(j)))])];const only=INI_SEL?null:['adq','prof','con'].find(i=>JSET.length&&JSET.length===cnt[i]&&JSET.every(j=>jini(j)===i));const fset=[...new Set(JSET.map(famOf))],fam1=JSET.length>1&&fset.length===1?fset[0]:null,famAll=fam1?all.filter(j=>famOf(j)===fam1).length===JSET.length:false;const lab=famAll?fam1+' · '+JSET.length+' versiones':!JSET.length?'Todos los journeys'+(INI_SEL?' de '+iniName(INI_SEL).toLowerCase():'')+' ('+all.length+')':only?iniName(only)+' · '+JSET.length+' journeys':JSET.length===1?JSET[0]:JSET.length+' journeys seleccionados';const X='\u0001';
return `<div class="ini-seg"><label>Iniciativa</label><div class="ini-btns">${[['','Todas',all0.length],...['adq','prof','con'].map(i=>[i,iniName(i),cnt[i]])].map(([v,t,n])=>`<button type="button" data-inisel="${v}" class="${v?'ini-'+v:''} ${INI_SEL===v?'on':''}" ${n||!v?'':'disabled'}>${t} <b>${n}</b></button>`).join('')}</div></div><div class="jpick"><label>Journeys (según meses con envíos)</label><details data-jpick="${id}" ${JPOPEN===id?'open':''}><summary title="${esc(jlabel())}">${esc(lab)}</summary><div class="jpick-body"><div class="jpick-actions"><button type="button" data-jall>Ver todos</button><small class="jpick-help">Marca uno o varios journeys${INI_SEL?' de '+iniName(INI_SEL).toLowerCase():''}. Las versiones de cada campaña aparecen juntas aunque sean de meses distintos.</small></div>${jbody(groups)}</div></details></div>`}
function inP(d,p){return String(p).split(',').some(m=>m&&d.startsWith(m))}
function consecM(ms){for(let i=1;i<ms.length;i++){const [y,m]=ms[i-1].split('-').map(Number),[y2,m2]=ms[i].split('-').map(Number);if(y2*12+m2-(y*12+m)!==1)return false}return true}
function pLabel(p){const ms=String(p).split(',').filter(Boolean).sort();if(ms.length<=1)return PNAME(ms[0]||LAST);const mon=m=>PNAME(m).split(' ')[0],yrs=[...new Set(ms.map(m=>m.slice(0,4)))];if(consecM(ms))return mon(ms[0])+(yrs.length>1?' '+ms[0].slice(0,4):'')+' – '+PNAME(ms[ms.length-1])+' ('+ms.length+' meses)';return ms.map(m=>mon(m).slice(0,3)+(yrs.length>1?' '+m.slice(0,4):'')).join(', ')+(yrs.length===1?' '+yrs[0]:'')+' ('+ms.length+' meses)'}
var PERIOD_SEL=LAST,MPOPEN='';
function monthInfo(m){const rs=MASTER.filter(r=>r.date.startsWith(m));return new Set(rs.map(r=>r.j)).size+' journeys · '+Math.round(rs.reduce((s,r)=>s+r.s,0)).toLocaleString('es-CO')+' envíos'}
function mpicker(key,label,val){const sel=String(val).split(',').filter(Boolean),ms=PERIODS.slice().reverse(),yrs=[...new Set(PERIODS.map(p=>p.slice(0,4)))].reverse();const quick=[['Último mes',[LAST]],['Últimos 3',PERIODS.slice(-3)],['Últimos 6',PERIODS.slice(-6)],...yrs.map(y=>['Año '+y,PERIODS.filter(p=>p.startsWith(y))])];
return `<div class="mpick"><label>${label}</label><details data-mpick="${key}" ${MPOPEN===key?'open':''}><summary title="${esc(pLabel(val))}">${esc(pLabel(val))}</summary><div class="jpick-body mpick-body"><div class="jpick-actions">${quick.map(([t,v])=>`<button type="button" data-mset="${v.join(',')}" class="${v.join(',')===sel.join(',')?'on':''}">${t}</button>`).join('')}</div><small class="jpick-help">Marca uno o varios meses; se suman en el análisis.</small>${ms.map(m=>`<label class="jpick-o"><input type="checkbox" value="${m}" ${sel.includes(m)?'checked':''}> <span>${PNAME(m)} <small class="muted">· ${monthInfo(m)}</small></span></label>`).join('')}</div></details></div>`}
function bindMpick(root,cb){root.querySelectorAll('details[data-mpick]').forEach(d=>{const key=d.dataset.mpick,set=v=>{MPOPEN=key;cb(key,v)};d.ontoggle=()=>{MPOPEN=d.open?key:(MPOPEN===key?'':MPOPEN)};d.querySelectorAll('input[value]').forEach(i=>i.onchange=()=>{const v=[...d.querySelectorAll('input[value]:checked')].map(x=>x.value).sort();if(!v.length){i.checked=true;return}set(v.join(','))});d.querySelectorAll('[data-mset]').forEach(b=>b.onclick=()=>set(b.dataset.mset))})}
function heatSort(a,b){const k=(document.getElementById('heatSort')||{}).value||'s';const v=x=>x[k]==null||(x.ch==='WhatsApp'&&(k==='ctr'||k==='ctor'))?-Infinity:x[k];return v(b)-v(a)}
var TSORT={};
function cellVal(td){const t=(td.innerText||td.textContent||'').trim().split('·')[0].trim();if(!t||/^(—|sin datos|sin comparación)/i.test(t))return null;if(/^\d{4}-\d{2}-\d{2}/.test(t))return t;const m=t.replace(/\s/g,'').match(/^[-+]?[\d.]*\d(,\d+)?/);if(m)return parseFloat(m[0].replace(/\./g,'').replace(',','.'));return t.toLowerCase()}
function tkey(table){const host=table.parentElement&&table.parentElement.closest('[id]');const all=[...(host||document).querySelectorAll('table')];return (host?host.id:'doc')+'#'+all.indexOf(table)}
function applySort(table){const st=TSORT[tkey(table)],tb=table.tBodies[0];if(!st||!tb)return;const rows=[...tb.rows],fixed=rows.filter(r=>r.querySelector('th')),data=rows.filter(r=>!r.querySelector('th'));const val=r=>r.cells[st.i]?cellVal(r.cells[st.i]):null;const sorted=data.slice().sort((a,b)=>{const x=val(a),y=val(b);if(x===y)return 0;if(x==null)return 1;if(y==null)return -1;const c=typeof x==='number'&&typeof y==='number'?x-y:String(x).localeCompare(String(y),'es');return st.dir==='asc'?c:-c});if(sorted.every((r,i)=>r===data[i]))return;sorted.concat(fixed).forEach(r=>tb.appendChild(r))}
function markHead(table){if(!table.tHead||!table.tHead.rows[0])return;const st=TSORT[tkey(table)];[...table.tHead.rows[0].cells].forEach((th,i)=>{th.classList.remove('sort-asc','sort-desc');if(st&&st.i===i)th.classList.add('sort-'+st.dir)})}
if(!window.__tsort){window.__tsort=1;const mainEl=document.querySelector('main');document.addEventListener('click',e=>{const th=e.target.closest('main table thead th');if(!th||e.target.closest('select,button,input'))return;const table=th.closest('table');if(/^indicador$/i.test((table.tHead.rows[0].cells[0].innerText||'').trim()))return;const k=tkey(table),i=th.cellIndex,cur=TSORT[k],r0=table.tBodies[0]&&table.tBodies[0].rows[0],fv=r0&&r0.cells[i]?cellVal(r0.cells[i]):null;TSORT[k]={i,dir:cur&&cur.i===i?(cur.dir==='desc'?'asc':'desc'):(typeof fv==='number'?'desc':'asc')};applySort(table);markHead(table)});
const mo=new MutationObserver(()=>{mo.disconnect();document.querySelectorAll('main table').forEach(t=>{if(TSORT[tkey(t)]){applySort(t);markHead(t)}});mo.observe(mainEl,{childList:true,subtree:true})});mo.observe(mainEl,{childList:true,subtree:true})}
function famOf(j){if(window.FAMMAP&&FAMMAP[j])return FAMMAP[j];return String(j).toLowerCase().replace(/^j\d+[_\s]*/,'').replace(/[_\s]*\d{6,8}$/,'').replace(/\s+/g,'').replace(/_+/g,'_')}
function jopt(v,t,sub){return `<label class="jpick-o${sub?' jpick-sub':''}" title="${esc((window.TECH||{})[v]||'')}"><input type="checkbox" value="${esc(v)}" ${JSET.includes(v)?'checked':''}> <span>${esc(t)} <i class="ini-tag ini-${jini(v)}">${iniName(jini(v))}</i></span></label>`}
var JFAMALL={};function jfam(os){const fams=[],by={};os.forEach(o=>{const f=famOf(o[0]);if(!by[f]){by[f]=[];fams.push(f)}by[f].push(o)});return fams.map(f=>{const vs=by[f],ids=JFAMALL[f]||vs.map(o=>o[0]);if(ids.length===1)return jopt(vs[0][0],vs[0][1]);const extra=ids.length-vs.length;return `<label class="jpick-o jpick-fam"><input type="checkbox" data-jgroup="${esc(ids.join('\u0001'))}" ${ids.every(v=>JSET.includes(v))?'checked':''}> <span><b>${esc(f)}</b> · ${ids.length} versiones${extra>0?' en los meses elegidos':''} (todas)</span></label>`+vs.map(o=>jopt(o[0],o[1],1)).join('')}).join('')}
function bindJpick(root,cb0){const cb=()=>{jsync();cb0()};root.querySelectorAll('[data-inisel]').forEach(b=>b.onclick=()=>{INI_SEL=b.dataset.inisel;JSET=JSET.filter(j=>!INI_SEL||jini(j)===INI_SEL);cb()});root.querySelectorAll('details[data-jpick]').forEach(d=>{const id=d.dataset.jpick;d.ontoggle=()=>{JPOPEN=d.open?id:(JPOPEN===id?'':JPOPEN)};d.querySelectorAll('input[value]').forEach(i=>i.onchange=()=>{JSET=i.checked?[...new Set([...JSET,i.value])]:JSET.filter(x=>x!==i.value);JPOPEN=id;cb()});d.querySelectorAll('[data-jgroup]').forEach(i=>i.onchange=()=>{const js=i.dataset.jgroup.split('\u0001');{const fs=[...new Set(js.map(famOf))];if(fs.length===1||i.dataset.jumb)JFAMSEL=i.checked?[...new Set([...JFAMSEL,...fs])]:JFAMSEL.filter(x=>!fs.includes(x))}JSET=i.checked?[...new Set([...JSET,...js])]:JSET.filter(x=>!js.includes(x));JPOPEN=id;cb()});const a=d.querySelector('[data-jall]');if(a)a.onclick=()=>{JSET=[];JFAMSEL=[];JPOPEN=id;cb()};d.querySelectorAll('[data-jini]').forEach(b=>b.onclick=()=>{const all=[...new Set([...d.querySelectorAll('input[value]')].map(x=>x.value))];JSET=all.filter(j=>jini(j)===b.dataset.jini);JPOPEN=id;cb()})})}
var ASET=[],AWANT=[],APOPEN=false,AQ='',MSET=[],MWANT=[],MCOPEN=false;
function mkey(x){return (x.mc||'')+(x.grpc?' · Conservados':'')}
function mok(x){return !MSET.length||MSET.includes(mkey(x))}
function mlabel(){return !MSET.length?'Todas las campañas':MSET.length===1?MSET[0]:MSET.length+' campañas'}
function drawMCpick(){const el=document.getElementById('mcpickAdv');if(!el)return;const ch=document.getElementById('channel').value;const vol={};DATA.filter(x=>jok(x.j)&&(!ch||x.ch===ch)&&x.mc).forEach(x=>{const k=mkey(x);vol[k]=(vol[k]||0)+x.s});const keys=Object.keys(vol).sort((a,b)=>vol[b]-vol[a]);MSET=MWANT.filter(k=>keys.includes(k));
  const con=keys.filter(k=>k.endsWith(' · Conservados')),rest=keys.filter(k=>!k.endsWith(' · Conservados'));const opt=k=>`<label class="jpick-o"><input type="checkbox" value="${esc(k)}" ${MSET.includes(k)?'checked':''}> <span>${esc(k.replace(' · Conservados',''))} <small class="muted">· ${Math.round(vol[k]).toLocaleString('es-CO')} envíos</small></span></label>`;
  el.innerHTML=`<div class="mpick cpick"><label>Campaña del mensaje</label><details data-mcpick ${MCOPEN?'open':''}><summary title="${esc(mlabel())}">${esc(mlabel())}</summary><div class="jpick-body"><div class="jpick-actions"><button type="button" data-mcall class="${MSET.length?'':'on'}">Todas</button></div><small class="jpick-help">Agrupa los mensajes por su campaña aunque salgan por journeys distintos (por ejemplo, Bre-B de NBE Bre-B, NBE Pymes y NBE BAU).</small>${con.length?`<p class="jpick-h">NBE · Conservados · ${con.length}</p>`+con.map(opt).join(''):''}${rest.length?`<p class="jpick-h">${con.length?'Otras campañas':'Campañas'} · ${rest.length}</p>`+rest.map(opt).join(''):''}</div></details></div>`;
  const d=el.querySelector('details');d.ontoggle=()=>{MCOPEN=d.open};const go=()=>{MWANT=MSET.slice();MCOPEN=true;updateActivities();render()};
  el.querySelectorAll('input[type=checkbox]').forEach(i=>i.onchange=()=>{MSET=i.checked?[...new Set([...MSET,i.value])]:MSET.filter(x=>x!==i.value);go()});el.querySelector('[data-mcall]').onclick=()=>{MSET=[];go()}}
document.addEventListener('click',e=>{const d=document.querySelector('details[data-mcpick][open]');if(d&&!d.contains(e.target)){d.open=false;MCOPEN=false}});
function aok(nm){return !ASET.length||ASET.includes(nm)}
function alabel(){return !ASET.length?'Todos los contenidos':ASET.length===1?ASET[0]:ASET.length+' contenidos'}
function bH(x,v,k){const b=benchFor(benchBase(x),x.ch,k);return b&&v!=null?{__h:heat(v,b)}:pct(v)}
function bv(v,p,ch,k,base){const b=p?benchFor(base,ch,k):null;return b&&v!=null?heat(v,b):(v==null?'Sin datos':p?pct(v):n(v))}
function bcol(v,b,def){const st=benchState(v,b);return st?{low:'#e0a526',ok:'#2e9e6b',high:'#176b50'}[st]:def}
function mixBase(rs){const bb=[...new Set(rs.map(r=>benchBase(r)))];return bb.length===1?bb[0]:'act'}
/* Pruebas A/B: detecta piezas marcadas como test/prueba y las compara con su pieza de control */
function abDesc(names){const L=names.map(x=>String(x||'').toLowerCase().trim());return (window.PRUEBAS||[]).find(p=>p.piezas.some(z=>L.some(n=>n.includes(String(z).toLowerCase().trim()))))||null}
function abIni(k){return `<span class="abini ${k}">${iniName(k)}</span>`}
function abLbl(cf){return cf>=.95?'<span class="ablbl">🏆 Ganador</span>':'<span class="ablbl prov">Va ganando</span>'}
function abDescHtml(d){return d?`<div class="abdesc"><b>Propósito:</b> ${esc(d.proposito||'')}<div class="abvs"><span class="abtag c">Control</span> ${esc(d.control||'')} <span class="abvsx">vs.</span> <span class="abtag t">Test</span> ${esc(d.test||'')}</div></div>`:''}
function abIsT(nm){return /(^|[^a-z])(test|prueba)/i.test(String(nm||''))}
function abPiece(nm){const m=String(nm||'').toLowerCase().match(/(?:email|mail|whatsapp|whastapp|whats|wa)[_\s]?(\d+)/);return m?m[1]:''}
function abPhi(z){const t=1/(1+0.2316419*Math.abs(z)),d=0.3989423*Math.exp(-z*z/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return z>0?1-p:p}
function abConf(o1,d1,o2,d2){if(!d1||!d2)return 0;const p1=o1/d1,p2=o2/d2,pp=(o1+o2)/(d1+d2),se=Math.sqrt(pp*(1-pp)*(1/d1+1/d2));if(!se)return 0;return 2*abPhi(Math.abs((p2-p1)/se))-1}
function abToks(nm){return String(nm||'').toLowerCase().replace(/([a-z])(\d)/g,'$1 $2').split(/[^a-z0-9]+/).filter(x=>x&&!/^\d+$/.test(x)&&!/^(test\w*|prueba\w*|email|mail|whatsapp|whastapp|whats|wa|mic|pym|prd|prof|tx|us|c|j)$/.test(x))}
function abBest(t,list){const tt=abToks(t.namet);const sc=list.map(c=>abToks(c.namet).filter(x=>tt.includes(x)).length),mx=Math.max(0,...sc);return mx>0?list.filter((c,i)=>sc[i]===mx):list}
var HIST=new Set(),HISTF={};
function abFind(rs){HIST=new Set();HISTF={};const G={};rs.forEach(r=>{const k=(r.jt||r.j)+'|'+r.ch;(G[k]=G[k]||[]).push(r)});const out=[];
  Object.values(G).forEach(g=>{const M={};g.forEach(r=>{const t=r.namet||r.name;const m=M[t]=M[t]||{namet:t,name:r.name,rows:[],dates:new Set()};m.rows.push(r);m.dates.add(r.date)});
    const mats=Object.values(M),tests=mats.filter(m=>abIsT(m.namet)),cand=mats.filter(m=>!abIsT(m.namet));if(!tests.length)return;
    const byCtrl={};tests.forEach(t=>{const pc=abPiece(t.namet),sd=c=>[...c.dates].some(d=>t.dates.has(d)),sp=c=>abPiece(c.namet)===pc;
      let ctrl=cand.filter(c=>sd(c)&&sp(c));if(!ctrl.length)ctrl=abBest(t,cand.filter(sd));if(!ctrl.length)ctrl=abBest(t,cand.filter(sp));let prev=null;if(!ctrl.length&&(window.ABMODO==='full'||(abDesc([t.namet])||{}).tipo==='canal')){{const f=famOf(t.rows[0].j),k=t.rows[0].jt||t.rows[0].j;HIST.add(f);HISTF[f]=[...new Set([...(HISTF[f]||[]),k])]}return}
      const key=ctrl.map(c=>c.namet).sort().join('|')+'|'+(prev||'');(byCtrl[key]=byCtrl[key]||{ctrl,tests:[],prev}).tests.push(t)});
    Object.values(byCtrl).forEach(x=>out.push({j:g[0].j,ch:g[0].ch,ini:ini(g[0]),ctrl:x.ctrl,tests:x.tests,prev:x.prev,rows:g}))});
  return out.sort((a,b)=>[...b.tests[0].dates].sort().pop().localeCompare([...a.tests[0].dates].sort().pop()))}
function abHist(fam){const SRC=(typeof MASTER!=='undefined'?MASTER:DATA),jts=HISTF[fam]||[];const all=SRC.filter(r=>jts.includes(r.jt||r.j));if(!all.length)return null;const j0=all[0],d0=all.map(r=>r.date).sort()[0],jt=jts[0];
  const J={};(typeof MASTER!=='undefined'?MASTER:DATA).forEach(r=>{const k=r.jt||r.j;if(jts.includes(k)||famOf(r.j)!==fam)return;(J[k]=J[k]||[]).push(r)});
  const prevs=Object.values(J).filter(rs=>!rs.some(r=>abIsT(r.namet||r.name))&&rs.map(r=>r.date).sort()[0]<d0).sort((a,b)=>b.map(r=>r.date).sort()[0].localeCompare(a.map(r=>r.date).sort()[0])).slice(0,2);
  return {jt,jts,j:j0.j,fam,ini:ini(j0),test:all,prevs}}
function abPick(spec){const SRC=(typeof MASTER!=='undefined'?MASTER:DATA),jl=String(spec.journey||'').toLowerCase().trim(),pl=String(spec.pieza||'').toLowerCase().trim();const il=String(spec.id||'').toLowerCase();return SRC.filter(r=>((il&&String(r.id||'').toLowerCase()===il)||(!jl||String(r.jt||r.j).toLowerCase().replace(/\s+/g,' ').includes(jl.replace(/\s+/g,' '))))&&(!pl||String(r.namet||r.name).toLowerCase().trim()===pl||String(r.namet||r.name).toLowerCase().includes(pl)))}
function renderCanal(h,DS){const pairs=(DS.comparaciones||[]).map(c=>({T:abPick(c.test||{}),C:abPick(c.control||{})})).filter(x=>x.T.length&&x.C.length);
  if(!pairs.length)return renderHist(h);
  const body=pairs.map(({T,C})=>{const a=stats(T),b=stats(C),ta=T[0].ch,cb=C[0].ch,bt=mixBase(T),bc=mixBase(C);
    const vio=x=>x.s?100*x.o/x.s:0,lab=x=>x==='WhatsApp'?'Lectura':'Apertura';
    const cfW=abConf(b.o,b.s,a.o,a.s),tW=vio(a)>=vio(b);const line=(tag,rs,x,ch,base,desc)=>`<tr class="${(tag==='Test')===tW?'ablead':''}"><td class="wrap"><div class="crow">${cThumb(rs[0].namet||rs[0].name)}<div><span class="abtag ${tag==='Test'?'t':'c'}">${tag}</span> <small class="abvar">${esc(desc)}</small><br><b>${esc(rs[0].j)}</b>${(tag==='Test')===tW?abLbl(cfW):''}<br><small class="muted" title="${esc([...new Set(rs.map(r=>r.namet||r.name))].join(' | '))}">${ch} · ${esc([...new Set(rs.map(r=>r.name))].join(' · '))} · ${[...new Set(rs.map(r=>r.date))].sort().map(fmtDate).join(', ')}</small></div></div></td><td>${n(x.s)}</td><td>${n(x.d)}</td><td>${bv(x.dr,1,ch,'dr',base)}</td><td>${n(x.o)}</td><td><small class="muted">${lab(ch)}</small><br>${bv(x.or,1,ch,'or',base)}</td><td><b>${pct(vio(x))}</b></td></tr>`;
    const dv=k=>{const v=k==='vio'?vio(a)-vio(b):(a[k]||0)-(b[k]||0);return `<small class="${v>0?'up':v<0?'down':''}">${v>0?'+':''}${String(v.toFixed(Math.abs(v)<1?2:1)).replace('.',',')} pp</small>`};
    const cf=abConf(b.o,b.s,a.o,a.s),win=vio(a)>vio(b);
    const ver=cf>=.95?`<span class="abwin ${win?'t':'c'}">${win?'gana el test':'gana el envío anterior'}</span>: ${win?'más':'menos'} personas vieron el mensaje sobre lo enviado (${pct(vio(a))} vs. ${pct(vio(b))}, ${Math.round(cf*100)} % de confianza)`:`sin diferencia clara en personas que vieron el mensaje (${Math.round(cf*100)} % de confianza)`;
    return `<div class="tablewrap"><table><thead><tr><th>Envío</th><th>Envíos</th><th>Entregas</th><th>Entrega</th><th>Vieron el mensaje</th><th>Lectura / apertura</th><th>Vieron sobre lo enviado</th></tr></thead><tbody>${line('Control',C,b,cb,bc,DS.control||'Envío anterior')}${line('Test',T,a,ta,bt,DS.test||'Test')}<tr class="ablift"><td><small>Diferencia test vs. control</small></td><td><small>${a.s-b.s>0?'+':''}${n(a.s-b.s)}</small></td><td></td><td>${dv('dr')}</td><td><small>${a.o-b.o>0?'+':''}${n(a.o-b.o)}</small></td><td>${dv('or')}</td><td>${dv('vio')}</td></tr></tbody></table></div><ul class="abverd"><li>${ver}</li><li>Entrega: ${pct(a.dr)} (${ta}) vs. ${pct(b.dr)} (${cb}).</li></ul>`}).join('');
  const chT=[...new Set(pairs.flatMap(x=>[x.T[0].ch,x.C[0].ch]))];return `<div class="panel abcard"><div class="abhead"><div><h3>${esc(DS.nombre||h.fam)} · ${esc(pairs[0].T[0].ch)} vs. ${esc(pairs[0].C[0].ch)}${abIni(h.ini)}</h3><small class="muted">Prueba de canal: se compara con el envío anterior de la campaña con un público de tamaño parecido.</small></div></div>${abDescHtml(DS)}${body}<p class="muted" style="margin:8px 0 0;font-size:12.5px">Como cambian el canal y el creativo al mismo tiempo, la diferencia muestra el efecto de los dos juntos, no solo del creativo. La lectura de WhatsApp y la apertura de email se miden distinto; por eso el indicador principal es <b>vieron sobre lo enviado</b> (lecturas o aperturas ÷ envíos), que compara el alcance real con públicos de tamaño parecido. Cada tasa se colorea con el bench de su canal.</p></div>`}
function renderHist(h){const DS=abDesc(h.test.filter(r=>abIsT(r.namet||r.name)).map(r=>r.namet||r.name));const chs=[...new Set([...h.test,...h.prevs.flat()].map(r=>r.ch))].sort();
  const lab=rs=>rs[0].j,dts=rs=>[...new Set(rs.map(r=>r.date))].sort().map(fmtDate).join(', ');
  const sec=chs.map(ch=>{const T0a=h.test.filter(r=>r.ch===ch);const kO=ch==='WhatsApp'?'Lectura':'Apertura';const cols=[['s','Envíos',0],['d','Entregas',0],['dr','Entrega',1],['or',kO,1],...(ch==='Email'?[['ctr','CTR',1],['ctor','CTOR',1]]:[])];
    const tk=[...new Set(h.test.filter(r=>abIsT(r.namet||r.name)).flatMap(r=>abToks(r.namet||r.name)))];const pick=rs=>{const c=rs.filter(r=>r.ch===ch);if(!tk.length)return c;const m=c.filter(r=>abToks(r.namet||r.name).some(x=>tk.includes(x)));return m.length?m:c};
    const T0=pick(T0a.length?T0a:[]).length?pick(T0a):T0a;const P=h.prevs.map(pick).filter(x=>x.length);const base=mixBase([...T0,...P.flat()]);
    const line=(tag,rs,lead)=>{const a=stats(rs);return `<tr class="${lead?'ablead':''}"><td class="wrap"><span class="abtag ${tag==='Anterior'?'c':'t'}">${tag}</span>${DS&&tag!=='Tests juntos'?` <small class="abvar">${esc(tag==='Anterior'?DS.control:DS.test)}</small>`:''} <b>${esc(tag==='Tests juntos'?'Todos los envíos con test':lab(rs))}</b>${lead||''}<br><small class="muted" title="${esc([...new Set(rs.map(r=>r.namet||r.name))].join(' | '))}">${esc([...new Set(rs.map(r=>r.name))].join(' · '))} · ${dts(rs)}</small></td>${cols.map(([k,_,p])=>`<td>${p?bv(a[k],1,ch,k,base):n(a[k])}</td>`).join('')}</tr>`};
    if(!T0.length)return '';
    if(!P.length)return `<h4 class="abch">${ch}</h4><div class="tablewrap"><table><thead><tr><th>Envío</th>${cols.map(c=>`<th>${c[1]}</th>`).join('')}</tr></thead><tbody>${line('Test',T0)}</tbody></table></div><p class="muted" style="margin:6px 0 0">No hubo envíos anteriores de esta campaña por ${ch}: este medio solo se compara contra el bench.</p>`;
    const T=stats(T0),C=stats(P.flat());const tWin=(T.or||0)>=(C.or||0),hcf=Math.min(T.d,C.d)<300?0:abConf(C.o,C.d,T.o,T.d),PS=P.map(stats),pb=PS.reduce((bi,x,i)=>(x.or||0)>(PS[bi].or||0)?i:bi,0);
    const diff=`<tr class="ablift"><td><small>Diferencia vs. ${P.length===1?'el envío anterior':'los '+P.length+' anteriores (juntos)'}</small></td>${cols.map(([k,_,p])=>{if(!p)return '<td></td>';const dv=(T[k]||0)-(C[k]||0);return `<td><small class="${dv>0?'up':dv<0?'down':''}">${dv>0?'+':''}${String(dv.toFixed(Math.abs(dv)<1?2:1)).replace('.',',')} pp</small></td>`}).join('')}</tr>`;
    const ver=[['o',kO.toLowerCase()],...(ch==='Email'?[['c','clic (CTR)']]:[])].map(([k,l])=>{const cf=abConf(C[k],C.d,T[k],T.d),dv=rat(T[k],T.d)-rat(C[k],C.d);return Math.min(C.d,T.d)<300?`${l}: volumen bajo para concluir`:cf>=.95?`<span class="abwin ${dv>0?'t':'c'}">${dv>0?'mejora con el test':'empeora con el test'}</span> en ${l} (${Math.round(cf*100)} % de confianza)`:cf>=.9?`tendencia ${dv>0?'a favor':'en contra'} del test en ${l} (${Math.round(cf*100)} %)`:`sin diferencia clara en ${l} (${Math.round(cf*100)} % de confianza)`}).join(' · ');
    const TJ=h.jts.map(k=>T0.filter(r=>(r.jt||r.j)===k)).filter(x=>x.length);const tRows=TJ.length>1?TJ.map(x=>line('Test',x)).join('')+line('Tests juntos',T0,tWin?abLbl(hcf):''):line('Test',T0,tWin?abLbl(hcf):'');
    return `<h4 class="abch">${ch}</h4><div class="tablewrap"><table><thead><tr><th>Envío</th>${cols.map(c=>`<th>${c[1]}</th>`).join('')}</tr></thead><tbody>${tRows}${P.map((rs,i)=>line('Anterior',rs,!tWin&&i===pb?abLbl(hcf):'')).join('')}${diff}</tbody></table></div><ul class="abverd"><li>${ver}</li></ul>`}).join('');
  return `<div class="panel abcard"><div class="abhead"><div><h3>${esc(h.fam)} · ${esc(chs.join(' y '))} · ${h.jts.length>1?h.jts.length+' envíos con test':'envío con test'} vs. ${h.prevs.length===1?'envío anterior':h.prevs.length+' envíos anteriores'}${abIni(h.ini)}</h3><small class="muted">El test no tiene pieza de control dentro del journey, así que se compara con los envíos anteriores de la misma campaña que no tenían test.</small></div></div>${abDescHtml(DS)}${sec}</div>`}
function renderAB(){const el=document.getElementById('abList');if(!el)return;const L=abFind(F);const HS=[...HIST].map(abHist).filter(Boolean);const tot=L.length+HS.length;
  document.getElementById('abCount').textContent=tot?tot+(tot===1?' prueba encontrada':' pruebas encontradas')+' con los filtros actuales':'';
  if(!tot){el.innerHTML='<div class="panel"><p class="muted">No hay pruebas con los filtros actuales. Una pieza cuenta como prueba cuando su nombre técnico dice <b>test</b> o <b>prueba</b> (por ejemplo <code>email_1_test</code>) y tiene al menos 100 envíos.</p></div>';return}
  el.innerHTML=L.map(t=>{const ch=t.ch,base=mixBase(t.rows),kO=ch==='WhatsApp'?'Lectura':'Apertura';
    const C=t.ctrl.length?stats(t.ctrl.flatMap(c=>c.rows)):null;const DS=abDesc(t.tests.map(x=>x.namet));
    const cols=[['s','Envíos',0],['d','Entregas',0],['dr','Entrega',1],['or',kO,1],...(ch==='Email'?[['ctr','CTR',1],['ctor','CTOR',1]]:[])];
    const cell=(a,k,p)=>a?(p?bv(a[k],1,ch,k,base):n(a[k])):'—';
    const row=(lab,tag,m,a,cls,lead)=>`<tr class="${cls||''}${lead?' ablead':''}"><td class="wrap"><div class="crow">${m.length===1?cThumb(m[0].namet):''}<div><span class="abtag ${tag==='Control'?'c':'t'}" title="${esc(DS?(tag==='Control'?DS.control:DS.test):'')}">${tag}</span>${DS?` <small class="abvar">${esc(tag==='Control'?DS.control:DS.test)}</small>`:''} <b>${esc(lab)}</b>${lead||''}<br><small class="muted" title="${esc(m.map(x=>x.namet).join(' | '))}">${esc(m.map(x=>[...x.dates].sort().map(fmtDate).join(', ')).join(' · '))}</small></div></div></td>${cols.map(([k,_,p])=>`<td>${cell(a,k,p)}</td>`).join('')}</tr>`;
    const TS=t.tests.map(x=>stats(x.rows));let LI=-1,LC=0;if(C){const all=[C,...TS],best=all.reduce((bi,x,i)=>(x.or||0)>(all[bi].or||0)?i:bi,0);const other=best===0?TS.reduce((bi,x,i)=>(x.or||0)>(TS[bi].or||0)?i:bi,0)+1:0;const A=all[best],B=all[other];LI=best;LC=Math.min(A.d,B.d)<300?0:abConf(B.o,B.d,A.o,A.d)}
    let body=C?row((t.ctrl.length===1?t.ctrl[0].name:t.ctrl.length+' piezas de control')+(t.prev?' · envío anterior ('+t.prev+')':''),'Control',t.ctrl,C,'',LI===0?abLbl(LC):''):'';
    const verd=t.tests.map((x,ti)=>{const T=TS[ti];body+=row(x.name,'Test',[x],T,'',LI===ti+1?abLbl(LC):'');
      if(C){body+=`<tr class="ablift"><td><small>Diferencia vs. control</small></td>${cols.map(([k,_,p])=>{if(!p)return '<td></td>';const dv=(T[k]||0)-(C[k]||0);return `<td><small class="${dv>0?'up':dv<0?'down':''}">${dv>0?'+':''}${String(dv.toFixed(Math.abs(dv)<1?2:1)).replace('.',',')} pp</small></td>`}).join('')}</tr>`}
      if(!C)return `<li><b>${esc(x.name)}</b>: salió sola: no hay pieza de control en el journey ni un envío anterior de la campaña por este medio, así que solo se compara contra el bench (colores).</li>`;
      const tests=[['o',kO.toLowerCase()],...(ch==='Email'?[['c','clic (CTR)']]:[])].map(([k,lab])=>{const cf=abConf(C[k],C.d,T[k],T.d),dv=rat(T[k],T.d)-rat(C[k],C.d);return {lab,cf,dv}});
      const small=Math.min(C.d,T.d)<300;
      return '<li><b>'+esc(x.name)+'</b>: '+tests.map(z=>small?`${z.lab}: volumen bajo para concluir`:z.cf>=.95?`<span class="abwin ${z.dv>0?'t':'c'}">${z.dv>0?'gana el test':'gana el control'}</span> en ${z.lab} (${Math.round(z.cf*100)} % de confianza)`:z.cf>=.9?`tendencia a favor del ${z.dv>0?'test':'control'} en ${z.lab} (${Math.round(z.cf*100)} %), falta volumen para confirmar`:`sin diferencia clara en ${z.lab} (${Math.round(z.cf*100)} % de confianza)`).join(' · ')+'</li>'}).join('');
    return `<div class="panel abcard"><div class="abhead"><div><h3>${esc(t.j)} · ${ch}${abIni(t.ini)}</h3></div></div>${abDescHtml(DS)}<div class="tablewrap"><table><thead><tr><th>Pieza</th>${cols.map(c=>`<th>${c[1]}</th>`).join('')}</tr></thead><tbody>${body}</tbody></table></div><ul class="abverd">${verd}</ul></div>`}).join('')+HS.map(h=>{const DS=abDesc(h.test.filter(r=>abIsT(r.namet||r.name)).map(r=>r.namet||r.name));return DS&&DS.tipo==='canal'?renderCanal(h,DS):renderHist(h)}).join('')}
/* Top creativos: ranking por campaña del mensaje (Email por CTR, WhatsApp por lectura) */
var TC={ch:'',camp:'',orden:'s'};
function cThumb(namet,big){if(!Object.keys(window.CREAT||{}).length)return '';const c=(window.CREAT||{})[String(namet||'').trim()];if(!c)return big?'':`<span class="cthumb cnone" title="Sin creatividad vinculada">Sin<br>creativ.</span>`;return `<img class="cthumb${big?' cbig':''}" src="${esc(c.img)}" alt="Creatividad ${esc(namet)}" loading="lazy" data-cimg="${esc(namet)}" tabindex="0" role="button">`}
function cModal(namet){const c=(window.CREAT||{})[namet];if(!c)return;const rs=(typeof MASTER!=='undefined'?MASTER:DATA).filter(r=>(r.namet||r.name)===namet);const a=rs.length?stats(rs):null,ch=rs[0]&&rs[0].ch,b=rs.length?mixBase(rs):'act';let m=document.getElementById('cmodal');if(!m){m=document.createElement('div');m.id='cmodal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m||e.target.dataset.cclose!==undefined)m.style.display='none'};document.addEventListener('keydown',e=>{if(e.key==='Escape')m.style.display='none'})}
  const subj=c.asunto||(rs.find(r=>r.subject)||{}).subject||'';
  m.innerHTML=`<div class="cmbox"><button class="cmx" data-cclose aria-label="Cerrar">×</button><div class="cmgrid"><img src="${esc(c.img)}" alt="Creatividad ${esc(namet)}"><div><h3>${esc(rs[0]?rs[0].name:namet)}</h3>${window.CREAT_SIM?'<p class="cmsim">Simulación: imagen de ejemplo, no es la pieza real</p>':''}${subj?`<p><span class="muted">Asunto:</span> ${esc(String(subj).replace(/%%[^%]+%%/g,'[Nombre]').trim())}</p>`:''}<p><span class="muted">Nombre técnico:</span> <code>${esc(namet)}</code></p><p><span class="muted">Journeys:</span> ${esc([...new Set(rs.map(r=>r.j))].join(' · '))}</p>${a?`<p><span class="muted">Resultados:</span> ${n(a.s)} envíos · entrega ${bv(a.dr,1,ch,'dr',b)} · ${ch==='Email'?'apertura':'lectura'} ${bv(a.or,1,ch,'or',b)}${ch==='Email'?' · CTR '+bv(a.ctr,1,ch,'ctr',b):''}</p>`:''}</div></div></div>`;m.style.display='flex'}
document.addEventListener('click',e=>{const t=e.target.closest&&e.target.closest('[data-cimg]');if(t)cModal(t.dataset.cimg)});
document.addEventListener('keydown',e=>{const t=e.target.closest&&e.target.closest('[data-cimg]');if(t&&(e.key==='Enter'||e.key===' ')){e.preventDefault();cModal(t.dataset.cimg)}});
function tcKey(ch){return ch==='Email'?'ctr':'or'}
function tcLab(ch){return ch==='Email'?'CTR':'Lectura'}
function renderTop(){const el=document.getElementById('tcList');if(!el)return;const MIN=1000;
  const G={};F.forEach(r=>{const c=mkey(r)||'Sin campaña';const k=r.ch+'|'+(r.namet||r.name);const g=G[c]=G[c]||{};const m=g[k]=g[k]||{name:r.name,namet:r.namet||r.name,ch:r.ch,rows:[],env:new Set()};m.rows.push(r);m.env.add((r.jt||r.j)+'|'+r.date)});
  const camps=Object.keys(G).map(c=>{const ms=Object.values(G[c]);return {c,ms,s:ms.reduce((a,m)=>a+m.rows.reduce((b,r)=>b+r.s,0),0)}});
  const sel=document.getElementById('tcCamp');if(sel){const cur=TC.camp;sel.innerHTML='<option value="">Todas las campañas ('+camps.length+')</option>'+camps.slice().sort((a,b)=>a.c.localeCompare(b.c)).map(x=>`<option value="${esc(x.c)}" ${x.c===cur?'selected':''}>${esc(x.c)}</option>`).join('');if(cur&&!camps.some(x=>x.c===cur))TC.camp=''}
  let L=camps.filter(x=>!TC.camp||x.c===TC.camp);
  const chs=TC.ch?[TC.ch]:['Email','WhatsApp'];
  const stat=m=>{if(!m._s){m._s=stats(m.rows);m._b=mixBase(m.rows)}return m._s};
  const best={},worst={};
  const blocks=L.map(x=>{const parts=chs.map(ch=>{const ms=x.ms.filter(m=>m.ch===ch);if(!ms.length)return '';const k=tcKey(ch);const el=ms.filter(m=>stat(m).d>=MIN).sort((a,b)=>(stat(b)[k]||0)-(stat(a)[k]||0));const small=ms.length-el.length;
      el.forEach(m=>{const v=stat(m)[k]||0;if(!best[ch]||v>best[ch].v)best[ch]={v,m,c:x.c};if(!worst[ch]||v<worst[ch].v)worst[ch]={v,m,c:x.c}});
      if(!el.length)return `<h4 class="abch">${ch} · ordenado por ${tcLab(ch)}</h4><p class="muted" style="margin:4px 0 8px">${small} creativo${small===1?'':'s'} con menos de ${n(MIN)} entregas: no se rankean.</p>`;
      const top=el.length<=10?el.map((m,i)=>[m,i+1]):[...el.slice(0,5).map((m,i)=>[m,i+1]),null,...el.slice(-5).map((m,i)=>[m,el.length-4+i])];
      const cols=[['s','Envíos',0],['d','Entregas',0],['dr','Entrega',1],['or',ch==='Email'?'Apertura':'Lectura',1],...(ch==='Email'?[['ctr','CTR',1],['ctor','CTOR',1]]:[])];
      const row=([m,i])=>{const a=stat(m),isB=i<=5&&el.length>1,isW=i>el.length-5&&el.length>10||(el.length<=10&&i===el.length&&el.length>1);return `<tr class="${i===1&&el.length>1?'ablead':''}"><td class="wrap"><div class="crow">${cThumb(m.namet)}<div><span class="tcrank ${i<=Math.min(5,Math.ceil(el.length/2))?'b':'w'}">${i}</span> <b title="${esc(m.namet)}">${esc(m.name)}</b><br><small class="muted">${m.env.size} envío${m.env.size===1?'':'s'} · ${[...new Set(m.rows.map(r=>r.date))].sort().map(fmtDate).slice(0,4).join(', ')}${m.env.size>4?'…':''}</small></div></div></td>${cols.map(([kk,_,p])=>`<td>${p?bv(a[kk],1,ch,kk,m._b):n(a[kk])}</td>`).join('')}</tr>`};
      return `<h4 class="abch">${ch} · ordenado por ${tcLab(ch)}${el.length>10?' · top 5 y peores 5 de '+el.length:''}</h4><div class="tablewrap"><table><thead><tr><th>Creativo</th>${cols.map(c=>`<th>${c[1]}</th>`).join('')}</tr></thead><tbody>${top.map(t=>t?row(t):`<tr><td colspan="${cols.length+1}" style="text-align:center"><small class="muted">… ${el.length-10} creativos intermedios</small></td></tr>`).join('')}</tbody></table></div>${small?`<p class="muted" style="margin:6px 0 0;font-size:12.5px">${small} creativo${small===1?'':'s'} con menos de ${n(MIN)} entregas no entra${small===1?'':'n'} al ranking.</p>`:''}`}).join('');
    return parts?{x,html:`<div class="panel abcard"><h3>${esc(x.c.replace(' · Conservados',''))}${x.c.endsWith(' · Conservados')?' <span class="abini con">NBE · Conservados</span>':''} <small class="muted" style="font-weight:400">· ${x.ms.length} creativos · ${n(x.s)} envíos</small></h3>${parts}</div>`}:null}).filter(Boolean);
  const ord=TC.orden;blocks.sort((a,b)=>ord==='n'?a.x.c.localeCompare(b.x.c):b.x.s-a.x.s);
  const card=(t,o,cls)=>o?`<div class="kpi"><span>${t}</span><b style="font-size:15px">${esc(o.m.name)}</b><small class="${cls}">${tcLab(o.m.ch)} ${pct(o.v)} · ${esc(o.c.replace(' · Conservados',' (Conservados)'))}</small></div>`:'';
  document.getElementById('tcKpis').innerHTML=['Email','WhatsApp'].filter(c=>chs.includes(c)).map(c=>card('Mejor '+c,best[c],'up')+card('Peor '+c,worst[c],'down')).join('');
  el.innerHTML=blocks.length?blocks.map(b=>b.html).join(''):'<div class="panel"><p class="muted">No hay creativos con los filtros actuales.</p></div>'}
function bindTop(){const c=document.getElementById('tcCh'),k=document.getElementById('tcCamp'),o=document.getElementById('tcOrd');if(!c||c.dataset.b)return;c.dataset.b=1;c.onchange=()=>{TC.ch=c.value;renderTop()};k.onchange=()=>{TC.camp=k.value;renderTop()};o.onchange=()=>{TC.orden=o.value;renderTop()}}
function drawCpick(){const el=document.getElementById('cpickAdv');if(!el)return;const names=[...document.getElementById('activity').options].map(o=>o.value).filter(Boolean);ASET=AWANT.filter(v=>names.includes(v));const chOf={},vol={};DATA.forEach(r=>{if(!names.includes(r.name))return;(chOf[r.name]=chOf[r.name]||new Set()).add(r.ch);vol[r.name]=(vol[r.name]||0)+r.s});const grp=g=>names.filter(nm=>{const c=[...(chOf[nm]||[])];return g==='Ambos'?c.length>1:c.length===1&&c[0]===g}).sort((a,b)=>(vol[b]||0)-(vol[a]||0));const G={Email:grp('Email'),WhatsApp:grp('WhatsApp'),Ambos:grp('Ambos')};const sec=[['Email','Email'],['WhatsApp','WhatsApp'],['Ambos','Email y WhatsApp']].map(([g,t])=>G[g].length?`<p class="jpick-h">${t} · ${G[g].length}</p>`+G[g].map(nm=>`<label class="jpick-o" data-cname="${esc(nm.toLowerCase())}" title="${esc((window.TECH||{})[nm]||'')}"><input type="checkbox" value="${esc(nm)}" ${ASET.includes(nm)?'checked':''}> <span>${esc(nm)} <small class="muted">· ${Math.round(vol[nm]||0).toLocaleString('es-CO')} envíos</small></span></label>`).join(''):'').join('');
el.innerHTML=`<div class="mpick cpick"><label>Contenido</label><details data-cpick ${APOPEN?'open':''}><summary title="${esc(alabel())}">${esc(alabel())}</summary><div class="jpick-body"><div class="jpick-actions"><button type="button" data-cset="" class="${ASET.length?'':'on'}">Todos</button>${G.Email.length?'<button type="button" data-cset="Email">Solo email</button>':''}${G.WhatsApp.length?'<button type="button" data-cset="WhatsApp">Solo WhatsApp</button>':''}</div><input type="search" class="cpick-q" placeholder="Buscar contenido…" value="${esc(AQ)}"><small class="jpick-help">Marca uno o varios contenidos; se suman en el análisis.</small>${sec||'<p class="muted">Sin contenidos con estos filtros.</p>'}</div></details></div>`;
const d=el.querySelector('details'),q=el.querySelector('.cpick-q'),flt=()=>{const t=AQ.toLowerCase();el.querySelectorAll('[data-cname]').forEach(l=>l.style.display=!t||l.dataset.cname.includes(t)?'':'none')};flt();
d.ontoggle=()=>{APOPEN=d.open;if(d.open)q.focus()};q.oninput=()=>{AQ=q.value;flt()};
const go=()=>{AWANT=ASET.slice();APOPEN=true;drawCpick();render()};
el.querySelectorAll('input[type=checkbox]').forEach(i=>i.onchange=()=>{ASET=i.checked?[...new Set([...ASET,i.value])]:ASET.filter(x=>x!==i.value);go()});
el.querySelectorAll('[data-cset]').forEach(b=>b.onclick=()=>{ASET=b.dataset.cset?[...G[b.dataset.cset]]:[];go()})}
document.addEventListener('click',e=>{const d=document.querySelector('details[data-cpick][open]');if(d&&!d.contains(e.target)){d.open=false;APOPEN=false}});
function drawAdvPick(){const mp=document.getElementById('mpickAdv');if(mp){mp.innerHTML=mpicker('adv','Meses de análisis',PERIOD_SEL);bindMpick(mp,(k,v)=>{PERIOD_SEL=v;es.month=v;px.month=v;activatePeriod()})}const el=document.getElementById('jpickAdv');if(!el)return;const by={};DATA.filter(r=>r.s>0||r.d>0).forEach(r=>{(by[r.j]=by[r.j]||new Set()).add(r.date)});const fd=d=>d.slice(8,10)+'/'+d.slice(5,7),last=j=>[...by[j]].sort().pop();const js=Object.keys(by).sort((a,b)=>last(b).localeCompare(last(a))||a.localeCompare(b));el.innerHTML=jpicker(js.length?[[pLabel(PERIOD_SEL),js.map(j=>{const ds=[...by[j]].sort();return [j,j+' · '+(ds.length>4?fd(ds[0])+' a '+fd(ds[ds.length-1])+' ('+ds.length+' días)':ds.map(fd).join(', '))]})]]:[],'adv');bindJpick(el,()=>{updateActivities();render()})}
document.addEventListener('click',e=>{document.querySelectorAll('details[data-jpick][open],details[data-mpick][open]').forEach(d=>{if(!d.contains(e.target)){d.open=false;JPOPEN='';MPOPEN=''}})});

"""
rep("let DATA=MASTER.filter(x=>x.date.startsWith(LAST)),ERR=MASTERERR.filter(x=>x.date.startsWith(LAST));",
    HELPERS + "let DATA=MASTER.filter(x=>x.date.startsWith(LAST)),ERR=MASTERERR.filter(x=>x.date.startsWith(LAST));")
# Mapa de calor por contenido: bench en lugar de color relativo
rex(r"function cell\(x,k\)\{let v=x\[k\];if\(v==null\)return '<td>—</td>';let z=vals.*?\}(?= \$\('behaviorHeat'\))",
    "function cell(x,k){let v=x[k];if(v==null||(x.ch==='WhatsApp'&&(k==='ctr'||k==='ctor')))return '<td>—</td>';return `<td>${heat(v,benchFor(benchBase(x),x.ch,k))}</td>`}")
rep("<small>${esc(x.j)} · ${esc(segment(x.name))}</small>", "<small>${esc(x.j)} · ${esc(segment(x.name))} · ${iniName(ini(x))}</small>")
rep('<p>Compara contenidos del mismo medio. Verde = mejor resultado relativo, amarillo = menor resultado relativo. No son metas ni calificaciones absolutas.</p>',
    '<p>Cada tasa se compara con el <b>bench interno productivo</b>: <span class="status low">Bajo</span> <span class="status ok">Bien</span> <span class="status high">Destacado</span> <span class="status na">Sin rango</span>. El rebote no tiene rango en el bench. Iniciativas: <b>Conservación</b> (rangos de Inactivos) si el journey tiene <code>con</code> o «conservación» en el nombre, la campaña <code>hop</code> (Hola perdido), o el asunto o contenido dice «¡Hola, perdido!»; <b>Adquisición</b> si tiene <code>adq</code> u <code>onb</code>/«onboarding» (usa rangos de Profundización); el resto es <b>Profundización</b> (rangos de Activos).</p><div class="mediumChoice"><label for="benchRef">Referencia del bench</label><select id="benchRef"><option value="auto">Automática (conservación / profundización)</option><option value="act">Profundización (Activos)</option><option value="ina">Conservación (Inactivos)</option></select></div>')
# Matriz por segmento (Cómo vamos / Comparar)
rex(r"function matrix\(rs,ch\)\{.*?(?=\nfunction errorCompare)",
    "function matrix(rs,ch){let keyOf=r=>segment(r.name)+'|'+ini(r);let segs=[...new Set(rs.map(keyOf))].sort();let rows=segs.map(k=>{let rr=rs.filter(r=>keyOf(r)===k),[s,i]=k.split('|');return {s,a:stats(rr),i,base:benchBase(rr[0])}});let keys=ch==='Email'?['dr','or','ctr','ctor']:['dr','or','br'];return `<div class=\"panel\"><h3>Comportamiento por segmento · ${ch}</h3><p class=\"muted\">Color según el bench interno productivo: ${benchLegend()}. Segmentos identificados en el nombre del contenido.</p>${benchSelect('data-bench')}<div class=\"tablewrap\"><table><thead><tr><th>Segmento</th><th>Envíos</th>${keys.map(k=>`<th>${fields(ch).find(f=>f[0]===k)[1]}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(r.s)}<br><small>${iniName(r.i)}${BENCH_REF==='auto'?'':' · '+benchName(r.base)}</small></td><td>${pn(r.a.s)}</td>${keys.map(k=>`<td>${heat(r.a[k],benchFor(r.base,ch,k))}</td>`).join('')}</tr>`).join('')}</tbody></table></div></div>`}")
# Referencia interna de Metodología: rangos productivos nuevos
rep("ra:{wa:[[80,90],[58,64]],em:[[95,98],[18,20],[.58,1],[2.8,4.5]]},ri:{wa:[[75,80],[55,60]],em:[[90,92],[18,20],[.58,1],[3,4.5]]}",
    "ra:{wa:[[80,90],[60,64]],em:[[95,98],[18,20],[.5,1],[2.5,4.5]]},ri:{wa:[[75,80],[60,64]],em:[[90,92],[14,18],[.5,1],[2.5,4.5]]}")
# El mapa de calor sigue al canal elegido en los filtros superiores
rep("function extra(){let ch=$('heatChannel').value,", "function extra(){if($('channel').value)$('heatChannel').value=$('channel').value;let ch=$('heatChannel').value,")
# Selector de journeys agrupado por mes
rep("sel('j','Journey',jopts)", "jsel(home)")
# Selección de uno o varios journeys (compartida entre vistas)
rep("(!$('journey').value||x.j===$('journey').value)", "jok(x.j)", 2)
rep("($('journey').value||'Todos los journeys')", "jlabel()", 2)
rep("function prows(ch,p,mode='month'){return MASTER.filter(r=>r.ch===ch&&(!px.j||r.j===px.j)&&", "function prows(ch,p,mode='month'){return MASTER.filter(r=>r.ch===ch&&jok(r.j)&&")
rep("root.querySelectorAll('[data-px]').forEach(x=>x.onchange=()=>{px[x.dataset.px]=x.value;es.month=px.month;es.j=px.j;renderPro(id)});",
    "root.querySelectorAll('[data-px]').forEach(x=>x.onchange=()=>{px[x.dataset.px]=x.value;es.month=px.month;es.j=px.j;eRender(id)});")
rep("if([...$('journey').options].some(x=>x.value===es.j))$('journey').value=es.j;", "")
rep('<div><label>Journey</label><select id="journey"></select></div>', '<div id="jpickAdv"></div><select id="journey" hidden></select>')
# Tarjetas de Cómo vamos / Comparar: volumen junto a cada tasa y color según el bench
rep("function cards(ch,rs,prior){let a=stats(rs),b=stats(prior||[]);",
    "function cards(ch,rs,prior){let a=stats(rs),b=stats(prior||[]);let bb=[...new Set(rs.map(r=>benchBase(r)))],base=bb.length===1?bb[0]:'act';const VOL={dr:['d','entregas'],or:['o',ch==='WhatsApp'?'lecturas':'aperturas'],ctr:['c','clics únicos']};")
rep("return `<div><small>${t}</small><strong>${val(a?.[k],p)}</strong>${prior?",
    "let bs=benchState(a?.[k],benchFor(base,ch,k)),vol=VOL[k];return `<div class=\"${bs?'b-'+bs:''}\"><small>${t}${bs?` <i class=\"bchip b-${bs}\">${{low:'Bajo',ok:'Bien',high:'Destacado'}[bs]}</i>`:''}</small><strong>${val(a?.[k],p)}</strong>${vol?`<em class=\"pro-vol\">${pn(a?.[vol[0]])} ${vol[1]}</em>`:''}${prior?")
rep("<p class=\"pro-insight\">${insight(ch,b,a)}</p><details><summary>Ver todos los indicadores</summary>",
    "<p class=\"pro-bench\">Color según el bench interno productivo (${bb.length===1?benchName(base):'selección mixta: rangos de Profundización'}).</p><p class=\"pro-insight\">${insight(ch,b,a)}</p><details><summary>Ver todos los indicadores</summary>")
# El análisis detallado no fuerza el canal a WhatsApp (dejaba en cero las campañas solo email)
rep("if(id!=='errors'&&id!=='reports'&&id!=='method'){$('channel').value=es.ch;", "if(id!=='errors'&&id!=='reports'&&id!=='method'){")
# Salidas y días de envío: volúmenes de entregas y aperturas/lecturas
rep("card('Impactos enviados',n(A.s),'Reportados por Salesforce');",
    "card('Impactos enviados',n(A.s),'Reportados por Salesforce')+card('Entregas',n(A.d),pct(A.dr)+' de los envíos')+card('Aperturas / lecturas',n(A.o),pct(A.or)+' de las entregas · '+n(M.o)+' aperturas email · '+n(W.o)+' lecturas WhatsApp');")
rep("table(['Journey','Medio','Salidas por contenido','Días de envío','Impactos'],[...new Set(sent.map(x=>x.j+'|'+x.ch))].map(k=>{let [j,c]=k.split('|'),r=sent.filter(x=>x.j===j&&x.ch===c);return [j,c,n(touch(r)),[...new Set(r.map(x=>x.date))].sort().join(', '),n(sum(r).s)]}))",
    "table(['Journey','Medio','Salidas por contenido','Días de envío','Impactos','Entregas','Aperturas / lecturas'],[...new Set(sent.map(x=>x.j+'|'+x.ch))].map(k=>{let [j,c]=k.split('|'),r=sent.filter(x=>x.j===j&&x.ch===c),a=sum(r);return [j,c,n(touch(r)),[...new Set(r.map(x=>x.date))].sort().join(', '),n(a.s),{__h:n(a.d)+' · '+bv(a.dr,1,c,'dr',benchBase(r[0]))},{__h:n(a.o)+' '+(c==='Email'?'aperturas':'lecturas')+' · '+bv(a.or,1,c,'or',benchBase(r[0]))}]}))")
rep("${bar('Entrega',x.dr,100,'#3269ad',true)}${bar(dc==='Email'?'Apertura':'Lectura',x.or,100,'#087e75',true)}",
    "${bar('Entrega · '+n(x.d)+' de '+n(x.s)+' envíos',x.dr,100,bcol(x.dr,benchFor(mixBase(F),dc,'dr'),'#3269ad'),true)}${bar((dc==='Email'?'Apertura · '+n(x.o)+' aperturas':'Lectura · '+n(x.o)+' lecturas'),x.or,100,bcol(x.or,benchFor(mixBase(F),dc,'or'),'#087e75'),true)}")
# Varios meses por periodo (valores separados por coma)
rep("(mode==='week'?monday(r.date)===p:r.date.startsWith(p)))}", "(mode==='week'?monday(r.date)===p:inP(r.date,p)))}")
rep("[pnames[px.ref],pnames[px.cur]]", "[pLabel(px.ref),pLabel(px.cur)]")
rep("'Resultados de '+pnames[px.month]+' · fechas disponibles en los archivos.'", "'Resultados de '+pLabel(px.month)+' · fechas disponibles en los archivos.'")
rep("home?pnames[px.month]:labels()[i]", "home?pLabel(px.month):labels()[i]")
rep("${home?sel('month','Mes',mopts):''}", "${home?mpicker('month','Meses',px.month):''}")
rep("sel('ref','Mes de referencia',mopts)+sel('cur','Mes comparado',mopts)", "mpicker('ref','Periodo de referencia',px.ref)+mpicker('cur','Periodo comparado',px.cur)")
rep("function activatePeriod(){let p=$('period').value; DATA=MASTER.filter(x=>x.date.startsWith(p)); ERR=MASTERERR.filter(x=>x.date.startsWith(p));",
    "function activatePeriod(){let p=PERIOD_SEL; DATA=MASTER.filter(x=>inP(x.date,p)); ERR=MASTERERR.filter(x=>inP(x.date,p));")
rep("'rendimiento_'+$('period').value+'.csv'", "'rendimiento_'+PERIOD_SEL.replace(/,/g,'_')+'.csv'")
rep("${PNAME($('period').value)} · envíos WhatsApp reportados por Salesforce", "${pLabel(PERIOD_SEL)} · envíos WhatsApp reportados por Salesforce")
rep("if($('period').value!==es.month){$('period').value=es.month;activatePeriod()}", "if(PERIOD_SEL!==es.month){PERIOD_SEL=es.month;activatePeriod()}")
rep("function scopeLabel(rs){let ds=datesOf(rs);return ds.length?ds.map(fmtDate).join(' · '):'Sin envíos registrados'}",
    "function scopeLabel(rs){let ds=datesOf(rs);return !ds.length?'Sin envíos registrados':ds.length>8?fmtDate(ds[0])+' a '+fmtDate(ds[ds.length-1])+' · '+ds.length+' días con envíos':ds.map(fmtDate).join(' · ')}")
rep('<div><label>Mes de análisis</label><select id="period"></select></div>', '<div id="mpickAdv"></div><select id="period" hidden></select>')
# Mapa de calor: ordenar por volumen o tasa, con volúmenes visibles
rep("<th>Envíos</th>${keys.map(k=>'<th>'+labels[k]+'</th>').join('')}</tr></thead><tbody>${vals.sort((a,b)=>b.s-a.s).map(",
    "<th>Envíos</th><th>Entregas</th><th>${ch==='Email'?'Aperturas':'Lecturas'}</th>${keys.map(k=>'<th>'+labels[k]+'</th>').join('')}</tr></thead><tbody>${vals.sort(heatSort).map(")
rep("<td>${x.date}</td><td>${n(x.s)}</td>${keys.map(k=>cell(x,k)).join('')}</tr>`", "<td>${x.date}</td><td>${n(x.s)}</td><td>${n(x.d)}</td><td>${n(x.o)}</td>${keys.map(k=>cell(x,k)).join('')}</tr>`")
rep('<div class="mediumChoice"><label>Medio</label><select id="heatChannel"><option>Email</option><option>WhatsApp</option></select></div>',
    '<div class="mediumChoice"><label>Medio</label><select id="heatChannel"><option>Email</option><option>WhatsApp</option></select><label for="heatSort">Ordenar por</label><select id="heatSort"><option value="s">Envíos (volumen)</option><option value="d">Entregas (volumen)</option><option value="o">Aperturas / lecturas (volumen)</option><option value="or">% apertura / lectura</option><option value="dr">% entrega</option><option value="ctr">CTR (solo email)</option><option value="ctor">CTOR (solo email)</option></select></div><p class="muted" style="font-size:12px">También puedes hacer clic en cualquier encabezado de las tablas para ordenarlas (▼ mayor a menor, ▲ menor a mayor).</p>')
# Mapa de calor: medio "Ambos"
rep("let ch=$('heatChannel').value,rs=F.filter(x=>x.ch===ch),keys=ch==='Email'?['dr','or','ctr','ctor','br']:['dr','or','br'];let labels={dr:'Entrega',or:ch==='Email'?'Apertura':'Lectura',ctr:'CTR',ctor:'CTOR',br:'Rebote'};",
    "let ch=$('heatChannel').value,rs=F.filter(x=>ch==='Ambos'||x.ch===ch),keys=ch==='WhatsApp'?['dr','or','br']:['dr','or','ctr','ctor','br'];let labels={dr:'Entrega',or:ch==='Email'?'Apertura':ch==='WhatsApp'?'Lectura':'Apertura / lectura',ctr:'CTR',ctor:'CTOR',br:'Rebote'};")
rep('<select id="heatChannel"><option>Email</option><option>WhatsApp</option></select>', '<select id="heatChannel"><option value="Ambos">Ambos (Email + WhatsApp)</option><option>Email</option><option>WhatsApp</option></select>')
rep("<th>${ch==='Email'?'Aperturas':'Lecturas'}</th>", "<th>${ch==='Email'?'Aperturas':ch==='WhatsApp'?'Lecturas':'Aperturas / lecturas'}</th>")
rep("· ${iniName(ini(x))}</small>", "· <b>${x.ch}</b> · ${iniName(ini(x))}</small>")
# Nombres amigables: segmento desde el nombre técnico y tooltip con el nombre técnico
rep("function segment(name){const pairs=", "function segment(name){if(window.SEGMAP&&SEGMAP[name])return SEGMAP[name];const pairs=")
rep("<tr><td class=\"wrap\">${esc(x.name)}<br><small>", "<tr><td class=\"wrap\" title=\"${esc(x.namet||'')} | ${esc(x.jt||'')}\">${esc(x.name)}<br><small>")
# Filtro de contenidos: selección de uno o varios
rep('<div><label>Contenido</label><select id="activity"></select></div>', '<div id="mcpickAdv"></div><div id="cpickAdv"></div><select id="activity" hidden></select>')
rep("'Todos los contenidos')};function card(", "'Todos los contenidos');drawCpick()};function card(")
rep("(!$('activity').value||x.name===$('activity').value)", "aok(x.name)&&mok(x)")
rep("$('activity').value||'Todos los contenidos'", "alabel()")
rep("$('activity').value=''", "$('activity').value='';ASET=[]", 4)
# Bench en todas las tablas de tasas
rep("`<td ${i===0?'class=\"wrap\"':''}>${esc(x)}</td>`", "`<td ${i===0?'class=\"wrap\"':''}>${x&&x.__h!=null?x.__h:esc(x)}</td>`")
rep("pct(a.dr),pct(a.or),x.ch==='Email'?n(a.c):'—',x.ch==='Email'?pct(a.ctr):'—',x.ch==='Email'?pct(a.ctor):'—'", "bH(x,a.dr,'dr'),bH(x,a.or,'or'),x.ch==='Email'?n(a.c):'—',x.ch==='Email'?bH(x,a.ctr,'ctr'):'—',x.ch==='Email'?bH(x,a.ctor,'ctor'):'—'")
rep("function compTable(ch,sets){let [a,b]=sets.map(stats);", "function compTable(ch,sets){let [a,b]=sets.map(stats);let bb=[...new Set(sets.flat().map(r=>benchBase(r)))],base=bb.length===1?bb[0]:'act';")
rep("<td>${val(a?.[k],p)}</td><td>${val(b?.[k],p)}</td>", "<td>${bv(a?.[k],p,ch,k,base)}</td><td>${bv(b?.[k],p,ch,k,base)}</td>")
rep("table(['Indicador','Resultado'],fields(ch).map(([k,t,p])=>[t,val(a?.[k],p)]))", "table(['Indicador','Resultado'],fields(ch).map(([k,t,p])=>[t,{__h:bv(a?.[k],p,ch,k,base)}]))")
# Barras por fecha coloreadas según el bench
rep("function trend(rs,ch){let ds=datesOf(rs),a=ds.map(d=>stats(rs.filter(r=>r.date===d)));", "function trend(rs,ch){let ds=datesOf(rs),a=ds.map(d=>stats(rs.filter(r=>r.date===d))),base=mixBase(rs);")
rep("${bar('Entrega',a[i].dr,100,'#087e75',true)}${bar(ch==='WhatsApp'?'Lectura':'Apertura',a[i].or,100,'#008bb9',true)}", "${bar('Entrega',a[i].dr,100,bcol(a[i].dr,benchFor(base,ch,'dr'),'#087e75'),true)}${bar(ch==='WhatsApp'?'Lectura':'Apertura',a[i].or,100,bcol(a[i].or,benchFor(base,ch,'or'),'#008bb9'),true)}")
# Detalle por contenido: columna de iniciativa
rep("table(['Contenido','Journey','Fecha de envío','Canal',", "table(['Contenido','Journey','Iniciativa','Fecha de envío','Canal',")
rep("return [x.name,x.j,x.date,x.ch,", "return [x.name,x.j,iniName(ini(x)),x.date,x.ch,")
# Sección Pruebas A/B
rep('<a href="#touches">Salidas y días de envío</a>', '<a href="#touches">Salidas y días de envío</a><a href="#abtests">Pruebas A/B</a>')
rep('<section id="detail"><h2>Detalle por contenido</h2>', '<section id="abtests"><h2>Pruebas A/B</h2><div class="panel" style="margin-bottom:14px"><p>Compara cada pieza de <b>test</b> con su pieza de <b>control</b>: la misma pieza sin test (por ejemplo <i>Email 1</i> vs. <i>Email 1 test</i>) o, si no existe, la que salió el mismo día en el mismo journey (por ejemplo <i>Email 1 test</i> vs. <i>Email 2</i>). La confianza indica qué tan probable es que la diferencia no sea casualidad: desde 95 % se declara ganador. Usa los filtros de arriba (mes, journey, iniciativa) para acotar.</p><b id="abCount"></b></div><div id="abList"></div></section><section id="detail"><h2>Detalle por contenido</h2>')
# Cambiar de mes conserva journeys, contenidos y medio elegidos
rep("$('channel').value=inErrors?'WhatsApp':'';options($('journey')", "$('channel').value=inErrors?'WhatsApp':(window.__keepCh||'');options($('journey')")
rep("function activatePeriod(){let p=PERIOD_SEL;", "function activatePeriod(){window.__keepCh=$('channel').disabled?'':$('channel').value;let p=PERIOD_SEL;")
rep("syncTouch();updateActivities();$('activity').value='';ASET=[];render();}", "syncTouch();updateActivities();render();}")
rep(";ASET=[]", ";ASET=[];AWANT=[]", 3)
rep("&&(!$('channel').value||x.ch===$('channel').value)).map(x=>x.name))].sort(),'Todos los contenidos')", "&&(!$('channel').value||x.ch===$('channel').value)&&mok(x)).map(x=>x.name))].sort(),'Todos los contenidos')")
# Hoja Top creativos
rep('<a href="#heatmap">Mapas de calor</a>', '<a href="#heatmap">Mapas de calor</a><a href="#topcreativos">Top creativos</a>')
rep('<section id="heatmap"><h2>Mapas de calor de comportamiento</h2>', '<section id="topcreativos"><h2>Top creativos</h2><div class="panel"><p>Ranking de creativos con mejor y menor rendimiento por <b>campaña del mensaje</b>. En Email se ordena por <b>CTR</b> y en WhatsApp por <b>lectura</b>. Un creativo que salió en varios journeys o fechas se suma en una sola fila. Solo entran al ranking los creativos con al menos 1.000 entregas; se muestran los 5 mejores y los 5 peores de cada campaña. Usa los filtros de arriba (mes, journeys, campaña del mensaje) para acotar.</p><div class="tcbar"><label>Medio<select id="tcCh"><option value="">Email y WhatsApp</option><option>Email</option><option>WhatsApp</option></select></label><label>Campaña<select id="tcCamp"><option value="">Todas las campañas</option></select></label><label>Ordenar campañas por<select id="tcOrd"><option value="s">Más envíos primero</option><option value="n">Nombre (A–Z)</option></select></label></div><div id="tcKpis"></div></div><div id="tcList"></div></section><section id="heatmap"><h2>Mapas de calor de comportamiento</h2>')
# Cambiar la referencia vuelve a pintar las vistas
rep("eRender=renderPro;",
    "eRender=function(id){renderPro(id);let r=$('easy_'+id);if(r)bindJpick(r,()=>eRender(id));if(r)bindMpick(r,(k,v)=>{px[k]=v;es.month=px.month;eRender(id)});if(r)r.querySelectorAll('[data-bench]').forEach(x=>x.onchange=()=>{BENCH_REF=x.value;$('benchRef').value=BENCH_REF;extra();eRender(id)})};$('benchRef').onchange=()=>{BENCH_REF=$('benchRef').value;extra()};$('heatSort').onchange=()=>{Object.keys(TSORT).filter(k=>k.startsWith('behaviorHeat#')).forEach(k=>delete TSORT[k]);extra()};const rAdv=render;render=function(){drawAdvPick();drawMCpick();drawCpick();rAdv();try{renderAB()}catch(e){console.error(e)}try{bindTop();renderTop()}catch(e){console.error(e)}};const rst=$('reset').onclick;$('reset').onclick=()=>{JSET=[];JWANT=[];JFAMSEL=[];MSET=[];MWANT=[];rst()};const sAll=$('simAll').onclick;$('simAll').onclick=()=>{JSET=[];JWANT=[];JFAMSEL=[];MSET=[];MWANT=[];sAll()};render();")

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
    data_url, cfg_url, modo_nombres = "data/data.json", "config/", "full"
    sitelinks = '<a href="companero/">Versión del compañero</a> · <a href="companero-clasico/">Clásica</a> · <a href="#" id="tecToggle">Ver nombres técnicos</a> · <label style="display:inline">Segmento <select id="segSel"><option value="">Toda banca productiva</option><option value="MIC">MIC</option><option value="PYM">PYM</option><option value="PRD">PRD</option><option value="Legacy">Antes del naming</option></select></label>'
else:
    data_url, cfg_url, modo_nombres = "../data/companero.json", "../config/", "materiales"
    sitelinks = '<a href="../">Versión del equipo</a> · <a href="../companero-clasico/">Clásica</a> · <a href="#" id="tecToggle">Ver nombres técnicos</a>'
s = s.replace("__SITELINKS__", sitelinks)
loader = """<style>.crow{display:flex;gap:10px;align-items:center}.cthumb{width:52px;height:52px;flex:0 0 52px;border-radius:7px;border:1px solid #dfe5ec;object-fit:cover;object-position:top;cursor:zoom-in;background:#fff}.cthumb.cnone{display:inline-flex;align-items:center;justify-content:center;text-align:center;font-size:9.5px;line-height:1.15;color:#94a3b8;background:#f4f6f9;cursor:default}#cmodal{position:fixed;inset:0;background:rgba(15,23,42,.55);display:none;align-items:center;justify-content:center;z-index:9999;padding:24px}.cmbox{background:#fff;border-radius:14px;max-width:900px;width:100%;max-height:90vh;overflow:auto;padding:20px;position:relative}.cmx{position:absolute;top:8px;right:12px;border:0;background:none;font-size:26px;cursor:pointer;color:#64748b}.cmgrid{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:20px}.cmgrid img{width:100%;border:1px solid #dfe5ec;border-radius:10px}.cmgrid p{margin:6px 0;font-size:14px}.cmsim{display:inline-block;background:#fff4d6;color:#6b4708;padding:3px 8px;border-radius:6px;font-size:12.5px!important}.tcrank{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;border-radius:999px;font-size:11.5px;font-weight:700;margin-right:4px}.tcrank.b{background:#e4f4ea;color:#17553a}.tcrank.w{background:#fff4d6;color:#6b4708}#tcKpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:12px 0}#tcKpis .kpi{display:flex;flex-direction:column;gap:3px;background:#f4f6f9;border-radius:8px;padding:10px 12px}#tcKpis .kpi span{font-size:12px;color:#64748b}#tcKpis .up{color:#17734f}#tcKpis .down{color:#9a5a12}.tcbar{display:flex;flex-wrap:wrap;gap:10px;align-items:end}.tcbar label{display:flex;flex-direction:column;font-size:12px;gap:3px}.jpick-months{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:6px 0 10px;padding:8px 10px;background:#f4f6f9;border-radius:8px;font-size:13px}.jpick-months span{font-weight:600;color:#475569}.jpick-months label{display:inline-flex;gap:5px;align-items:center;cursor:pointer}.jpick-umb{border:1px solid #cfe6da;border-radius:8px;padding:6px 8px 4px;margin:4px 0 8px;background:#f6fbf8}.jpick-umbh{color:#17734f}.abini{display:inline-block;margin-left:8px;font-size:11.5px;font-weight:700;padding:3px 9px;border-radius:999px;vertical-align:3px;border:1px solid}.abini.prof{background:#e8f6ee;color:#17734f;border-color:#a9dcc0}.abini.adq{background:#e8f0fc;color:#1d4f9c;border-color:#b3caef}.abini.con{background:#fff3e4;color:#9a5a12;border-color:#f0cf9f}tr.ablead td{background:#effaf3}tr.ablead td:first-child{box-shadow:inset 4px 0 0 #1f8a5b}.ablbl{display:inline-block;margin-left:6px;font-size:11px;font-weight:700;padding:2px 8px;border-radius:999px;background:#1f8a5b;color:#fff;vertical-align:1px}.ablbl.prov{background:#fff;color:#1f8a5b;border:1px solid #1f8a5b}.abdesc{margin:10px 0 12px;padding:10px 12px;border-left:3px solid #5b3cc4;background:#f7f5ff;border-radius:6px;font-size:13.5px;line-height:1.5}.abvs{margin-top:6px}.abvsx{color:#64748b;margin:0 6px}.abvar{color:#475569;font-weight:600}.abch{margin:16px 0 6px;font-size:14px;color:var(--ink,#16324f)}.abcard{margin-bottom:14px}.abcard h3{margin:0}.abtag{display:inline-block;font-size:11px;font-weight:700;padding:2px 7px;border-radius:999px;letter-spacing:.02em}.abtag.c{background:#e8edf3;color:#334155}.abtag.t{background:#ede7ff;color:#5b3cc4}.ablift td{padding-top:0;border-top:0}.ablift .up{color:#17734f;font-weight:600}.ablift .down{color:#b42318;font-weight:600}.abverd{margin:10px 0 0;padding-left:18px;line-height:1.6}.abwin{font-weight:700;padding:1px 6px;border-radius:5px}.abwin.t{background:#e4f4ea;color:#17553a}.abwin.c{background:#fff4d6;color:#6b4708}.cpick{min-width:260px;flex:2}.cpick-q{width:100%;margin:6px 0;padding:7px 9px;border:1px solid var(--line);border-radius:7px;font:inherit;font-size:13px}.cpick .jpick-o{padding-left:10px}#cpickAdv .jpick-body{left:0;right:auto}td .status{display:inline-block;min-width:62px;text-align:center}.jpick{position:relative;min-width:260px;flex:2}.mpick{position:relative;min-width:210px;flex:1}.jpick>label,.mpick>label{display:block;color:var(--muted);font-size:12px;font-weight:650;margin-bottom:6px}.jpick summary,.mpick summary{cursor:pointer;border:1px solid #c7d4e1;border-radius:7px;padding:8px 30px 8px 11px;background:#fff;list-style:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;position:relative}.jpick summary::-webkit-details-marker,.mpick summary::-webkit-details-marker{display:none}.jpick summary:after,.mpick summary:after{content:"▾";position:absolute;right:11px}.jpick-body{position:absolute;z-index:30;left:0;top:calc(100% + 4px);background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 12px 30px #0002;padding:10px;max-height:440px;overflow:auto;width:min(640px,92vw)}.pro-controls .jpick .jpick-body{left:auto;right:0}.jpick-actions{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:4px}.jpick-actions button{font-size:12px;padding:6px 10px}.jpick-actions button:disabled{opacity:.45;cursor:default}.jpick-help{font-size:11px;margin:0}.ini-seg>label{display:block;color:var(--muted);font-size:12px;font-weight:650;margin-bottom:6px}.pro-metrics>div.b-low{background:#fff4d6;box-shadow:inset 4px 0 0 #e0a526}.pro-metrics>div.b-ok{background:#e4f4ea;box-shadow:inset 4px 0 0 #2e9e6b}.pro-metrics>div.b-high{background:#cfe9dc;box-shadow:inset 4px 0 0 #176b50}.bchip{font-style:normal;font-size:10px;font-weight:700;border-radius:4px;padding:1px 6px;margin-left:6px;vertical-align:1px}.bchip.b-low{background:#f6d77f;color:#6b4708}.bchip.b-ok{background:#2e9e6b;color:#fff}.bchip.b-high{background:#176b50;color:#fff}.pro-vol{font-style:normal;font-size:13px;color:var(--muted);font-weight:600}.pro-bench{font-size:11px;color:var(--muted);margin:-6px 0 6px}#touchCards{grid-template-columns:repeat(5,minmax(0,1fr))}@media(max-width:1100px){#touchCards{grid-template-columns:repeat(2,minmax(0,1fr))}}main table thead th{cursor:pointer;user-select:none}main table.no-sort thead th{cursor:default}main table thead th:hover{color:var(--ink)}main th.sort-desc:after{content:' ▼';font-size:9px}main th.sort-asc:after{content:' ▲';font-size:9px}.pro-controls>.ini-seg,#jpickAdv>.ini-seg{flex:0 0 auto}.ini-btns{display:flex;gap:4px;flex-wrap:nowrap}.ini-btns button{white-space:nowrap}.ini-btns button{padding:8px 11px;font-size:13px}.ini-btns button b{font-weight:700;opacity:.75;margin-left:2px}.ini-btns button.on{background:#10384f;color:#fff;border-color:#10384f}.ini-btns button:disabled{opacity:.4;cursor:default}#jpickAdv{display:flex;gap:12px;align-items:end;flex-wrap:wrap}#mpickAdv{min-width:220px}.ini-tag{font-style:normal;font-size:10px;font-weight:700;border-radius:4px;padding:1px 6px;margin-left:4px;white-space:nowrap}.ini-adq{background:#e6eefc;color:#2457a7}.ini-prof{background:#e2f2ec;color:#176b50}.ini-con{background:#fff0db;color:#92501c}button.ini-adq{border-color:#b9cdf2}button.ini-prof{border-color:#b6dccd}button.ini-con{border-color:#f0cfa1}.jpick label.jpick-h{display:flex;gap:8px;align-items:center;font-weight:700;color:var(--ink);font-size:13px;padding:9px 6px 5px;border-top:1px solid var(--line);margin:0}.jpick label.jpick-o,.mpick label.jpick-o{display:flex;gap:8px;align-items:flex-start;font-weight:400;color:var(--ink);font-size:13px;padding:4px 6px 4px 24px;margin:0;cursor:pointer}.jpick label.jpick-o:hover,.mpick label.jpick-o:hover{background:#f1f7fa}.mpick-body{width:min(430px,92vw)}.mpick .jpick-actions button.on{background:#10384f;color:#fff;border-color:#10384f}.mpick small.muted{font-size:11px}.jpick label.jpick-sub{padding-left:46px}.jpick label.jpick-fam{background:#f3f8fb;border-radius:5px;margin-top:3px}.jpick label.jpick-o span{overflow-wrap:anywhere}.sitelinks{font-size:13px;margin-right:auto;margin-left:14px}.sitelinks a{font-weight:650}.sitelinks select{padding:4px 8px;margin-left:4px}</style>
<script>
/* Nombres amigables: mapa de la operación (config/nombres.json) + catálogo de naming (config/catalogo.json). */
function amigables(rows,errs,NOM,CAT,modo,TEC){window.ABMODO=TEC?'tec':modo;window.PRUEBAS=((NOM||{}).pruebas||[]).filter(x=>x&&x.piezas);
  NOM=NOM||{journeys:{},campanas:{},materiales:{}};CAT=CAT||{};
  const MM=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
  const nm=v=>String(v||'').normalize('NFKD').replace(/[̀-ͯ]/g,'').toLowerCase();
  const toks=v=>nm(v).replace(/-/g,'_').split(/[^a-z0-9]+/).filter(Boolean);
  const keyJ=j=>String(j||'').replace(/ /g,' ').split('(')[0].replace(/\s+/g,'').toLowerCase();
  const famJ=j=>keyJ(j).replace(/^j\d+_*/,'').replace(/_*\d{6,8}$/,'').replace(/_+/g,'_');
  const cap=t=>t?t[0].toUpperCase()+t.slice(1):t;
  const C=CAT.campana||{},P=CAT.producto||{},TRIBU=CAT.tribu||{};
  const PROD=[['alcancia','Alcancía'],['al','Alcancía'],['alc','Alcancía'],['cdt','CDT'],['fics','FICS'],['seg','Seguros'],['seguro','Seguros'],['libranza','Libranza'],['lib','Libranza'],['lbr','Libranza'],['tdc','Tarjeta de crédito'],['td','Tarjeta débito'],['crd','Crédito libre inversión'],['viv','Vivienda'],['microcredito','Microcrédito'],['prd','Microcrédito'],['mic','Microcrédito'],['cad','Cuentamiga'],['cuenta','Cuentamiga'],['cuentamiga','Cuentamiga']];
  const CAMPX={brebus:'Bre-B',breb:'Bre-B',brebgeneral:'Bre-B',hoppam:'Hola perdido',hoprea:'Hola perdido',hop:'Hola perdido',negocioamigo:'Negocio Amigo',nga:'Negocio Amigo',premioamigo:'Premio Amigo',pam:'Premio Amigo',cmi:'CMI',cmipy:'CMI Pymes',tyg:'Transa y Gana',etn:'Equipemos tu Negocio',mpa:'Mi Pago Amigo'};
  const SEGL={tradicionales:'Tradicionales',sinllave:'Sin llave',perdidos:'Perdidos',nequilovers:'Nequilovers',nuevos:'Nuevos',receptores:'Receptores',inactivos:'Inactivos',aprendices:'Aprendices',frecuentes:'Frecuentes',ios:'iOS',and:'Android',referidos:'Referidos',antiguo:'Antiguos',nuevo:'Nuevo',pasivo:'Pasivo',activo:'Activo',alivcob:'Alivios cobranzas',dctasa:'Tasa descuento',ncint:'No cobro de intereses',ampl:'Ampliación plazo crédito',aliv50:'Alivio 50% cuota',ayviv:'Ayuda vivienda'};
  const segPairs=[['nequilovers','Nequilovers'],['sinllave','Sin llave'],['tradicionales','Tradicionales'],['perdidos','Perdidos'],['nuevos','Nuevos'],['receptores','Receptores']];
  const campFix=(c,j)=>{const t=keyJ(j);if(/^j\d+_pym_prof_tx_nbe_act/.test(t))return 'NBE Pymes';if(!/prd|mic/.test(t))return c;if(/preofert|_po_/.test(t))return 'MIC Preoferta'+(/retanq/.test(t)?' retanqueo':/nuevo/.test(t)?' nuevo':/compra/.test(t)?' compra de cartera':/cesion/.test(t)?' cesión':'');if(/preaprob|_pa_|_part_/.test(t))return 'MIC Preaprobados'+(/retanq|_part_/.test(t)?' retanqueo':/nuevo/.test(t)?' nuevo':'');return c};
  const vfFix=(c,j,mapped)=>!mapped&&toks(j).includes('vf')&&!/venta en fr/i.test(c)?c+' venta en frío':c;
  const isPre=j=>{const t=keyJ(j);return /prd|mic/.test(t)&&/preofert|preaprob|_po_|_pa_|_part_/.test(t)};
  const ruleIni=r=>{const j=nm(r.j),t=j.split(/[^a-z0-9]+/),txt=nm(r.subject)+' '+nm(r.name);if(t.includes('con')||t.includes('hop')||j.includes('conservacion')||/hola[^a-z0-9]*perdid/.test(txt))return 'con';if(t.includes('adq')||t.includes('onb')||j.includes('onboarding'))return 'adq';return 'prof'};
  const mapJ=j=>(NOM.journeys||{})[keyJ(j)]||null,mapF=j=>(NOM.campanas||{})[famJ(j)]||null;
  const autoCamp=j=>{const t=toks(j).filter((x,i)=>!(i===0&&/^j\d+$/.test(x))&&!/^\d{6,8}$/.test(x));const cs=[...new Set(t.filter(x=>x!=='gen'&&(C[x]||CAMPX[x])).map(x=>CAMPX[x]||C[x]))];if(cs.length){const nbe=cs.indexOf(C.nbe);if(nbe>=0&&cs.length>1){cs.splice(nbe,1);return 'NBE '+cs.join(' ')}return cs.join(' · ')}
    const keep=t.filter(x=>!TRIBU[x]&&!['md','mkt','prof','tx','gen','act'].includes(x)).map(x=>({prd:'PRD',bau:'BAU',cmi:'CMI',cdt:'CDT',fics:'FICS',vf:'venta en frío',po:'preoferta'})[x]||(P[x]&&x!=='gen'?P[x]:x));return cap(keep.join(' '))||j};
  const mes=(j,dates)=>{const m=keyJ(j).match(/(\d{2})(\d{2})(\d{2}|\d{4})$/);if(m&&+m[2]>=1&&+m[2]<=12&&(m[3].length===2||m[3].startsWith('20')))return MM[+m[2]-1]+' '+(m[3].length===2?'20'+m[3]:m[3]);const d=(dates||[]).sort()[0];return d?MM[+d.slice(5,7)-1]+' '+d.slice(0,4):''};
  const version=j=>{const m=String(j).trim().match(/^j(\d+)/i);return m?'j'+m[1]:''};
  const firstDates={};rows.forEach(r=>{(firstDates[r.j]=firstDates[r.j]||[]).push(r.date)});
  rows.forEach(r=>{const mj=mapJ(r.j),mf=mapF(r.j);r.ini=isPre(r.j)?'prof':(mj&&mj.iniciativa)||(mf&&mf.iniciativa)||ruleIni(r);r.jt=r.j;r.namet=r.name;r.aud=r.aud||(mj&&mj.audiencia)||''});
  window.FAMMAP={};window.SEGMAP={};window.TECH={};
  if(TEC)return {rows,errs};
  const jName={},used={},nName={},usedN={},nMC={};
  const friendlyJ=j=>{if(jName[j])return jName[j];const mj=mapJ(j),mf=mapF(j),camp=vfFix(campFix((mj&&mj.campana)||(mf&&mf.campana)||autoCamp(j),j),j,!!(mj||mf));let lab=[camp,version(j),mes(j,firstDates[j])].filter(Boolean).join(' · ');if(used[lab]&&used[lab]!==j)lab+=' · '+(keyJ(j).match(/\d{6,8}$/)||[''])[0];used[lab]=j;jName[j]=lab;window.FAMMAP[lab]=camp;window.TECH[lab]=j;return lab};
  const friendlyN=(r,camp)=>{const k=r.ch+'|'+r.namet+'|'+r.jt;if(nName[k])return nName[k];const ov=(NOM.materiales||{})[r.namet];if(ov){nName[k]=ov;return ov}
    const tn=toks(r.namet),ta=toks(r.activity),all=[...tn.filter((x,i)=>!(i===0&&TRIBU[x])),...ta.filter((x,i)=>!(i===0&&TRIBU[x]))];
    let lab=null;for(const x of all){if(x!=='gen'&&x!=='nbe'&&x!=='bau'&&(CAMPX[x]||C[x])){lab=CAMPX[x]||C[x];break}}
    const glued=all.map(x=>(x.match(/^(al|cad|cdt|crd|fics|seg|lib|tdc|td|prd)(ap|us|sol)$/)||[])[1]).filter(Boolean);
    if(!lab)for(const [code,l] of PROD){if(all.includes(code)||glued.includes(code)){lab=l;break}}
    if(lab&&lab!==camp&&all.includes('vf'))lab+=' venta en frío';
    if(!lab)lab=camp;
    const isCon=all.some(x=>x==='con'||/^conserva(dos?|cion)$/.test(x)),conMsg=r.ini!=='con'&&isCon;
    if(conMsg&&lab==='Cuentamiga')lab='Cuentamiga reactivación';
    const lab0=lab;
    const sg=[conMsg?'Conservados':'',...new Set(all.filter(x=>SEGL[x]).map(x=>SEGL[x]))].filter(Boolean).slice(0,2).join(' ');
    const m=(nm(r.namet).match(/(?:email|mail|whatsapp|whastapp|wa)[_\s]?(\d+)/)||nm(r.activity).match(/(?:email|mail|whatsapp|whastapp|wa)[_\s]?(\d+)/)||[])[1];
    const v=(String(r.namet).match(/_([a-c])\s*$/i)||[])[1];
    let out=[lab,sg,r.ch+(m?' '+m:'')+(v?' '+v.toUpperCase():'')].filter(Boolean).join(' · ');
    nName[k]=out;nMC[k]=[lab0,conMsg];return out};
  // Si dos materiales distintos del mismo journey quedan con el mismo nombre, se agrega lo que los diferencia (producto, segmento o pieza)
  const DIFX={alap:'Alcancía',cadap:'Cuentamiga',cdtap:'CDT',fcsap:'FICS',segap:'Seguros',mic:'MIC',pym:'PYM',prd:'PRD',vf:'venta en frío',ap:'aprobado',po:'preoferta',test:'prueba',img:'imagen',video:'video',h:'hombre',m:'mujer',cel:'celular'};
  const difTok=x=>{if(DIFX[x])return DIFX[x];if(CAMPX[x])return CAMPX[x];if(SEGL[x])return SEGL[x];for(const [c,l] of PROD)if(x===c||(x.length>3&&x.startsWith(c)&&c.length>=3))return l;return x};
  const IGN=new Set(['email','emai','mail','whatsapp','whastapp','whats','wa','md','tx','txr','trx','prof','gen','con','us','c','j','md','micro','persona']);
  const splitT=v=>nm(v).replace(/[-_\s]+/g,' ').replace(/([a-z])([0-9])/g,'$1 $2').replace(/([0-9])([a-z])/g,'$1 $2').split(/[^a-z0-9]+/).filter(Boolean);
  const camel=v=>String(v).replace(/([a-z])([A-Z])/g,'$1 $2');
  function desamb(list){const T=list.map(r=>splitT(camel(r.namet)).filter(x=>!/^\d{6,}$/.test(x)&&!/^j\d+[a-z]?$/.test(x)));const common=T.reduce((a,t)=>a.filter(x=>t.includes(x)),T[0]);const lab=T.map(t=>{const d=[...new Set(t.filter(x=>!common.includes(x)&&!IGN.has(x)))];const w=d.filter(x=>!/^\d+$/.test(x)).map(difTok);const nums=d.filter(x=>/^\d+$/.test(x));return [...new Set(w)].slice(0,3).join(' ')+(nums.length&&!w.length?'versión '+nums[nums.length-1]:'')});return lab.map(x=>cap(x.trim()))}
  const map={};
  rows.forEach(r=>{const j=modo==='full'?friendlyJ(r.jt):r.jt,camp=modo==='full'?window.FAMMAP[j]:(mapF(r.jt)||{}).campana||autoCamp(r.jt);r.name=friendlyN(r,camp);if(modo==='full')r.j=j;map[r.jt+'|'+r.namet+'|'+r.date+'|'+r.ch]=[r.j,r.name]});
  rows.forEach(r=>{const z=nMC[r.ch+'|'+r.namet+'|'+r.jt]||[String(r.name).split(' · ')[0],false];r.mc=z[0];const fam=modo==='full'?(window.FAMMAP[r.j]||''):'NBE x';r.grpc=z[1]&&r.ini!=='con'?'Conservados':''});
  const grp={};rows.forEach(r=>{const g=r.jt+'|'+r.name;(grp[g]=grp[g]||{})[r.namet]=r});
  const ren={};Object.values(grp).forEach(o=>{const ks=Object.keys(o);if(ks.length<2)return;const labs=desamb(ks.map(k=>o[k]));const byL={};ks.forEach((k,i)=>(byL[labs[i]]=byL[labs[i]]||[]).push(i));Object.values(byL).filter(v=>v.length>1).forEach(ix=>{const l2=desamb(ix.map(i=>o[ks[i]]));ix.forEach((i,z)=>{if(l2[z]&&!labs[i].toLowerCase().includes(l2[z].toLowerCase()))labs[i]=(labs[i]?labs[i]+' ':'')+l2[z].toLowerCase()})});const seen={};ks.forEach((k,i)=>{let l=o[k].name+(labs[i]?' · '+labs[i]:'');if(seen[l]){let n=2;while(seen[l+' ('+n+')'])n++;l+=' ('+n+')'}seen[l]=1;ren[o[k].jt+'|'+k]=l})});
  rows.forEach(r=>{const l=ren[r.jt+'|'+r.namet];if(l)r.name=l;window.TECH[r.name]=r.namet;const tn=toks(r.namet);window.SEGMAP[r.name]=(segPairs.find(([s])=>tn.includes(s))||[])[1]||'Sin segmento identificado';map[r.jt+'|'+r.namet+'|'+r.date+'|'+r.ch]=[r.j,r.name]});
  errs=errs.map(e=>{const m=map[e.j+'|'+e.name+'|'+e.date+'|WhatsApp'];return m?Object.assign({},e,{j:m[0],name:m[1],jt:e.j,namet:e.name}):e});
  return {rows,errs};
}
/* Cargador: lee los datos del día (Apps Script los actualiza cada mañana) y ejecuta el tablero. */
(function(){
  const M=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  const PNAME=p=>M[+p.slice(5,7)-1]+' '+p.slice(0,4);
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const seg=new URLSearchParams(location.search).get('seg')||'';
  const segSel=document.getElementById('segSel');
  if(segSel){segSel.value=seg;segSel.onchange=()=>{const u=new URL(location.href);segSel.value?u.searchParams.set('seg',segSel.value):u.searchParams.delete('seg');location.href=u.toString()};}
  const getJ=(u,req)=>fetch(u+'?v='+Date.now(),{cache:'no-store'}).then(r=>{if(!r.ok){if(req)throw new Error(r.status);return null}return r.json()}).catch(e=>{if(req)throw e;return null});
  Promise.all([window.__DATA?Promise.resolve(window.__DATA):getJ('__DATA__',1),window.__NOMBRES!==undefined?Promise.resolve(window.__NOMBRES):getJ('__CFG__nombres.json'),window.__CAT!==undefined?Promise.resolve(window.__CAT):getJ('__CFG__catalogo.json'),window.__CREAT!==undefined?Promise.resolve(window.__CREAT):getJ('__CFG__creatividades.json')]).then(([J,NOM,CAT,CR])=>{window.CREAT=(CR&&CR.piezas)||{};window.CREAT_SIM=!!(CR&&CR.simulacion);
    let rows=J.rows||J.DATA,errs=J.errors||J.ERR,meta=J.meta||{};
    const TEC=new URLSearchParams(location.search).get('tec')==='1';
    const tt=document.getElementById('tecToggle');if(tt){tt.textContent=TEC?'Ver nombres amigables':'Ver nombres técnicos';tt.onclick=e=>{e.preventDefault();const u=new URL(location.href);TEC?u.searchParams.delete('tec'):u.searchParams.set('tec','1');location.href=u.toString()}}
    ({rows,errs}=amigables(rows,errs,NOM,CAT,'__MODO__',TEC));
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
</script>""".replace("__DATA__", data_url).replace("__CFG__", cfg_url).replace("__MODO__", modo_nombres)
head, sep, tail = s.rpartition("</body></html>")
if not sep:
    raise SystemExit("Falta </body></html> al final")
s = head + loader + sep + tail
open(out_path, "w", encoding="utf-8").write(s)
print("OK", out_path, len(s))
