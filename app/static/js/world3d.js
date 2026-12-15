import * as THREE from "three";

const data = window.ARGON_WORLD || {};
const profile = data.profile || {};
const projects = Array.isArray(data.projects) ? data.projects : [];
const services = Array.isArray(data.services) ? data.services : [];
const canvas = document.querySelector("#world-canvas");
const loader = document.querySelector("#world-loader");
const progress = document.querySelector("#loader-progress");
const percent = document.querySelector("#loader-percent");
const isMobile = matchMedia("(max-width: 760px)").matches || "ontouchstart" in window;

const scene = new THREE.Scene();
scene.background = new THREE.Color("#cbd9d0");
scene.fog = new THREE.Fog("#cbd9d0", 34, 112);
const camera = new THREE.PerspectiveCamera(48, innerWidth / innerHeight, .1, 240);
const renderer = new THREE.WebGLRenderer({canvas, antialias: !isMobile, alpha: false, powerPreference: "high-performance"});
renderer.setPixelRatio(Math.min(devicePixelRatio, isMobile ? 1.35 : 1.8));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = !isMobile;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

scene.add(new THREE.HemisphereLight("#f3f8ed", "#738b78", 2.05));
const sun = new THREE.DirectionalLight("#fff2d7", 3.1);
sun.position.set(-22, 34, 18);
sun.castShadow = !isMobile;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
scene.add(sun);

const mat = (color, roughness=.82, metalness=0) => new THREE.MeshStandardMaterial({color, roughness, metalness});
const materials = {
  grass: mat("#8fa78c"), ground: mat("#c5c9b8"), road: mat("#858f87"), concrete: mat("#d2d5c9"),
  dark: mat("#26382f"), glass: new THREE.MeshStandardMaterial({color:"#9bb8b5",roughness:.18,metalness:.25,transparent:true,opacity:.66}),
  white: mat("#e8e9df"), green: mat("#607f54"), lime: mat("#b9ed79"), wood: mat("#9c7955"),
  window: new THREE.MeshStandardMaterial({color:"#c1d9d3",roughness:.2,metalness:.25,emissive:"#5c8379",emissiveIntensity:.16})
};

function box(w,h,d,material,x,y,z,opts={}) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), material);
  mesh.position.set(x,y,z);
  mesh.castShadow = opts.castShadow !== false;
  mesh.receiveShadow = true;
  scene.add(mesh);
  return mesh;
}
function cylinder(rt,rb,h,material,x,y,z,segments=12) {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,segments),material);
  mesh.position.set(x,y,z); mesh.castShadow=true; scene.add(mesh); return mesh;
}
function labelSprite(text, color="#203328") {
  const c=document.createElement("canvas"); c.width=512;c.height=128;
  const ctx=c.getContext("2d");ctx.clearRect(0,0,512,128);
  ctx.fillStyle="rgba(238,244,234,.92)";ctx.roundRect(5,5,502,118,12);ctx.fill();
  ctx.fillStyle=color;ctx.font="700 35px Arial";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(text.toUpperCase(),256,65);
  const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;
  const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,transparent:true,depthTest:false}));
  sprite.scale.set(5.5,1.38,1);return sprite;
}

// Island, paths and landscaped campus.
const island = new THREE.Mesh(new THREE.CylinderGeometry(38,40,2.2,96),materials.grass);
island.position.y=-1.35; island.receiveShadow=true; island.castShadow=true; scene.add(island);
const ground = new THREE.Mesh(new THREE.CircleGeometry(37.8,96),materials.grass);
ground.rotation.x=-Math.PI/2;ground.position.y=-.23;ground.receiveShadow=true;scene.add(ground);
const plaza = new THREE.Mesh(new THREE.CircleGeometry(8.5,64),materials.concrete);
plaza.rotation.x=-Math.PI/2;plaza.position.set(0,-.18,0);scene.add(plaza);
const pathMat=materials.concrete;
function path(x,z,w,d,rotation=0){const m=new THREE.Mesh(new THREE.BoxGeometry(w,.08,d),pathMat);m.position.set(x,-.12,z);m.rotation.y=rotation;m.receiveShadow=true;scene.add(m)}
path(0,0,5,25);path(0,-12,26,4);path(0,12,26,4);path(-13,0,4,22);path(13,0,4,22);

// Central sculpture.
const plinth=box(2.6,.55,2.6,materials.dark,0,.12,0);
const orb=new THREE.Mesh(new THREE.IcosahedronGeometry(1.05,2),new THREE.MeshStandardMaterial({color:"#c1ed8d",roughness:.22,metalness:.28,emissive:"#537c36",emissiveIntensity:.4}));
orb.position.set(0,1.65,0);orb.castShadow=true;scene.add(orb);
const ring=new THREE.Mesh(new THREE.TorusGeometry(1.55,.035,10,80),mat("#eff7df",.25,.5));ring.rotation.x=Math.PI/2;ring.position.y=1.1;scene.add(ring);

// Trees and low landscaping.
function tree(x,z,s=1){
  cylinder(.16*s,.24*s,1.3*s,materials.wood,x,.48*s,z,8);
  const crown=new THREE.Mesh(new THREE.IcosahedronGeometry(.85*s,1),mat(["#587c59","#6d8e65","#78956d"][Math.floor(Math.random()*3)]));
  crown.position.set(x,1.55*s,z);crown.castShadow=true;scene.add(crown);
  const crown2=new THREE.Mesh(new THREE.IcosahedronGeometry(.56*s,1),mat("#8ba47b"));crown2.position.set(x+.28*s,1.9*s,z-.1*s);scene.add(crown2);
}
for(let i=0;i<34;i++){
  const a=(i/34)*Math.PI*2, r=25+Math.sin(i*8)*3;
  tree(Math.cos(a)*r,Math.sin(a)*r,.75+(i%4)*.12);
}
for(const [x,z] of [[-8,-7],[8,-7],[-8,7],[8,7],[-18,0],[18,0]]) {
  cylinder(.55,.55,.25,materials.concrete,x,-.04,z,20);
  const bush=new THREE.Mesh(new THREE.IcosahedronGeometry(.65,1),mat("#66865d"));bush.position.set(x,.52,z);bush.castShadow=true;scene.add(bush);
}

// Architecture: four destination buildings.
function building(x,z,w,d,h,title,accent="#a8d2b0"){
  box(w,h,d,materials.white,x,h/2-.15,z);
  box(w+.35,.25,d+.35,materials.dark,x,h-.1,z);
  box(w+.5,.18,d+.5,mat(accent),x,h+.08,z);
  // glass facade, horizontal windows
  for(let yy=1.15;yy<h-.25;yy+=1.25){
    box(w*.78,.72,.035,materials.window,x,yy,z+d/2+.025,{castShadow:false});
    box(w*.78,.045,.08,materials.dark,x,yy-.4,z+d/2+.05,{castShadow:false});
  }
  // entrance
  box(1.35,2.2,.12,materials.dark,x,.95,z+d/2+.1);
  box(1.05,1.9,.05,materials.glass,x,.95,z+d/2+.18,{castShadow:false});
  const sign=labelSprite(title);sign.position.set(x,h+1.3,z+d/2+.4);scene.add(sign);
  return {x,z,w,d,h};
}
const office=building(0,-17,12,8,6,"ARGON / STUDIO","#b6d0bd");
const gallery=building(-17,0,8,10,4.8,"PROJECT GALLERY","#d0c6a7");
const lab=building(17,0,8,10,4.8,"TECH LAB","#a8c8c8");

const contact=building(0,17,10,8,4.4,"CONNECT","#c5d6a9");

// Architectural detailing: layered glazing, vertical fins, canopies, steps and roof plant.
function detailBuilding(b, tone="#b8d2c2") {
  const front=b.z>0?1:-1, face=b.z+front*(b.d/2+.09);
  const trim=mat("#263b31",.48,.18), frame=mat("#dfe8df",.42,.12);
  const glass=new THREE.MeshPhysicalMaterial({color:tone,roughness:.12,metalness:.32,clearcoat:.9,clearcoatRoughness:.12,transparent:true,opacity:.82});
  // Tall mullions and floor bands make the facade read as a real building.
  for(let x=-b.w*.39;x<=b.w*.4;x+=1.25){
    box(.075,b.h-.65,.13,trim,b.x+x,b.h/2+.05,face+.06,{castShadow:false});
  }
  for(let y=1.05;y<b.h-.2;y+=1.25){
    box(b.w*.82,.085,.16,frame,b.x,y,face+.11,{castShadow:false});
  }
  // Deep entrance canopy with recessed soffit and a broad approach stair.
  box(b.w*.42,.18,1.45,trim,b.x,2.35,face+.72);
  box(b.w*.38,.055,1.28,mat("#c9d9c9",.32,.15),b.x,2.245,face+.72,{castShadow:false});
  for(let i=0;i<4;i++) box(b.w*.3-i*.22,.13,.48,mat("#aeb9ad"),b.x,1.04-i*.13,face+1.18+i*.48);
  // Corner fins and side windows.
  for(const side of [-1,1]){
    for(let y=1.05;y<b.h-.2;y+=1.25){
      box(.07,.72,b.d*.68,glass,b.x+side*(b.w/2+.035),y,b.z,{castShadow:false});
    }
    box(.16,b.h+.12,.16,trim,b.x+side*(b.w/2+.08),b.h/2,b.z);
  }
  // Roof parapet, service core, skylight and rooftop mechanical units.
  box(b.w+.22,.38,.22,trim,b.x,b.h+.22,b.z-b.d/2);
  box(.22,.38,b.d+.22,trim,b.x-b.w/2,b.h+.22,b.z);
  box(1.8,.7,1.25,mat("#aebbb0"),b.x+b.w*.27,b.h+.38,b.z-b.d*.2);
  box(2.5,.08,1.8,glass,b.x-b.w*.2,b.h+.22,b.z);
  for(let i=0;i<3;i++){
    box(.42,.55,.42,mat("#7e8c82"),b.x-b.w*.28+i*.55,b.h+.34,b.z+b.d*.18);
  }
  // Warm architectural sconces.
  for(const x of [-b.w*.34,b.w*.34]){
    const lamp= new THREE.PointLight("#f5d9a8",.42,5);
    lamp.position.set(b.x+x,2.3,face+.28);scene.add(lamp);
    const fixture= new THREE.Mesh(new THREE.BoxGeometry(.12,.32,.1),mat("#f3d8a2",.3,.2));
    fixture.position.copy(lamp.position);scene.add(fixture);
  }
}
detailBuilding(office,"#a8c5bb");
detailBuilding(gallery,"#c9c6b0");
detailBuilding(lab,"#a8cbd0");
detailBuilding(contact,"#c6d5b6");

// A distant mountain-and-city horizon gives the island a sense of place and scale.
const horizonMat=mat("#91a79b");
for(let i=0;i<26;i++){
  const a=i/26*Math.PI*2, r=61+(i%4)*2.5;
  const h=8+(i%7)*2.2, w=7+(i%3)*3;
  const peak=new THREE.Mesh(new THREE.ConeGeometry(w,h,5),horizonMat);
  peak.position.set(Math.cos(a)*r,h/2-2,Math.sin(a)*r);peak.rotation.y=a*.3;scene.add(peak);
}
const skylineMat=mat("#9aada2");
for(let i=0;i<34;i++){
  const a=i/34*Math.PI*2, r=48+(i%5)*1.8, h=2+(i%6)*1.15;
  const tower=new THREE.Mesh(new THREE.BoxGeometry(1.2+(i%3)*.5,h,1.1),skylineMat);
  tower.position.set(Math.cos(a)*r,h/2-1.8,Math.sin(a)*r);tower.rotation.y=a;scene.add(tower);
}
// Landscape terraces and a reflective outer moat.
const moat=new THREE.Mesh(new THREE.CylinderGeometry(43,45,.42,96),new THREE.MeshPhysicalMaterial({color:"#8eaaa4",roughness:.22,metalness:.28,clearcoat:1}));
moat.position.y=-1.55;scene.add(moat);
const outerRim=new THREE.Mesh(new THREE.TorusGeometry(42.8,.22,10,128),mat("#d7e0d4",.35,.25));
outerRim.rotation.x=Math.PI/2;outerRim.position.y=-1.25;scene.add(outerRim);


// Building side wings, roof details and windows.
for(const [x,z] of [[-4,-17],[4,-17],[-17,-3],[-17,3],[17,-3],[17,3],[-3,17],[3,17]]){
  box(.12,2.8,.12,materials.dark,x,1.5,z);
}
for(let i=0;i<8;i++){
  const a=i*Math.PI/4;tree(Math.cos(a)*14,Math.sin(a)*14,.55);
}

// Desk visible in the open-front studio.
box(5,.18,1.8,materials.wood,0,1.15,-15.7);
for(const x of [-2.1,2.1])box(.16,1.1,.16,materials.dark,x,.55,-15.7);
box(1.45,.9,.12,materials.dark,-.85,2,-16.1);
box(1.3,.76,.04,materials.window,-.85,2,-16.02,{castShadow:false});
box(1.45,.9,.12,materials.dark,.85,2,-16.1);
box(1.3,.76,.04,materials.window,.85,2,-16.02,{castShadow:false});
box(.7,.06,.48,materials.dark,0,1.28,-15.55);
box(.22,.85,.22,materials.dark,0,.72,-15.55);

// Avatar: stylized developer character with animated legs and arms.
const player=new THREE.Group();scene.add(player);
const bodyMat=mat("#344a3a"),skin=mat("#bd9477"),pants=mat("#26342c"),shoe=mat("#e6e8dc");
const torso=new THREE.Mesh(new THREE.CapsuleGeometry(.36,.65,4,8),bodyMat);torso.position.y=1.22;torso.castShadow=true;player.add(torso);
const head=new THREE.Mesh(new THREE.SphereGeometry(.27,16,12),skin);head.position.y=1.93;head.castShadow=true;player.add(head);
const hair=new THREE.Mesh(new THREE.SphereGeometry(.28,12,8,0,Math.PI*2,0,Math.PI*.55),mat("#222b25"));hair.position.y=2.06;player.add(hair);
const legs=[];
for(const x of [-.16,.16]){
  const leg=new THREE.Mesh(new THREE.CapsuleGeometry(.115,.48,3,6),pants);leg.position.set(x,.48,0);leg.castShadow=true;player.add(leg);legs.push(leg);
  const foot=new THREE.Mesh(new THREE.BoxGeometry(.22,.12,.38),shoe);foot.position.set(x,.13,-.08);player.add(foot);
}
const arms=[];
for(const x of [-.43,.43]){
  const arm=new THREE.Mesh(new THREE.CapsuleGeometry(.09,.48,3,6),skin);arm.position.set(x,1.25,0);arm.rotation.z=x<0?-.12:.12;player.add(arm);arms.push(arm);
}
player.position.set(0,0,6);

// Location trigger zones.
const zones=[
  {id:"welcome",name:"WELCOME PLAZA",x:0,z:4,r:5},
  {id:"office",name:"MY OFFICE",x:0,z:-12,r:6},
  {id:"projects",name:"PROJECT GALLERY",x:-13,z:0,r:6},
  {id:"lab",name:"TECH LAB",x:13,z:0,r:6},
  {id:"contact",name:"CONTACT CENTER",x:0,z:13,r:6}
];
const zoneMeshes=[];
zones.forEach((z,i)=>{
  const ringMesh=new THREE.Mesh(new THREE.TorusGeometry(2.25,.045,8,48),new THREE.MeshBasicMaterial({color:i===0?"#a5d66e":"#d7e9bd",transparent:true,opacity:.8}));
  ringMesh.rotation.x=Math.PI/2;ringMesh.position.set(z.x,.08,z.z);scene.add(ringMesh);zoneMeshes.push(ringMesh);
  const marker=new THREE.Mesh(new THREE.CylinderGeometry(.12,.12,.8,12),new THREE.MeshBasicMaterial({color:"#b8e87c"}));
  marker.position.set(z.x,1.0,z.z);scene.add(marker);
});

// Simple path lights.
for(let i=0;i<12;i++){
  const side=i%2?1:-1,z=-10+Math.floor(i/2)*3.7;
  cylinder(.07,.07,.8,materials.white,side*3,.25,z,8);
  const light=new THREE.PointLight("#d8edb5",.35,4);light.position.set(side*3,.8,z);scene.add(light);
}

const keys=new Set();
let yaw=0, pitch=.22, dragging=false, lastX=0,lastY=0;
let joystick={x:0,y:0,active:false};
let activeZone=null, entered=false, lastTime=performance.now();
const clock=new THREE.Clock();
const cameraOffset=new THREE.Vector3(0,4.4,8.5);
const desiredCamera=new THREE.Vector3();
const lookTarget=new THREE.Vector3();
let moveSpeed=7.2;

function setProgress(n){const v=Math.min(100,n);progress.style.width=v+"%";percent.textContent=String(Math.round(v)).padStart(2,"0")+"%";}
setProgress(18);
setTimeout(()=>setProgress(46),100);
setTimeout(()=>setProgress(72),220);
setTimeout(()=>{setProgress(100);setTimeout(()=>loader.classList.add("done"),250)},500);

function resize(){
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(devicePixelRatio,isMobile?1.35:1.8));renderer.setSize(innerWidth,innerHeight);
}
addEventListener("resize",resize);
addEventListener("keydown",e=>{
  if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," "].includes(e.key))e.preventDefault();
  keys.add(e.key.toLowerCase());
  if(e.key.toLowerCase()==="e")interact();
});
addEventListener("keyup",e=>keys.delete(e.key.toLowerCase()));
canvas.addEventListener("pointerdown",e=>{dragging=true;lastX=e.clientX;lastY=e.clientY;canvas.setPointerCapture?.(e.pointerId)});
canvas.addEventListener("pointermove",e=>{
  if(!dragging||e.pointerType==="touch")return;
  const dx=e.clientX-lastX,dy=e.clientY-lastY;lastX=e.clientX;lastY=e.clientY;
  yaw-=dx*.0045;pitch=THREE.MathUtils.clamp(pitch+dy*.002,-.05,.62);
});
canvas.addEventListener("pointerup",()=>dragging=false);
canvas.addEventListener("pointercancel",()=>dragging=false);

const base=document.querySelector("#joystick-base"),knob=document.querySelector("#joystick-knob");
if(base){
  base.addEventListener("pointerdown",e=>{joystick.active=true;base.setPointerCapture(e.pointerId);updateJoystick(e)});
  base.addEventListener("pointermove",e=>{if(joystick.active)updateJoystick(e)});
  const end=()=>{joystick.active=false;joystick.x=0;joystick.y=0;knob.style.transform="translate(0,0)"};
  base.addEventListener("pointerup",end);base.addEventListener("pointercancel",end);
}
function updateJoystick(e){
  const r=base.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
  let dx=e.clientX-cx,dy=e.clientY-cy;const max=34,len=Math.hypot(dx,dy);
  if(len>max){dx=dx/len*max;dy=dy/len*max}
  joystick.x=dx/max;joystick.y=dy/max;knob.style.transform=`translate(${dx}px,${dy}px)`;
}

const infoOverlay=document.querySelector("#info-overlay");
const infoTitle=document.querySelector("#info-title"),infoKicker=document.querySelector("#info-kicker"),infoContent=document.querySelector("#info-content");
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function showPanel(id){
  let title="",kicker="EXPLORE",body="";
  if(id==="welcome"){
    title="Welcome to my world";kicker="01 / THE INTRODUCTION";
    body=`<p>I'm <strong>${esc(profile.name||"Argon Bhujel")}</strong> — ${esc(profile.roles||"Full-Stack Developer")}.</p><p>${esc(profile.intro||"Building digital products that actually work.")}</p><p>Explore the campus to discover the work, tools and ideas behind my digital journey.</p>`;
  }else if(id==="office"){
    title="A place to build";kicker="02 / MY WORKSPACE";
    body=`<p>This is my digital workspace — where ideas turn into interfaces, systems and useful products.</p><p>${esc(profile.about||"I enjoy building thoughtful web experiences and practical software for real-world problems.").replace(/\n/g,"</p><p>")}</p><p><strong>Based in:</strong> ${esc(profile.location||"Nepal")}<br><strong>Status:</strong> ${esc(profile.availability||"Open to opportunities")}</p><a class="info-cta" href="/about">Full profile ↗</a>`;
  }else if(id==="projects"){
    title="Selected projects";kicker="03 / THINGS I'VE BUILT";
    body=projects.length?`<div class="info-grid">${projects.map(p=>`<article class="info-project"><h3>${esc(p.title)}</h3><p>${esc(p.description||"A digital product built with care.")}</p><div class="project-meta">${esc(p.category||"DEVELOPMENT")} · ${esc(p.technologies||"")}</div><div class="project-actions">${p.live_url?`<a href="${esc(p.live_url)}" target="_blank" rel="noopener">Live ↗</a>`:""}${p.github_url?`<a href="${esc(p.github_url)}" target="_blank" rel="noopener">Code ↗</a>`:""}</div></article>`).join("")}</div>`:`<p>Project information is being prepared.</p><a class="info-cta" href="/projects">View projects ↗</a>`;
  }else if(id==="lab"){
    title="Technology lab";kicker="04 / TOOLS & SERVICES";
    const skills=["Python","Flask","JavaScript","Three.js","PostgreSQL","React","HTML & CSS","UI/UX"];
    body=`<p>I use technology as a tool to solve practical problems and create useful digital experiences.</p><div class="info-grid">${skills.map(s=>`<div class="info-project"><h3>${s}</h3><div class="project-meta">TOOLKIT / DEVELOPMENT</div></div>`).join("")}</div>${services.length?`<p style="margin-top:22px"><strong>What I do</strong></p><p>${services.map(s=>esc(s.title)).join(" · ")}</p>`:""}`;
  }else{
    title="Let's connect";kicker="05 / START A CONVERSATION";
    body=`<p>Have an idea, a project or an interesting problem to solve? I'd be glad to hear from you.</p><p><strong>${esc(profile.email||"hello@argan.com.np")}</strong></p><a class="info-cta" href="mailto:${esc(profile.email||"hello@argan.com.np")}">Email me ↗</a><a class="info-cta secondary" href="/contact">Contact form ↗</a><a class="info-cta secondary" href="${esc(profile.github||"https://github.com/argonbhujel1")}" target="_blank" rel="noopener">GitHub ↗</a>`;
  }
  infoTitle.textContent=title;infoKicker.textContent=kicker;infoContent.innerHTML=body;
  infoOverlay.classList.add("open");infoOverlay.setAttribute("aria-hidden","false");
}
function closePanel(){infoOverlay.classList.remove("open");infoOverlay.setAttribute("aria-hidden","true")}
document.querySelector("#info-close").addEventListener("click",closePanel);
document.querySelector("#info-backdrop").addEventListener("click",closePanel);
addEventListener("keydown",e=>{if(e.key==="Escape")closePanel()});

function nearestZone(){
  let nearest=null,dist=Infinity;
  for(const z of zones){const d=Math.hypot(player.position.x-z.x,player.position.z-z.z);if(d<dist){dist=d;nearest=z}}
  return dist<nearest.r?nearest:null;
}
function interact(){const z=activeZone||nearestZone();if(z)showPanel(z.id)}
document.querySelector("#enter-world").addEventListener("click",()=>{
  entered=true;document.querySelector("#intro-panel").classList.add("hidden");
  showPanel("welcome");
});
document.querySelector("#world-menu").addEventListener("click",()=>document.querySelector("#controls-card").classList.toggle("open"));
document.querySelector("#sound-toggle").addEventListener("click",()=>{yaw=0;pitch=.22;player.position.set(0,0,6);});
document.querySelector("#help-toggle").addEventListener("click",()=>document.querySelector("#controls-card").classList.toggle("open"));
document.querySelector("#close-help").addEventListener("click",()=>document.querySelector("#controls-card").classList.remove("open"));
document.querySelectorAll(".rail-item").forEach(btn=>btn.addEventListener("click",()=>{
  const z=zones.find(v=>v.id===btn.dataset.target);if(!z)return;
  player.position.set(z.x,0,z.z+(z.id==="contact"?-4:4));
  entered=true;document.querySelector("#intro-panel").classList.add("hidden");showPanel(z.id);
}));
document.querySelector("#mobile-interact").addEventListener("click",interact);

function update(dt){
  const forward=(keys.has("w")||keys.has("arrowup")?1:0)-(keys.has("s")||keys.has("arrowdown")?1:0)-joystick.y;
  const sideways=(keys.has("d")||keys.has("arrowright")?1:0)-(keys.has("a")||keys.has("arrowleft")?1:0)+joystick.x;
  const moving=Math.abs(forward)+Math.abs(sideways)>.08;
  if(moving&&entered&&!infoOverlay.classList.contains("open")){
    const sin=Math.sin(yaw),cos=Math.cos(yaw);
    const dx=(sideways*cos+forward*sin)*moveSpeed*dt;
    const dz=(forward*cos-sideways*sin)*moveSpeed*dt;
    player.position.x=THREE.MathUtils.clamp(player.position.x+dx,-32,32);
    player.position.z=THREE.MathUtils.clamp(player.position.z+dz,-32,32);
    // Building collision boundaries.
    const blockers=[{x:0,z:-17,w:6.4,d:4.4},{x:-17,z:0,w:4.4,d:5.4},{x:17,z:0,w:4.4,d:5.4},{x:0,z:17,w:5.4,d:4.4}];
    for(const b of blockers){
      if(Math.abs(player.position.x-b.x)<b.w && Math.abs(player.position.z-b.z)<b.d){
        player.position.x-=dx;player.position.z-=dz;break;
      }
    }
    player.rotation.y=Math.atan2(dx,dz);
  }
  const walk=moving&&entered?Math.sin(performance.now()*.012)*.38:0;
  legs[0].rotation.x=walk;legs[1].rotation.x=-walk;
  arms[0].rotation.x=-walk*.6;arms[1].rotation.x=walk*.6;
  const z=nearestZone();
  activeZone=z;
  const hint=document.querySelector("#interaction-hint");
  hint.classList.toggle("visible",!!z&&entered&&!infoOverlay.classList.contains("open"));
  document.querySelector("#location-name").textContent=z?z.name:"EXPLORING CAMPUS";
  document.querySelector("#world-coords").textContent=`X ${player.position.x.toFixed(1).padStart(5,"0")} · Z ${player.position.z.toFixed(1).padStart(5,"0")}`;
  document.querySelectorAll(".rail-item").forEach(b=>b.classList.toggle("active",z?.id===b.dataset.target));
  document.querySelector("#mobile-interact").style.opacity=z&&entered?"1":".5";
  zoneMeshes.forEach((m,i)=>{m.rotation.z+=dt*.28;m.material.opacity=.48+Math.sin(performance.now()*.002+i)*.22});
  orb.rotation.y+=dt*.3;orb.rotation.x+=dt*.1;ring.rotation.z-=dt*.12;
}

function render(){
  requestAnimationFrame(render);
  const dt=Math.min(clock.getDelta(),.04);
  update(dt);
  const sin=Math.sin(yaw),cos=Math.cos(yaw);
  const distance=isMobile?10.5:9.5;
  desiredCamera.set(player.position.x-sin*distance,player.position.y+4.3+pitch*4,player.position.z-cos*distance);
  camera.position.lerp(desiredCamera,1-Math.pow(.001,dt));
  lookTarget.set(player.position.x,player.position.y+1.15,player.position.z);
  camera.lookAt(lookTarget);
  renderer.render(scene,camera);
}
camera.position.set(0,6,16);camera.lookAt(0,1,0);
render();
