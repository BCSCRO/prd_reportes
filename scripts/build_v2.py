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
function ini(x){const nm=v=>String(v||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();const r=typeof x==='string'?{j:x}:x,j=nm(r.j),t=j.split(/[^a-z0-9]+/),txt=nm(r.subject)+' '+nm(r.name);if(t.includes('con')||t.includes('hop')||j.includes('conservacion')||/hola[^a-z0-9]*perdid/.test(txt))return 'con';if(t.includes('adq')||t.includes('onb')||j.includes('onboarding'))return 'adq';return 'prof'}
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
var JSET=[],JPOPEN='',INI_SEL='';
function jok(j){return (!INI_SEL||jini(j)===INI_SEL)&&(!JSET.length||JSET.includes(j))}
function jlabel(){return (INI_SEL?iniName(INI_SEL)+' · ':'')+(!JSET.length?'Todos los journeys':JSET.join(', '))}
function jpicker(groups,id){const all0=[...new Set(groups.flatMap(g=>g[1].map(o=>o[0])))];const cnt={adq:0,prof:0,con:0};all0.forEach(j=>cnt[jini(j)]++);groups=groups.map(([l,os])=>[l,os.filter(o=>!INI_SEL||jini(o[0])===INI_SEL)]).filter(g=>g[1].length);const all=[...new Set(groups.flatMap(g=>g[1].map(o=>o[0])))];JFAMALL={};all.forEach(j=>{const f=famOf(j);(JFAMALL[f]=JFAMALL[f]||[]).push(j)});JSET=JSET.filter(j=>all.includes(j));const only=INI_SEL?null:['adq','prof','con'].find(i=>JSET.length&&JSET.length===cnt[i]&&JSET.every(j=>jini(j)===i));const fset=[...new Set(JSET.map(famOf))],fam1=JSET.length>1&&fset.length===1?fset[0]:null,famAll=fam1?all.filter(j=>famOf(j)===fam1).length===JSET.length:false;const lab=famAll?fam1+' · '+JSET.length+' versiones':!JSET.length?'Todos los journeys'+(INI_SEL?' de '+iniName(INI_SEL).toLowerCase():'')+' ('+all.length+')':only?iniName(only)+' · '+JSET.length+' journeys':JSET.length===1?JSET[0]:JSET.length+' journeys seleccionados';const X='\u0001';
return `<div class="ini-seg"><label>Iniciativa</label><div class="ini-btns">${[['','Todas',all0.length],...['adq','prof','con'].map(i=>[i,iniName(i),cnt[i]])].map(([v,t,n])=>`<button type="button" data-inisel="${v}" class="${v?'ini-'+v:''} ${INI_SEL===v?'on':''}" ${n||!v?'':'disabled'}>${t} <b>${n}</b></button>`).join('')}</div></div><div class="jpick"><label>Journeys (según meses con envíos)</label><details data-jpick="${id}" ${JPOPEN===id?'open':''}><summary title="${esc(jlabel())}">${esc(lab)}</summary><div class="jpick-body"><div class="jpick-actions"><button type="button" data-jall>Ver todos</button><small class="jpick-help">Marca uno o varios journeys${INI_SEL?' de '+iniName(INI_SEL).toLowerCase():''}. Marca el mes para seleccionar todos sus journeys.</small></div>${groups.map(([l,os])=>`<div class="jpick-group"><label class="jpick-h"><input type="checkbox" data-jgroup="${esc(os.map(o=>o[0]).join(X))}" ${JSET.length&&os.every(o=>JSET.includes(o[0]))?'checked':''}> ${esc(l)} · ${os.length} journeys</label>${jfam(os)}</div>`).join('')}</div></details></div>`}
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
function famOf(j){return String(j).toLowerCase().replace(/^j\d+[_\s]*/,'').replace(/[_\s]*\d{6,8}$/,'').replace(/\s+/g,'').replace(/_+/g,'_')}
function jopt(v,t,sub){return `<label class="jpick-o${sub?' jpick-sub':''}"><input type="checkbox" value="${esc(v)}" ${JSET.includes(v)?'checked':''}> <span>${esc(t)} <i class="ini-tag ini-${jini(v)}">${iniName(jini(v))}</i></span></label>`}
var JFAMALL={};function jfam(os){const fams=[],by={};os.forEach(o=>{const f=famOf(o[0]);if(!by[f]){by[f]=[];fams.push(f)}by[f].push(o)});return fams.map(f=>{const vs=by[f],ids=JFAMALL[f]||vs.map(o=>o[0]);if(ids.length===1)return jopt(vs[0][0],vs[0][1]);const extra=ids.length-vs.length;return `<label class="jpick-o jpick-fam"><input type="checkbox" data-jgroup="${esc(ids.join('\u0001'))}" ${ids.every(v=>JSET.includes(v))?'checked':''}> <span><b>${esc(f)}</b> · ${ids.length} versiones${extra>0?' en los meses elegidos':''} (todas)</span></label>`+vs.map(o=>jopt(o[0],o[1],1)).join('')}).join('')}
function bindJpick(root,cb){root.querySelectorAll('[data-inisel]').forEach(b=>b.onclick=()=>{INI_SEL=b.dataset.inisel;JSET=JSET.filter(j=>!INI_SEL||jini(j)===INI_SEL);cb()});root.querySelectorAll('details[data-jpick]').forEach(d=>{const id=d.dataset.jpick;d.ontoggle=()=>{JPOPEN=d.open?id:(JPOPEN===id?'':JPOPEN)};d.querySelectorAll('input[value]').forEach(i=>i.onchange=()=>{JSET=i.checked?[...new Set([...JSET,i.value])]:JSET.filter(x=>x!==i.value);JPOPEN=id;cb()});d.querySelectorAll('[data-jgroup]').forEach(i=>i.onchange=()=>{const js=i.dataset.jgroup.split('\u0001');JSET=i.checked?[...new Set([...JSET,...js])]:JSET.filter(x=>!js.includes(x));JPOPEN=id;cb()});const a=d.querySelector('[data-jall]');if(a)a.onclick=()=>{JSET=[];JPOPEN=id;cb()};d.querySelectorAll('[data-jini]').forEach(b=>b.onclick=()=>{const all=[...new Set([...d.querySelectorAll('input[value]')].map(x=>x.value))];JSET=all.filter(j=>jini(j)===b.dataset.jini);JPOPEN=id;cb()})})}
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
    "table(['Journey','Medio','Salidas por contenido','Días de envío','Impactos','Entregas','Aperturas / lecturas'],[...new Set(sent.map(x=>x.j+'|'+x.ch))].map(k=>{let [j,c]=k.split('|'),r=sent.filter(x=>x.j===j&&x.ch===c),a=sum(r);return [j,c,n(touch(r)),[...new Set(r.map(x=>x.date))].sort().join(', '),n(a.s),n(a.d)+' · '+pct(a.dr),n(a.o)+' '+(c==='Email'?'aperturas':'lecturas')+' · '+pct(a.or)]}))")
rep("${bar('Entrega',x.dr,100,'#3269ad',true)}${bar(dc==='Email'?'Apertura':'Lectura',x.or,100,'#087e75',true)}",
    "${bar('Entrega · '+n(x.d)+' de '+n(x.s)+' envíos',x.dr,100,'#3269ad',true)}${bar((dc==='Email'?'Apertura · '+n(x.o)+' aperturas':'Lectura · '+n(x.o)+' lecturas'),x.or,100,'#087e75',true)}")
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
# Cambiar la referencia vuelve a pintar las vistas
rep("eRender=renderPro;",
    "eRender=function(id){renderPro(id);let r=$('easy_'+id);if(r)bindJpick(r,()=>eRender(id));if(r)bindMpick(r,(k,v)=>{px[k]=v;es.month=px.month;eRender(id)});if(r)r.querySelectorAll('[data-bench]').forEach(x=>x.onchange=()=>{BENCH_REF=x.value;$('benchRef').value=BENCH_REF;extra();eRender(id)})};$('benchRef').onchange=()=>{BENCH_REF=$('benchRef').value;extra()};$('heatSort').onchange=()=>{Object.keys(TSORT).filter(k=>k.startsWith('behaviorHeat#')).forEach(k=>delete TSORT[k]);extra()};const rAdv=render;render=function(){drawAdvPick();rAdv()};const rst=$('reset').onclick;$('reset').onclick=()=>{JSET=[];rst()};const sAll=$('simAll').onclick;$('simAll').onclick=()=>{JSET=[];sAll()};render();")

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
loader = """<style>.jpick{position:relative;min-width:260px;flex:2}.mpick{position:relative;min-width:210px;flex:1}.jpick>label,.mpick>label{display:block;color:var(--muted);font-size:12px;font-weight:650;margin-bottom:6px}.jpick summary,.mpick summary{cursor:pointer;border:1px solid #c7d4e1;border-radius:7px;padding:8px 30px 8px 11px;background:#fff;list-style:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;position:relative}.jpick summary::-webkit-details-marker,.mpick summary::-webkit-details-marker{display:none}.jpick summary:after,.mpick summary:after{content:"▾";position:absolute;right:11px}.jpick-body{position:absolute;z-index:30;left:0;top:calc(100% + 4px);background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 12px 30px #0002;padding:10px;max-height:440px;overflow:auto;width:min(640px,92vw)}.pro-controls .jpick .jpick-body{left:auto;right:0}.jpick-actions{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:4px}.jpick-actions button{font-size:12px;padding:6px 10px}.jpick-actions button:disabled{opacity:.45;cursor:default}.jpick-help{font-size:11px;margin:0}.ini-seg>label{display:block;color:var(--muted);font-size:12px;font-weight:650;margin-bottom:6px}.pro-metrics>div.b-low{background:#fff4d6;box-shadow:inset 4px 0 0 #e0a526}.pro-metrics>div.b-ok{background:#e4f4ea;box-shadow:inset 4px 0 0 #2e9e6b}.pro-metrics>div.b-high{background:#cfe9dc;box-shadow:inset 4px 0 0 #176b50}.bchip{font-style:normal;font-size:10px;font-weight:700;border-radius:4px;padding:1px 6px;margin-left:6px;vertical-align:1px}.bchip.b-low{background:#f6d77f;color:#6b4708}.bchip.b-ok{background:#2e9e6b;color:#fff}.bchip.b-high{background:#176b50;color:#fff}.pro-vol{font-style:normal;font-size:13px;color:var(--muted);font-weight:600}.pro-bench{font-size:11px;color:var(--muted);margin:-6px 0 6px}#touchCards{grid-template-columns:repeat(5,minmax(0,1fr))}@media(max-width:1100px){#touchCards{grid-template-columns:repeat(2,minmax(0,1fr))}}main table thead th{cursor:pointer;user-select:none}main table.no-sort thead th{cursor:default}main table thead th:hover{color:var(--ink)}main th.sort-desc:after{content:' ▼';font-size:9px}main th.sort-asc:after{content:' ▲';font-size:9px}.pro-controls>.ini-seg,#jpickAdv>.ini-seg{flex:0 0 auto}.ini-btns{display:flex;gap:4px;flex-wrap:nowrap}.ini-btns button{white-space:nowrap}.ini-btns button{padding:8px 11px;font-size:13px}.ini-btns button b{font-weight:700;opacity:.75;margin-left:2px}.ini-btns button.on{background:#10384f;color:#fff;border-color:#10384f}.ini-btns button:disabled{opacity:.4;cursor:default}#jpickAdv{display:flex;gap:12px;align-items:end;flex-wrap:wrap}#mpickAdv{min-width:220px}.ini-tag{font-style:normal;font-size:10px;font-weight:700;border-radius:4px;padding:1px 6px;margin-left:4px;white-space:nowrap}.ini-adq{background:#e6eefc;color:#2457a7}.ini-prof{background:#e2f2ec;color:#176b50}.ini-con{background:#fff0db;color:#92501c}button.ini-adq{border-color:#b9cdf2}button.ini-prof{border-color:#b6dccd}button.ini-con{border-color:#f0cfa1}.jpick label.jpick-h{display:flex;gap:8px;align-items:center;font-weight:700;color:var(--ink);font-size:13px;padding:9px 6px 5px;border-top:1px solid var(--line);margin:0}.jpick label.jpick-o,.mpick label.jpick-o{display:flex;gap:8px;align-items:flex-start;font-weight:400;color:var(--ink);font-size:13px;padding:4px 6px 4px 24px;margin:0;cursor:pointer}.jpick label.jpick-o:hover,.mpick label.jpick-o:hover{background:#f1f7fa}.mpick-body{width:min(430px,92vw)}.mpick .jpick-actions button.on{background:#10384f;color:#fff;border-color:#10384f}.mpick small.muted{font-size:11px}.jpick label.jpick-sub{padding-left:46px}.jpick label.jpick-fam{background:#f3f8fb;border-radius:5px;margin-top:3px}.jpick label.jpick-o span{overflow-wrap:anywhere}.sitelinks{font-size:13px;margin-right:auto;margin-left:14px}.sitelinks a{font-weight:650}.sitelinks select{padding:4px 8px;margin-left:4px}</style>
<script>
/* Cargador: lee los datos del día (Apps Script los actualiza cada mañana) y ejecuta el tablero. */
(function(){
  const M=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  const PNAME=p=>M[+p.slice(5,7)-1]+' '+p.slice(0,4);
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const seg=new URLSearchParams(location.search).get('seg')||'';
  const segSel=document.getElementById('segSel');
  if(segSel){segSel.value=seg;segSel.onchange=()=>{const u=new URL(location.href);segSel.value?u.searchParams.set('seg',segSel.value):u.searchParams.delete('seg');location.href=u.toString()};}
  (window.__DATA?Promise.resolve(window.__DATA):fetch('__DATA__?v='+Date.now(),{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})).then(J=>{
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
