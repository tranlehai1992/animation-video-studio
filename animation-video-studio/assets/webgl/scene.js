import * as THREE from './node_modules/three/build/three.module.js';
const W=720,H=1280,PI=Math.PI,TAU=2*PI;
const timeline=await fetch('timeline.json').then(r=>r.json());
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false});
renderer.setSize(W,H,false);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;
document.body.prepend(renderer.domElement);
const canvas=document.querySelector('#ui'), ctx=canvas.getContext('2d');await document.fonts.load('700 32px Inter');
let rng=20261231;function rand(){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296}
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), lerp=(a,b,t)=>a+(b-a)*t, ease=t=>{t=clamp(t);return t*t*(3-2*t)};
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const C={ink:0x223945,teal:0x157d79,teal2:0x30b4aa,skin:0xffd4ae,skin2:0xffbe9b,hat:0xe9b450,hat2:0xfbd785,scarf:0xda594c,navy:0x33485e,pants:0x28435b,white:0xfff8e8,wood:0xb47c4c,blue:0x6db8e3,cream:0xffdda1};
const sphereGeo=new THREE.SphereGeometry(1,20,14), boxGeo=new THREE.BoxGeometry(1,1,1), cylGeo=new THREE.CylinderGeometry(1,1,1,16), capsuleGeo=new THREE.CapsuleGeometry(.5,1,5,12);
const mats=new Map();
function mat(col,rough=.9){let k=col+':'+rough;if(!mats.has(k))mats.set(k,new THREE.MeshStandardMaterial({color:col,roughness:rough,metalness:0}));return mats.get(k)}
function group(p,x=0,y=0,z=0){let o=new THREE.Group();o.position.set(x,y,z);p.add(o);return o}
function mesh(p,g,col,x,y,z,sx=1,sy=1,sz=1,shadow=true){let o=new THREE.Mesh(g,col?.isMaterial?col:mat(col));o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=shadow;o.receiveShadow=shadow;p.add(o);return o}
function box(p,x,y,z,w,h,d,c,sh=true){return mesh(p,boxGeo,c,x,y,z,w,h,d,sh)}
function ball(p,x,y,z,w,h,d,c,sh=true){return mesh(p,sphereGeo,c,x,y,z,w,h,d,sh)}
function cyl(p,x,y,z,r,h,c,sh=true){return mesh(p,cylGeo,c,x,y,z,r,h,r,sh)}
const outlineMat=new THREE.MeshBasicMaterial({color:C.ink,side:THREE.BackSide});
function outlineBall(p,x,y,z,w,h,d,c){let g=group(p,x,y,z);ball(g,0,0,0,w*1.045,h*1.045,d*1.035,outlineMat,false);ball(g,0,0,0,w,h,d,c);return g}
function segment(p,r,c){let o=mesh(p,cylGeo,c,0,0,0,r,1,r);return o}
function placeSegment(o,a,b,r){const d=new THREE.Vector3().subVectors(b,a);o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.clone().normalize());o.scale.set(r,d.length(),r)}
function line(p,a,b,r,c){let o=segment(p,r,c);placeSegment(o,a,b,r);return o}
function labelTexture(text,bg='#153c4a',fg='#fff5df',size=42,w=512,h=128){let c=document.createElement('canvas');c.width=w;c.height=h;let q=c.getContext('2d');q.fillStyle=bg;q.roundRect(2,2,w-4,h-4,16);q.fill();q.fillStyle=fg;q.font='700 '+size+'px Inter';q.textAlign='center';q.textBaseline='middle';q.fillText(text,w/2,h/2+1);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
function sign(p,text,x,y,z,w,h,bg,fg){let m=new THREE.MeshBasicMaterial({map:labelTexture(text,bg,fg),transparent:true});return mesh(p,new THREE.PlaneGeometry(1,1),m,x,y,z,w,h,1,false)}
function instBoxes(p,positions,col){let m=new THREE.InstancedMesh(boxGeo,mat(col),positions.length),o=new THREE.Object3D();positions.forEach((v,i)=>{o.position.set(...v.slice(0,3));o.scale.set(...v.slice(3,6));o.rotation.set(0,v[6]||0,0);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.receiveShadow=true;m.castShadow=false;p.add(m);return m}
function sceneBase(bg,fog=false){let s=new THREE.Scene();s.background=new THREE.Color(bg);if(fog)s.fog=new THREE.Fog(bg,12,27);let hemi=new THREE.HemisphereLight(0xeaf5ff,0x766552,1.8);s.add(hemi);let sun=new THREE.DirectionalLight(0xffe0b6,2.6);sun.position.set(-4,8,7);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:0.5,far:30});sun.shadow.bias=-.0004;sun.shadow.normalBias=.025;sun.target.position.set(0,0,0);s.add(sun,sun.target);return s}
const cam=new THREE.PerspectiveCamera(40,W/H,.05,80);
function camera(x,y,z,tx,ty,tz,fov=40){cam.fov=fov;cam.position.set(x,y,z);cam.lookAt(tx,ty,tz);cam.updateProjectionMatrix()}
function buildActor(p){const root=group(p);const hips=group(root,0,.81,0);
outlineBall(hips,0,.35,0,.52,.52,.30,C.teal);
ball(hips,0,.37,.270,.42,.39,.045,C.teal2,false);
box(hips,0,.39,.316,.036,.75,.025,0xf6ca76,false);const zipper=box(hips,0,.18,.34,.075,.12,.05,0xf6ca76,false);
for(let x of [-.26,.26]){box(hips,x,.24,.29,.24,.17,.04,C.teal,false);box(hips,x,.30,.325,.23,.034,.04,0x0e6663,false)}
const head=group(root,0,1.97,0);outlineBall(head,0,0,0,.49,.51,.30,C.skin);ball(head,-.41,-.06,.02,.10,.14,.10,C.skin2);ball(head,.41,-.06,.02,.10,.14,.10,C.skin2);
ball(head,0,.35,-.015,.52,.25,.32,C.hat);ball(head,0,.20,.03,.54,.12,.34,C.hat2);
for(let i=0;i<9;i++){let xx=(i-4)*.108;box(head,xx,.22,.306,.026,.12,.02,0xd09531,false)}
ball(head,0,.59,0,.115,.117,.115,C.hat2);
const eyes=[],pupils=[],brows=[];
for(let x of [-.17,.17]){
 let e=group(head,x,.035,.278);ball(e,0,0,.02,.128,.164,.045,C.ink,false);ball(e,0,0,.047,.103,.138,.035,C.white,false);let iris=ball(e,.008,-.005,.078,.064,.095,.026,0x337b94,false);let pupil=ball(e,.013,-.005,.101,.033,.068,.015,C.ink,false);ball(e,-.012,.043,.122,.018,.022,.01,0xffffff,false);eyes.push(e);pupils.push(pupil)
 let b=ball(head,x,.236,.27,.117,.027,.035,C.ink,false);brows.push(b);
 ball(head,x*1.67,-.13,.26,.079,.04,.045,0xf39892,false)
}
const mouth=ball(head,0,-.205,.279,.083,.045,.035,C.ink,false);
const lip=ball(head,0,-.24,.297,.05,.017,.014,0xf39d85,false);
const scarf=group(root,0,1.52,0);ball(scarf,0,0,0,.43,.125,.35,C.scarf);
const ends=[box(scarf,.12,-.29,.32,.15,.56,.055,C.scarf),box(scarf,.11,-.565,.32,.15,.12,.045,0xf29367)];
const arms=[],legs=[];
for(let side of [-1,1]){
 let a={up:segment(root,.114,C.teal),lo:segment(root,.10,C.teal2),el:ball(root,0,0,0,.12,.12,.12,C.teal),hand:ball(root,0,0,0,.13,.13,.105,C.navy),thumb:ball(root,0,0,0,.075,.09,.065,C.navy),side};arms.push(a);
 let l={up:segment(root,.12,C.pants),lo:segment(root,.115,C.navy),shoe:ball(root,0,0,0,.19,.115,.26,C.ink),side};legs.push(l)
}
function pose({walk=0,cold=0,reach=0,point=0,zip=0,smile=0,t=0,look=0,hold=null}={}){
 let shiver=cold*Math.sin(t*28)*.025;
 root.rotation.z=shiver;root.rotation.y=look;root.position.y=Math.abs(Math.sin(walk*TAU))*0.045*(walk?1:0);
 head.rotation.z=.07*Math.sin(t*2)+cold*.06;head.rotation.y=.1*Math.sin(t*1.2);
 const blink=(Math.sin(t*1.9+1.7)>.994)? .08:1;
 eyes.forEach((e,i)=>e.scale.y=blink*(smile?.82:1-cold*.15));
 brows[0].rotation.z=(cold?.20:-.07)+.05*Math.sin(t*3);brows[1].rotation.z=-brows[0].rotation.z;
 mouth.scale.set(.07+smile*.04,.030+(cold?.045:0)+.016*(Math.sin(t*12)*.5+.5),.033);lip.visible=smile>.3;
 ends[0].rotation.z=-cold*(.9+.25*Math.sin(t*11))-.05;ends[1].rotation.z=ends[0].rotation.z;
 ends[0].position.set(.12+cold*.18,-.29+cold*.11,.32);ends[1].position.set(.11+cold*.45,-.565+cold*.32,.32);
 for(let a of arms){let s=a.side;let shoulder=V(s*.43,1.43,.025),elbow=V(s*(.53-cold*.08),1.02+cold*.25,.07),hand=V(s*.57,.75+cold*.60,.16);
 if(walk&&!cold){elbow.z=.18+s*Math.sin(walk*TAU)*.22;hand.z=.18+s*Math.sin(walk*TAU)*.38;hand.y=.84}
 if(cold){elbow.set(s*.50,1.18,.22);hand.set(s*.16,1.43,.48)}
 if(s===1 && reach){elbow.set(.54,1.32,.29);hand.set(.62+reach*.32,1.22+reach*.12,.46)}
 if(s===1 && point){elbow.set(.63,1.35,.05);hand.set(.74,1.65+point*.10,.09)}
 if(zip){elbow.set(s*.33,1.21,.29);hand.set(s*.07,1.01+zip*.45,.42)}
 if(zip)zipper.position.y=.18+zip*.54;else zipper.position.y=.18;
 if(hold&&s===1){hand.copy(hold);elbow.copy(shoulder).lerp(hand,.52);elbow.z+=.18;elbow.y-=.18}
 placeSegment(a.up,shoulder,elbow,.112);placeSegment(a.lo,elbow,hand,.10);a.el.position.copy(elbow);a.hand.position.copy(hand);a.thumb.position.copy(hand).add(V(-s*.075,.045,.055));
 }
 for(let l of legs){let s=l.side,z=walk?Math.sin(walk*TAU+s*PI/2)*.28:0;let a=V(s*.19,.86,0),k=V(s*.20,.43,z*.60),foot=V(s*.22,.12+Math.max(0,z)*.22,z);placeSegment(l.up,a,k,.12);placeSegment(l.lo,k,foot,.10);l.shoe.position.copy(foot).add(V(0,0,.10))}
}
pose();return {root,pose,head,scarf}}
function tree(p,x,z,c){let g=group(p,x,0,z);cyl(g,0,.9,0,.14,1.8,0x7d5238);const leaves=[];for(let i=0;i<7;i++){let a=i*2.399;leaves.push(ball(g,Math.cos(a)*.42,1.9+(i%3)*.27,Math.sin(a)*.36,.52,.49,.48,c,false))}return leaves}
function house(p,x,z,w,h,c,roof){let g=group(p,x,0,z);box(g,0,h/2,0,w,h,1.50,c);box(g,0,h+.1,0,w+.2,.2,1.67,roof);box(g,0,.12,.79,w+.08,.24,.05,0xb6a894,false);
 for(let k=0;k<2;k++){let y=1.3+k*1.25;if(y+.5>h)continue;for(let j of [-1,1]){let a=j*w*.24;box(g,a,y,.77,.58,.73,.08,0xfaf1d6,false);box(g,a,y,.83,.47,.62,.06,0x31677d,false);box(g,a,y,.88,.035,.62,.03,0xe9e5d0,false);box(g,a,y,.88,.47,.035,.03,0xe9e5d0,false)}}
 box(g,0,.78,.84,.69,1.45,.10,0x395a62);box(g,0,.78,.91,.55,1.28,.03,0x704c3e,false);
 if(w>2){let a=group(g,0,1.66,.9);box(a,0,.08,.1,w*.85,.12,.55,roof);for(let j=0;j<Math.floor(w*4);j++){let u=-w*.425+(j+.5)*w*.85/Math.floor(w*4);box(a,u,0,.4,w*.85/Math.floor(w*4)*.97,.22,.06,j%2?0xffe6b3:roof,false)}}
 return g
}
function arrow(p,x,y,z,c=0xaee9ff,scale=1){let g=group(p,x,y,z);let shaft=cyl(g,0,0,0,.025*scale,.65*scale,c,false);shaft.rotation.z=PI/2;let cone=mesh(g,new THREE.ConeGeometry(.10*scale,.24*scale,10),c,-.43*scale,0,0,1,1,1,false);cone.rotation.z=PI/2;return g}
function makeOutdoor(){
 const s=sceneBase(0x9fc6de,true);box(s,0,-.13,0,30,.25,30,0x969fa1);let arr=[[],[],[]];
 for(let i=-13;i<14;i++)for(let j=-13;j<8;j++){let x=i*.62+(j%2)*.31,z=j*.72;arr[Math.floor(rand()*3)].push([x,.01,z,.60,.026,.70])}
 [0xb8bcc0,0xc4c3b5,0xa5afb0].forEach((c,i)=>instBoxes(s,arr[i],c))
 for(let i=0;i<8;i++){let x=(i-3.5)*2.48;let h=3.1+(i%3)*.48;let g=house(s,x,-5.6-(i%2)*.25,2.43,h,[0xe3b07a,0x83b5ae,0xe1c385,0xa9b8d4,0xd99980,0x97b7a3,0xe9c38f,0xb6b3cb][i],[0x9b5d46,0x43726e,0xc97755][i%3]);if(i===3)sign(g,'TRÀ ẤM',0,1.95,.95,1.5,.32,'#315b56','#fff0cb')}
 
for(let x of [-3.1,0,3.1,6]){line(s,V(x-1.5,3.55,-4.0),V(x+1.5,3.45,-4.0),.016,0x435c63);for(let k=0;k<4;k++){let xx=x-1.2+.8*k;let col=[0xe8904f,0xe8c16b,0x68a8a1,0xce735d][k];ball(s,xx,3.39,-4.0,.12,.17,.12,col,false);cyl(s,xx,3.56,-4,.05,.10,0x545e62,false);cyl(s,xx,3.22,-4,.035,.11,0xca9a52,false)}}
for(let i=0;i<7;i++){let x=(i-3)*3.2;for(let j=0;j<3;j++)ball(s,x+j*.45,6.1+(i%2)*.3,-10.2,.65,.26,.32,0xe6eff1,false)}
const treeLeaves=[...tree(s,-3.6,-2.5,0x4e8574),...tree(s,3.2,-2.8,0x678e73),...tree(s,5.2,-4,0x75a17a)];
 // Standing screen in the middle. Wooden lattice / blue panels, full depth.
 let screen=group(s,-.45,0,-.05);screen.rotation.y=.25;
 for(let x of [-.66,.66]){box(screen,x,1.15,0,.13,2.27,.22,0x78533b);box(screen,x,.12,0,.33,.2,.5,0x886347)}
 box(screen,0,1.72,0,1.27,1.02,.10,0x8fb7bf);for(let i=0;i<6;i++)box(screen,-.54+i*.216,.62,0,.20,1.13,.12,i%2?0x9e714a:0xb88858);
 box(screen,0,1.66,.06,1.34,.10,.12,0x78533b);box(screen,0,2.26,0,1.47,.14,.22,0x78533b);box(screen,0,.10,0,1.48,.15,.21,0x78533b);
 sign(screen,'CHẮN GIÓ',0,1.80,.075,.98,.25,'#254e58','#fff1d4');sign(screen,'10°C',0,2.13,.077,.65,.20,'#eff2d7','#26434b');
 let bench=group(s,-2.05,0,-.25);box(bench,0,.45,0,1.6,.11,.47,0xb48152);box(bench,0,.88,-.19,1.61,.34,.12,0xa17043);for(let x of [-.66,.66])box(bench,x,.25,0,.12,.5,.35,0x42565b);
 let post=group(s,2.7,0,-.4);cyl(post,0,1.5,0,.085,3.0,0x405865);box(post,0,2.1,.06,.70,.95,.13,0x283e4c);box(post,0,2.1,.14,.61,.86,.04,0xf9e5c3,false);sign(post,'10°C',0,2.18,.18,.53,.42,'#254953','#fff5c7');cyl(post,0,2.99,0,.19,.06,0x526772);ball(post,0,3.10,0,.15,.19,.15,0xffe7a6,false);
 // Small plant crates and street lamps.
 for(let x of [-3.0,3.8]){box(s,x,.18,-1.3,.72,.37,.58,0xa8754b);for(let j=0;j<4;j++){let a=x-.24+j*.15;ball(s,a,.48,-1.3,.19,.34,.17,[0x586f4c,0x8c9a5a][j%2],false)}}
 const winds=[];for(let i=0;i<12;i++){let a=arrow(s,0,0,0,i%2?0xabe5f4:0xe3f7ff,.72);a.visible=false;winds.push(a)}
 const fallLeaves=[];for(let i=0;i<9;i++){let a=ball(s,0,.12,0,.11,.018,.055,[0xd49a4e,0xc57d43,0xe3b466][i%3],false);fallLeaves.push(a)}
 const actor=buildActor(s);
 return {s,screen,actor,winds,fallLeaves,treeLeaves}
}
function makeMacro(){
 let s=sceneBase(0xb4d9e5);box(s,0,-.10,0,10,.20,10,0xd5e6e7);let g=group(s,0,.20,0);
 box(g,0,.21,0,3.7,.43,1.72,0xf0a76e);box(g,0,.51,0,3.7,.19,1.72,0xf9c58b);box(g,0,.65,0,3.7,.10,1.72,0xffd6a7);
 for(let i=0;i<8;i++){let x=-1.62+i*.46;line(g,V(x,.06,.88),V(x+.22,.32,.88),.025,0xd87655);ball(g,x,.31,.88,.07,.045,.025,0xe69076,false)}
 const dots=[];for(let i=0;i<48;i++){let x=-1.65+(i%12)*.3,z=-.65+(Math.floor(i/12)%4)*.42;let o=ball(g,x,1.02,z,.085,.085,.085,0xffc266,false);dots.push(o);o.material=new THREE.MeshStandardMaterial({color:0xffb559,roughness:1})}
 const cold=[];for(let i=0;i<36;i++){let o=ball(g,0,0,0,.07,.07,.07,0x87c4ed,false);cold.push(o)}
 const up=[];for(let i=0;i<8;i++){const a=arrow(g,-1.5+i*.42,1.3,.96,0xe7914f,.65);a.rotation.z=-PI/2;up.push(a)}
 const flow=[];for(let i=0;i<8;i++)flow.push(arrow(g,0,0,0,0x3285b3,.75));
 sign(g,'DA',0,.36,.90,1.0,.30,'#ab5939','#fff7de');
 return {s,g,dots,cold,up,flow}
}
function bottle(p,x,z){let g=group(p,x,1.08,z);let body=mesh(g,new THREE.CylinderGeometry(.25,.28,.83,24),new THREE.MeshStandardMaterial({color:0xf7aa56,roughness:.50}),0,.43,0,1,1,1);ball(g,0,.85,0,.246,.15,.246,0xfad18a);cyl(g,0,.99,0,.145,.21,0xf3ba6c);cyl(g,0,1.13,0,.18,.12,0x426670);
 const stripe=box(g,0,.42,.283,.26,.64,.03,0xfff5df,false);box(g,0,.43,.306,.14,.48,.035,0x9ab9bc,false);
 const gauge=box(g,0,.24,.327,.095,.12,.035,0xd65f48,false);
 return {g,body,gauge,fill:1}}
function makeLab(){let s=sceneBase(0xc2d9d9);box(s,0,-.12,0,14,.24,14,0xd7c2a0);box(s,0,2.7,-3.0,14,5.4,.24,0x9ab8b3);box(s,-3.9,2.7,0,.22,5.4,6,0xd5c5a9);
 for(let j=0;j<11;j++)box(s,-3.6+j*.68,.16,-2.82,.65,.31,.04,0xe0ceb3,false);
 box(s,0,3.05,-2.83,3.2,2.0,.12,0x335e69);box(s,0,3.05,-2.73,2.95,1.77,.06,0xc8e6ed,false);for(let x of [-.49,.49])box(s,x,3.05,-2.67,.08,1.78,.09,0x507985,false);box(s,0,3.05,-2.67,2.96,.08,.07,0x507985,false);
 box(s,-2.35,2.0,-2.65,1.7,.13,.40,0x9b6844);for(let i=0;i<5;i++)box(s,-2.93+i*.28,2.32,-2.59,.21,.54,.28,[0xaf6554,0xd2ad63,0x69978a,0x5888a2][i%4],false);
 box(s,0,1.00,0,4.0,.16,1.75,0xb57f4d);box(s,0,.88,0,3.92,.12,1.65,0x815b40);for(let x of [-1.73,1.73])for(let z of [-.66,.66])box(s,x,.46,z,.15,.92,.15,0x5d5147);
 const a=bottle(s,-.79,.15),b=bottle(s,.67,.15);
 // Divider physically prevents airflow reaching bottle A.
 box(s,-.03,1.51,-.05,.06,.87,1.12,0xd4ba8b);box(s,-.03,1.10,-.05,.17,.08,1.16,0x927755);
 const fan=group(s,1.68,1.08,.0);fan.rotation.y=-.72;
 ball(fan,0,.06,0,.36,.07,.25,0x335a67);cyl(fan,0,.40,0,.065,.66,0x527c8a);let head=group(fan,0,.86,0);let ring=mesh(head,new THREE.TorusGeometry(.39,.045,10,36),0x496975,0,0,0,1,1,1);let ring2=mesh(head,new THREE.TorusGeometry(.34,.016,6,30),0x9aabb0,0,0,.045,1,1,1,false);
 for(let i=0;i<12;i++){let q=i*TAU/12;line(head,V(0,0,.055),V(Math.cos(q)*.34,Math.sin(q)*.34,.055),.011,0x68828a)}
 const blade=group(head,0,0,.005);for(let i=0;i<3;i++){let g=group(blade);g.rotation.z=i*TAU/3;let l=ball(g,0,.19,0,.09,.18,.023,0x2fa4a8,false);l.rotation.z=-.42}ball(head,0,0,.09,.075,.075,.065,0x355663,false);
 const arrows=[];for(let i=0;i<7;i++)arrows.push(arrow(s,0,0,0,0xbdeaf6,.42));
 let actor=buildActor(s);actor.root.position.set(-2.2,0,.20);
 return {s,a,b,fan,blade,arrows,actor}}
const O=makeOutdoor(),M=makeMacro(),L=makeLab();
const colors={warm:new THREE.Color(0xf19c4e),cool:new THREE.Color(0x9ecedc)};
function outside(id,u,t){
 let o=O;let g=0,x=-1.65;let smile=0,walk=0,reach=0,zip=0,point=0,look=0;
 if(id==='hook'||id==='loop'){
   // opening and closing equal pose/camera; use a real walk into exposed wind.
   if(id==='hook'){g=ease((u-.08)*3);x=lerp(-1.55,1.10,ease((u-.21)*4.8));walk=u<.37?u*6:0;smile=1-g}
   else{x=lerp(1.10,-1.55,ease((u-.12)/.85));g=1-ease(u*1.7);walk=u<.84?u*5:0;smile=1}
   if(id==='hook'&&u<.21)camera(-2.0,2.45,6.65,-1.35,1.35,-.10,42);
   else if(id==='hook'&&u>.68)camera(2.0,2.40,6.5,1.05,1.40,.1,41)
   else camera(.4+1.1*Math.sin(PI*u),2.72,8.0,x*.41,1.36,-.15,44)
 }else if(id==='shelter'){
   x=-1.73;smile=1;point=ease((u-.35)*2);if(u>.55)camera(-1.4,2.45,6.55,-1.18,1.35,-.1,42);else camera(-2.3+u*.8,2.55,6.6,-1.35,1.34,-.25,42)
 }else if(id==='gust'){
   x=lerp(-1.60,1.15,ease(u*2.1));g=ease((u-.22)*3);walk=u<.50?u*5:0;if(u>.52)camera(1.7-.24*u,2.45,6.6,1.05,1.4,.1,41);else camera(.7+u*.4,2.55,7.8,x*.38,1.33,-.1,44)
 }else if(id==='coat'){
   x=1.06;g=.85*(1-ease(u*1.4));zip=ease(u*1.8);smile=ease((u-.45)*2);camera(1.95-.4*u,2.50,6.65,1.12,1.35,.1,41)
 }
 o.actor.root.position.x=x;o.actor.root.position.z=.41;o.actor.pose({t,cold:g,smile,walk,reach,point,zip,look});
 for(let i=0;i<o.winds.length;i++){let a=o.winds[i];a.visible=g>.1;let phase=((i*.17+t*1.4)%1);a.position.set(3.1-2.4*phase,.45+(i%4)*.43,.1+Math.floor(i/4)*.3);a.scale.setScalar(.65+g*.34)}
 for(let i=0;i<o.fallLeaves.length;i++){let a=o.fallLeaves[i];let phase=(i*.13+t*.42)%1;a.position.set(3.5-2.7*phase,.05+g*(.10+.14*Math.abs(Math.sin(t*3+i))),.6+(i%4)*.45);a.rotation.y=t*.8+i;a.rotation.z=g*Math.sin(t*4+i)}
 o.treeLeaves.forEach((l,i)=>{l.rotation.z=g*.09*Math.sin(t*5+i)});
 return o.s
}
function macro(id,u,t){let m=M;const flow=id==='flow';if(u>.40)camera(1.5-.45*u,2.45,6.5,0,1.05,0,43);else camera(2.2-.4*u,3.1+.2*Math.sin(u*PI),8.4,0,1.05,0,44);
 m.dots.forEach((a,i)=>{let x=-1.65+(i%12)*.3,z=-.65+Math.floor(i/12)*.42;
 if(flow){let ph=(i*.070+t*.85)%1;a.position.set(2.0-4.3*ph,.94+.14*Math.sin(i+t*5),z);a.material.color.copy(colors.cool).lerp(colors.warm,Math.pow(1-ph,2)*.45);a.visible=true}
 else{a.visible=true;a.position.set(x+.045*Math.sin(t*2+i),1.02+.10*Math.sin(t*2+i),z);a.material.color.copy(colors.cool).lerp(colors.warm,ease(u*2))}
 })
 m.cold.forEach((a,i)=>{a.visible=flow;a.position.set(2.10-4.4*((i*.103+t*.93)%1),1.34+(i%3)*.20,-.58+(i%6)*.23)})
 m.up.forEach((a,i)=>{a.position.y=.95+(flow?.28:.08)+.17*Math.sin(t*3+i);a.visible=flow||i%2===0;a.scale.setScalar(flow?1.0:.72)})
 m.flow.forEach((a,i)=>{a.visible=flow;a.position.set(2.0-4.0*((i*.14+t*.8)%1),1.75+(i%2)*.24,.72-(i%4)*.38)})
 return m.s}
function lab(id,u,t){let l=L, iscool=id==='cool';if(iscool||u>.58)camera(.7-.5*u,2.85,7.7,.34,1.39,.0,44);else camera(.45-.3*u,3.00,9.65,-.27,1.35,.0,45)
 let qA=iscool?Math.exp(-.95*u):1,qB=iscool?Math.exp(-2.65*u):1;
 for(let [v,q] of [[l.a,qA],[l.b,qB]]){
 v.body.material.color.copy(colors.cool).lerp(colors.warm,q);
 const h=.05+.43*q;v.gauge.scale.set(.095,h,.035);v.gauge.position.y=.19+h/2;
 v.g.position.y=1.08
 }
 let on=iscool||u>.52;l.blade.rotation.z=on?t*TAU*4:0;
 l.arrows.forEach((a,i)=>{a.visible=on;a.position.set(1.65-.82*((i*.2+t*1.45)%1),1.70+(i%3)*.13,.38+(i%2)*.16);a.scale.setScalar(.72)});
 l.actor.root.visible=!iscool&&u<=.58;
 l.actor.root.position.set(-1.64,0,1.03);let put=ease(u*2.9);l.a.g.position.set(id==='bottles'?lerp(-1.10,-.79,put):-.79,id==='bottles'?1.08+.12*Math.sin(put*PI):1.08,id==='bottles'?lerp(.86,.15,put):.15);
 let hand=id==='bottles'&&u<.36?V(l.a.g.position.x+1.64,.40+l.a.g.position.y,l.a.g.position.z-1.03+.24):null;
 l.actor.pose({t,reach:id==='bottles'&&u>.36?ease((u-.36)*2):0,point:id==='bottles'&&u>.60?1:0,smile:iscool?1:.4,look:0,hold:hand});
 return l.s;
}
let uiRects=[];
const round=(x,y,w,h,r,fill)=>{ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill()};
function wrap(text,size,maxWidth){ctx.font='700 '+size+'px Inter';let words=text.split(' '),lines=[],l='';for(let w of words){let n=(l+' '+w).trim();if(l&&ctx.measureText(n).width>maxWidth){lines.push(l);l=w}else l=n}if(l)lines.push(l);return lines}
function card(text,y,size,maxW,bg,fg,cx=360,pad=18){let lines=wrap(text,size,maxW-pad*2);ctx.font='700 '+size+'px Inter';let w=Math.max(...lines.map(l=>ctx.measureText(l).width))+pad*2,h=lines.length*(size*1.18)+pad*1.25,x=cx-w/2;uiRects.push({x,y,w,h,text});round(x,y+3,w,h,18,'rgba(12,34,42,.4)');round(x,y,w,h,18,bg);ctx.textAlign='center';ctx.textBaseline='top';ctx.fillStyle=fg;lines.forEach((l,i)=>ctx.fillText(l,cx,y+pad*.56+i*size*1.18));return h}
function badge(text,x,y,fill,fg,size=26){ctx.font='700 '+size+'px Inter';let w=ctx.measureText(text).width+30;uiRects.push({x:x-w/2,y,w,h:45,text});round(x-w/2,y,w,45,16,fill);ctx.fillStyle=fg;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,x,y+23)}
function subtitleAt(shot,t){let d=shot.voice_seconds,a=shot.voice_start; if(t<a||t>a+d)return '';let words=shot.text.split(' '),chunks=[],c=[];for(let w of words){if(c.length>=5){chunks.push(c);c=[]}c.push(w);if(/[,.!?]$/.test(w)&&c.length>=2){chunks.push(c);c=[]}}if(c.length)chunks.push(c);let weights=chunks.map(c=>c.join(' ').length),pos=(t-a)/d*weights.reduce((a,b)=>a+b,0),sum=0;for(let i=0;i<chunks.length;i++){sum+=weights[i];if(pos<=sum)return chunks[i].join(' ')}return chunks.at(-1).join(' ')}
function ui(shot,t,u){
 uiRects=[];ctx.clearRect(0,0,W,H);round(22,26,175,48,23,'rgba(20,48,57,.94)');ctx.fillStyle='#f7c76a';ctx.beginPath();ctx.arc(48,50,12,0,TAU);ctx.fill();ctx.fillStyle='#fff9dd';ctx.font='700 23px Inter';ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillText('KHÁM PHÁ',68,50);
 ctx.font='700 14px Inter';ctx.textAlign='right';ctx.fillStyle='#24434e';ctx.fillText('KIẾN THỨC ĐỜI SỐNG',698,47);
 let hh=card(shot.title,103,35,662,'rgba(23,56,60,.95)','#fffdf8');card(shot.note,110+hh,23,600,'rgba(255,244,219,.97)','#17383c',360,13);
 if((shot.id==='calm'&&u>.28)||shot.id==='flow'){badge(shot.id==='calm'?'LỚP KHÍ ẤM':'KHÍ LẠNH THAY THẾ',360,903,shot.id==='calm'?'#f5c06e':'#3b7da0',shot.id==='calm'?'#17383c':'#fff8e8',23)}
 if(shot.id==='bottles'||shot.id==='cool'){
  let px=(o)=>{let pos=new THREE.Vector3();o.getWorldPosition(pos);pos.project(cam);return clamp((pos.x+1)*W/2,115,605)};
   let xa=px(L.a.g),xb=px(L.b.g);if(xb-xa<210){let mid=(xa+xb)/2;xa=clamp(mid-107,115,390);xb=clamp(mid+107,330,605)}
   badge('A • KHÔNG QUẠT',xa,shot.id==='bottles'?976:900,'#f7e6c8','#264a55',21);badge('B • CÓ QUẠT',xb,shot.id==='bottles'?976:900,'#beeafa','#244f66',21);
  if(shot.id==='cool'){badge('NHIỆT ĐỘ PHÒNG',360,968,'#244d5a','#fdf5dc',24)}
 }
 let sub=subtitleAt(shot,t);if(sub)card(sub,1100,42,664,'rgba(17,44,53,.94)','#fffdf6',360,18);
}
function renderAt(frame){let shot=timeline.shots.find(s=>frame>=s.a&&frame<s.z)||timeline.shots.at(-1),t=(frame-shot.a)/30,u=clamp((frame-shot.a)/Math.max(1,shot.length-1)),s;
 // Absolute time only; deterministic reseek.
 if(['hook','shelter','gust','coat','loop'].includes(shot.id)){s=(shot.id==='loop'&&u>.985)?outside('hook',0,0):outside(shot.id,u,t);}
 else if(['calm','flow'].includes(shot.id))s=macro(shot.id,u,t);
 else s=lab(shot.id,u,t);
 renderer.render(s,cam);ui(shot,t,u);
 let actor=s===O.s?O.actor.root:s===L.s&&L.actor.root.visible?L.actor.root:null;
 if(!actor)return {shot:shot.id,overlap:[]};
 let b=new THREE.Box3().setFromObject(actor),xx=[],yy=[];
 for(let x of [b.min.x,b.max.x])for(let y of [b.min.y,b.max.y])for(let z of [b.min.z,b.max.z]){let v=V(x,y,z).project(cam);xx.push((v.x+1)*W/2);yy.push((1-v.y)*H/2)}
 let bounds=[Math.min(...xx),Math.min(...yy),Math.max(...xx),Math.max(...yy)].map(Math.round);let overlap=uiRects.filter(r=>r.x<bounds[2]&&r.x+r.w>bounds[0]&&r.y<bounds[3]&&r.y+r.h>bounds[1]).map(r=>r.text);
 return {shot:shot.id,bounds,overlap};
}
window.renderAt=renderAt;window.timeline=timeline;window.contextInfo=()=>{let g=renderer.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return {version:g.getParameter(g.VERSION),renderer:e&&g.getParameter(e.UNMASKED_RENDERER_WEBGL)}};
renderAt(0);window.ready=true;
