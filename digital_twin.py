"""Three.js digital twin embedded in the Streamlit application."""

import json

import streamlit as st
import streamlit.components.v1 as components


def show_digital_twin(config, state):
    """Render a Three.js machine using only the Python-provided state/events."""
    safe_state = json.dumps(state, separators=(",", ":")).replace("<", "\\u003c")
    template = r'''<!doctype html>
<html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#090e14;color:#e8edf3;font:13px Inter,Arial,sans-serif}
.frame{height:590px;position:relative;overflow:hidden;border:1px solid #263442;border-radius:14px;background:radial-gradient(ellipse at 50% 30%,#182531,#090e14 75%)}
#machine{position:absolute;inset:0}canvas{display:block;width:100%;height:100%}
.hud{position:absolute;z-index:2;pointer-events:none}.top{left:18px;right:18px;top:14px;display:flex;justify-content:space-between;align-items:start}
.title{font-weight:800;letter-spacing:.14em;font-size:12px}.sub{color:#8292a1;font-size:11px;margin-top:5px}.pill{border:1px solid #314557;border-radius:99px;padding:7px 11px;background:#101922;color:#7ee0a5;font-size:10px;letter-spacing:.12em;font-weight:700}
.buttons{right:15px;bottom:14px;display:flex;gap:8px;pointer-events:auto}.buttons button{border:1px solid #364757;border-radius:8px;background:#121c25;color:#dce5ec;padding:8px 11px;cursor:pointer;font-size:11px}.buttons button:hover{border-color:#ff9b32}
.readout{left:16px;bottom:14px;max-width:55%;padding:9px 12px;background:#101922e8;border:1px solid #263442;border-radius:8px;color:#aebac5;font:11px ui-monospace,monospace}
.inspect{position:absolute;z-index:3;right:16px;top:63px;width:220px;padding:12px;background:#101922ed;border:1px solid #334452;border-radius:9px;display:none}.inspect strong{display:block;color:#ffb45e;letter-spacing:.08em;font-size:10px;margin-bottom:6px}.inspect span{color:#b8c4cd;line-height:1.45;font-size:11px}
.hint{position:absolute;left:50%;transform:translateX(-50%);bottom:17px;color:#667685;font-size:10px;pointer-events:none}
</style></head><body><div class="frame">
<div id="machine"></div><div class="hud top"><div><div class="title">VIRTUAL TEST STATION · 3D TWIN</div><div class="sub" id="specs"></div></div><div class="pill" id="status">SYSTEM READY</div></div>
<div class="inspect" id="inspect"><strong id="inspectName"></strong><span id="inspectBody"></span></div>
<div class="readout" id="readout">CURRENT 0 A&nbsp;&nbsp; | &nbsp;&nbsp;K1 OPEN&nbsp;&nbsp; | &nbsp;&nbsp;MCB READY</div>
<div class="hint">DRAG TO ROTATE · SCROLL TO ZOOM · CLICK EQUIPMENT TO INSPECT</div>
<div class="hud buttons"><button id="resetCamera">Reset camera</button><button id="fullscreen">Fullscreen</button></div>
</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
<script>
const data=__STATE__;
const host=document.getElementById('machine'), scene=new THREE.Scene();
scene.background=new THREE.Color(0x090e14); scene.fog=new THREE.Fog(0x090e14,17,38);
const camera=new THREE.PerspectiveCamera(38,1,.1,100); let yaw=.34,pitch=.28,radius=17;
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false}); renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap; renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.15; host.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xbed6e8,0x171d24,2.1));
const key=new THREE.DirectionalLight(0xffe4c0,3.2);key.position.set(-5,10,7);key.castShadow=true;key.shadow.mapSize.set(1024,1024);scene.add(key);
const rim=new THREE.PointLight(0x238bff,38,24);rim.position.set(5,5,-6);scene.add(rim);
const warm=new THREE.PointLight(0xff8b22,22,18);warm.position.set(0,2,5);scene.add(warm);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(35,22),new THREE.MeshStandardMaterial({color:0x10171d,roughness:.8,metalness:.25}));floor.rotation.x=-Math.PI/2;floor.position.y=-.08;floor.receiveShadow=true;scene.add(floor);
const grid=new THREE.GridHelper(32,32,0x293640,0x1a252d);grid.position.y=-.065;scene.add(grid);
const equipment=[];const dynamic=[];const particles=[];
const mat=(color,metalness=.5,roughness=.42,emissive=0)=>new THREE.MeshStandardMaterial({color,metalness,roughness,emissive,emissiveIntensity:1});
function box(parent,name,pos,size,material,info='Industrial equipment enclosure') {const m=new THREE.Mesh(new THREE.BoxGeometry(...size),material);m.position.set(...pos);m.castShadow=true;m.receiveShadow=true;m.userData={name,info,base:material};parent.add(m);equipment.push(m);return m}
function label(text,x,y,z,scale=2.1){const c=document.createElement('canvas');c.width=512;c.height=128;const q=c.getContext('2d');q.fillStyle='#dce6ee';q.font='700 38px Arial';q.textAlign='center';q.fillText(text,256,70);const tx=new THREE.CanvasTexture(c);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tx,transparent:true}));sp.position.set(x,y,z);sp.scale.set(scale,.52,1);scene.add(sp)}
function cabinet(name,x,w,h,d,accent,info){const g=new THREE.Group();g.position.x=x;scene.add(g);const body=mat(0x313b43,.78,.3);box(g,name,[0,h/2,0],[w,h,d],body,info);box(g,name,[0,.09,.04],[w+.12,.14,d+.12],mat(0x11171c,.85,.32));
box(g,name+' front panel',[0,h*.58,d/2+.018],[w*.78,h*.48,.045],mat(0x202a32,.68,.38));
box(g,name+' accent rail',[0,h*.9,d/2+.05],[w*.84,.055,.035],mat(accent,.45,.28,accent));
for(let i=0;i<5;i++) box(g,name+' vent',[0,h*.44-i*.12,d/2+.05],[w*.48,.022,.025],mat(0x65737d,.8,.25));
for(const sx of [-1,1]){const led=new THREE.Mesh(new THREE.SphereGeometry(.055,16,12),mat(0x3ecf78,.2,.2,0x1a9f50));led.position.set(sx*w*.29,h*.72,d/2+.08);g.add(led);dynamic.push({mesh:led,kind:'led',base:led.material});}
label(name,x,h+.45,.25,Math.max(1.55,w*1.2));return g}
cabinet('HIGH-CURRENT SOURCE',-6,2.25,3.15,1.55,0x3d91b8,'Virtual AC source cabinet and current control');
const rbank=cabinet('R BANK',-3.25,1.8,2.65,1.45,0xff9b32,'Configurable series resistance bank');
for(let i=0;i<4;i++){const coil=new THREE.Mesh(new THREE.CylinderGeometry(.10,.10,1.2,18),mat(0x9a5e2c,.78,.3,0x512607));coil.position.set(-3.75+i*.32,1.35,.78);rbank.add(coil)}
const xbank=cabinet('XL BANK',-.55,1.8,2.65,1.45,0x4e9be8,'Series inductance bank');
for(let i=0;i<3;i++){const tor=new THREE.Mesh(new THREE.TorusGeometry(.30,.07,10,32),mat(0x5d88a4,.8,.26));tor.rotation.y=Math.PI/2;tor.position.set(-.95+i*.38,1.42,.8);xbank.add(tor)}
const kg=new THREE.Group();kg.position.x=2;scene.add(kg);box(kg,'K1 contactor',[0,1.25,0],[1.15,1.75,1.08],mat(0x34414a,.75,.28), 'K1 switching contactor; state follows the virtual test event stream');
const k1=box(kg,'K1 contact block',[0,1.15,.57],[.58,.7,.12],mat(0x26333d,.5,.3));
const arm=box(kg,'K1 moving armature',[0,1.13,.67],[.13,.52,.12],mat(0xaab5bc,.82,.23));
label('K1 CONTACTOR',2,2.25,.15,2);
const mg=new THREE.Group();mg.position.x=4.5;scene.add(mg);box(mg,'MCB under test',[0,1.15,0],[1.0,1.85,.9],mat(0xd8d9d5,.35,.38),'Selected MCB under test; trip state comes from the Python test engine');
box(mg,'MCB face',[0,1.18,.48],[.76,1.38,.05],mat(0xf0eee6,.1,.5));
const toggle=box(mg,'MCB switch',[.2,1.15,.55],[.16,.55,.12],mat(0x242c31,.3,.35));label('MCB UNDER TEST',4.5,2.35,.1,2.15);
const ag=cabinet('ARC CHAMBER',7,2.0,2.85,1.65,0x728696,'Protective arc containment enclosure');
for(let i=0;i<5;i++){const plate=box(ag,'Arc splitter plate',[6.38+i*.25,1.32,.88],[.045,1.1,.3],mat(0x69757d,.75,.42));}
// Cable route is a physical-looking energized bus path. Current particles are hidden until Python reports current.
const pts=[new THREE.Vector3(-4.85,.9,.9),new THREE.Vector3(-3.95,.9,.9),new THREE.Vector3(-2.35,.9,.9),new THREE.Vector3(-1.45,.9,.9),new THREE.Vector3(1.25,.9,.7),new THREE.Vector3(3.95,.9,.58),new THREE.Vector3(5.25,.9,.45)];
const curve=new THREE.CatmullRomCurve3(pts);const wire=new THREE.Mesh(new THREE.TubeGeometry(curve,100,.035,10,false),mat(0x59636a,.72,.27));scene.add(wire);
const glow=new THREE.Mesh(new THREE.TubeGeometry(curve,100,.065,10,false),new THREE.MeshBasicMaterial({color:0xff861e,transparent:true,opacity:.0}));scene.add(glow);
for(let i=0;i<18;i++){const p=new THREE.Mesh(new THREE.SphereGeometry(.065,12,10),new THREE.MeshBasicMaterial({color:0xffa43b,transparent:true,opacity:.95}));p.visible=false;scene.add(p);particles.push(p)}
const groundRing=new THREE.Mesh(new THREE.TorusGeometry(8.5,.025,8,100),new THREE.MeshBasicMaterial({color:0x2a3a45,transparent:true,opacity:.65}));groundRing.rotation.x=Math.PI/2;groundRing.position.y=.005;scene.add(groundRing);
document.getElementById('specs').textContent=`${data.rating} A · TYPE ${data.mcb_type} · ${data.poles} · ${data.voltage} V · R ${Number(data.resistance).toFixed(2)} Ω · L ${Number(data.inductance).toFixed(4)} H`;
const statusEl=document.getElementById('status'),readout=document.getElementById('readout');
function applyEvent(e){statusEl.textContent=e.system||e.stage;statusEl.style.color=(e.system==='FAULT'||e.mcb==='NO TRIP'||e.mcb==='TRIPPED')?'#ff7474':e.contactor==='ON'?'#ffb254':'#7ee0a5';
const amps=Number(e.current||0);readout.innerHTML=`${e.stage||'SYSTEM READY'} &nbsp; | &nbsp; ${amps.toFixed(1)} A &nbsp; | &nbsp; K1 ${e.contactor||'OFF'} &nbsp; | &nbsp; MCB ${e.mcb||'READY'}${data.trip_time?` &nbsp; | &nbsp; TRIP ${(Number(data.trip_time)*1000).toFixed(1)} ms`:''}`;
const live=amps>0;glow.material.opacity=live ? 0.85 : 0;particles.forEach((p,i)=>{p.visible=live;p.userData.offset=i/particles.length});
arm.rotation.z=e.contactor==='ON'?-.3:0;arm.material.color.set(e.contactor==='ON'?0xffa33b:0xaab5bc);
toggle.rotation.z=e.mcb==='TRIPPED'?.48:e.mcb==='NO TRIP'?.2:0;toggle.material.color.set(e.mcb==='TRIPPED'||e.mcb==='NO TRIP'?0xe2544e:0x242c31);
}
let eventIndex=0;const events=Array.isArray(data.events)?data.events:[];
function playNext(){if(eventIndex>=events.length)return;const e=events[eventIndex++];applyEvent(e);if(e.duration_ms>0)setTimeout(playNext,e.duration_ms)}
if(events.length)playNext();else applyEvent(data);
const raycaster=new THREE.Raycaster(),pointer=new THREE.Vector2();let down=null,drag=false;
renderer.domElement.addEventListener('pointerdown',e=>{down={x:e.clientX,y:e.clientY};drag=false;renderer.domElement.setPointerCapture(e.pointerId)});
renderer.domElement.addEventListener('pointermove',e=>{if(!down)return;const dx=e.clientX-down.x,dy=e.clientY-down.y;if(Math.abs(dx)+Math.abs(dy)>2)drag=true;yaw-=dx*.006;pitch=Math.max(-.12,Math.min(.9,pitch+dy*.004));down={x:e.clientX,y:e.clientY}});
renderer.domElement.addEventListener('pointerup',e=>{if(!down||drag){down=null;return}const r=renderer.domElement.getBoundingClientRect();pointer.x=(e.clientX-r.left)/r.width*2-1;pointer.y=-(e.clientY-r.top)/r.height*2+1;raycaster.setFromCamera(pointer,camera);const hit=raycaster.intersectObjects(equipment,true)[0];const card=document.getElementById('inspect');if(hit){let o=hit.object;while(o&&!o.userData.name)o=o.parent;document.getElementById('inspectName').textContent=(o&&o.userData.name)||'TEST STATION';document.getElementById('inspectBody').textContent=(o&&o.userData.info)||'Machine component in the virtual short-circuit test path.';card.style.display='block';equipment.forEach(m=>m.material.emissiveIntensity=1);if(o&&o.material&&o.material.emissive)o.material.emissive.set(0x27502e)}else card.style.display='none';down=null});
renderer.domElement.addEventListener('wheel',e=>{radius=Math.max(10,Math.min(25,radius+e.deltaY*.012))},{passive:true});
function cameraUpdate(){camera.position.set(Math.sin(yaw)*Math.cos(pitch)*radius,3+Math.sin(pitch)*radius,Math.cos(yaw)*Math.cos(pitch)*radius);camera.lookAt(0,1.2,0)}
document.getElementById('resetCamera').onclick=()=>{yaw=.34;pitch=.28;radius=17};document.getElementById('fullscreen').onclick=()=>{const f=document.querySelector('.frame');if(f.requestFullscreen)f.requestFullscreen()};
function resize(){const w=host.clientWidth,h=host.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}new ResizeObserver(resize).observe(host);resize();
function animate(ms){requestAnimationFrame(animate);const t=ms*.00055;particles.forEach((p,i)=>{if(!p.visible)return;const u=(t+p.userData.offset)%1; p.position.copy(curve.getPointAt(u));p.scale.setScalar(.8+.3*Math.sin(t*10+i))});cameraUpdate();renderer.render(scene,camera)}requestAnimationFrame(animate);
</script></body></html>'''
    document = template.replace("__STATE__", safe_state)
    if hasattr(st, "iframe"):
        st.iframe(document, height=600)
    else:
        components.html(document, height=600, scrolling=False)
