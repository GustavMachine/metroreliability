'use strict';
const $=id=>document.getElementById(id), signals={reservoirs:'Reservoir pressure (bar)',tp2:'TP2 (bar)',tp3:'TP3 (bar)',motor_current:'Motor current (A)',oil_temperature:'Oil temperature (°C)',comp:'COMP (digital)'};
let rows=[],i=0,timer=null;
function validate(p){if(p.status!=='CANDIDATE_HISTORICAL'||!/^[a-f0-9]{64}$/i.test(p.source_sha256)||!Array.isArray(p.rows)||p.rows.length===0||p.rows.length>20000)throw Error('Invalid export');let last=-Infinity;for(const r of p.rows){const t=Date.parse(r.timestamp.replace(' ','T')+'Z');if(!Number.isFinite(t)||t<=last||!Number.isInteger(r.segment_id)||Object.keys(signals).some(k=>!Number.isFinite(r[k])))throw Error('Invalid observation');last=t;}return p.rows;}
function pause(){clearTimeout(timer);timer=null;}
function render(){const r=rows[i];$('metrics').replaceChildren();for(const [k,label] of Object.entries(signals)){const s=document.createElement('section'),l=document.createElement('small'),v=document.createElement('strong');l.textContent=label;v.textContent=r?r[k].toFixed(2):'—';s.append(l,v);$('metrics').append(s);}$('time').textContent=r?r.timestamp+' (source clock; timezone unverified) | Segment '+r.segment_id+(i>0&&r.segment_id!==rows[i-1].segment_id?' | Gap before observation':''):'—';$('seek').value=i;const c=$('chart'),w=c.clientWidth,h=280;c.width=w;c.height=h;const x=c.getContext('2d');x.clearRect(0,0,w,h);if(!r)return;const a=rows.slice(Math.max(0,i-299),i+1),k=$('signal').value,lo=Math.min(...a.map(r=>r[k])),hi=Math.max(...a.map(r=>r[k]));x.fillStyle='#9fb2c8';x.fillText(hi.toFixed(2),4,14);x.fillText(lo.toFixed(2),4,h-5);x.strokeStyle='#62e1d2';x.lineWidth=2;x.beginPath();a.forEach((r,j)=>{const px=45+j*(w-55)/Math.max(1,a.length-1),py=20+(hi-r[k])*(h-40)/(hi-lo||1);if(!j||r.segment_id!==a[j-1].segment_id)x.moveTo(px,py);else x.lineTo(px,py);});x.stroke();}
function step(){if(i>=rows.length-1){pause();return;}const a=rows[i],b=rows[i+1],dt=Date.parse(b.timestamp.replace(' ','T')+'Z')-Date.parse(a.timestamp.replace(' ','T')+'Z');timer=setTimeout(()=>{i++;render();step();},a.segment_id===b.segment_id?Math.max(16,dt/Number($('speed').value)):16);}
const replayIntegrity = 'sha256-EwEO3W08HmxsAGAn7sclqHx+KaxTTAfLVHgTMgBDuA4=';
let loadGeneration = 0;

function showReplay(payload, builtIn) {
    const observations = validate(payload);
    pause();
    rows = observations;
    i = 0;
    $('status').textContent = builtIn ? 'Verified reference replay' : 'Imported historical replay';
    $('source').textContent = rows.length + ' observations | Source SHA-256: ' + payload.source_sha256;
    $('seek').max = rows.length - 1;
    for (const id of ['seek', 'play', 'pause']) $(id).disabled = false;
    render();
}

async function loadReferenceReplay() {
    const generation = ++loadGeneration;
    $('status').textContent = 'Loading verified reference replay…';
    try {
        const response = await fetch('./replay.json', { integrity: replayIntegrity });
        if (!response.ok) throw Error('HTTP ' + response.status);
        const payload = await response.json();
        if (generation === loadGeneration) showReplay(payload, true);
    } catch {
        if (generation === loadGeneration) {
            $('status').textContent = 'Reference replay unavailable. Select a historical JSON file to replay.';
        }
    }
}

for (const [key, label] of Object.entries(signals)) $('signal').add(new Option(label, key));
$('referenceReplay').onclick = loadReferenceReplay;
$('file').onchange = async () => {
    const file = $('file').files[0];
    if (!file) return;
    const generation = ++loadGeneration;
    try {
        const payload = JSON.parse(await file.text());
        if (generation === loadGeneration) showReplay(payload, false);
    } catch (error) {
        if (generation === loadGeneration) $('status').textContent = 'Import rejected: ' + error.message;
    }
};
$('play').onclick=()=>{pause();step();};$('pause').onclick=pause;$('seek').oninput=()=>{pause();i=Number($('seek').value);render();};$('signal').onchange=render;window.onresize=render;for(const id of ['n','m','c','f'])$(id).oninput=()=>{const a=['n','m','c','f'].map(k=>Number($(k).value));$('cost').textContent=a.every(v=>Number.isFinite(v)&&v>=0)&&Number.isInteger(a[0])&&Number.isInteger(a[1])?(a[0]*a[2]+a[1]*a[3]).toFixed(2):'Invalid inputs';};render();

loadReferenceReplay();
