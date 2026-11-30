// Baut die Kardox-Station mit dem ECHTEN Spielcode (js/03) und schreibt sie als Dreiecksliste (pos/col/emi wie *_body.json)
const fs=require('fs'), path=require('path'), THREE=require('three'); global.THREE=THREE; global.window={};
const P='/tmp/claude-0/-home-claude/3c874a67-1ace-5d2e-b7eb-4b5f0681d0dd/scratchpad/ferrum/ferrum-11984/js/03_stationen_tore.js';
const src=fs.readFileSync(P,'utf8');
function cut(a,b){ const i=src.indexOf(a); if(i<0) throw new Error('fehlt: '+a); const j=src.indexOf(b,i); if(j<0) throw new Error('fehlt: '+b); return src.slice(i,j); }
global.nebulaTexture=()=>null;
eval(cut('const GATE_GLOW=','function makeVortexMat')+cut('const HUB_LAYOUT=','function buildNpcStationN')+'\nglobalThis.T={kdxLayout,kdxMats,buildLayoutStation};');
const L=T.kdxLayout({noDock:true,noProj:true});
const st=T.buildLayoutStation(L.protos,L.inst,L.unit,T.kdxMats(),{ads:false}); st.updateMatrixWorld(true);
const CUT=+(process.env.CUT||106); const tri=[],col=[],emi=[]; const m=new THREE.Matrix4(), v=new THREE.Vector3(); let meshes=0;
st.traverse(o=>{ if(!o.isMesh) return; meshes++;
  const _m=Array.isArray(o.material)?o.material[0]:o.material; if(_m.transparent||_m.blending!==1||(_m.type==='MeshBasicMaterial'&&o.isInstancedMesh&&o.count===1)||(_m.type==='MeshBasicMaterial'&&o.geometry.attributes.position.count<=4&&_m.color.getHex()===0xffffff)) return;
  const g=o.geometry, pa=g.attributes.position, ia=g.index, mat=Array.isArray(o.material)?o.material[0]:o.material;
  const base=mat.color?mat.color.clone():new THREE.Color(0x888888), em=mat.emissive?mat.emissive.clone().multiplyScalar(mat.emissiveIntensity||1):new THREE.Color(0);
  const N=o.isInstancedMesh?o.count:1;
  for(let n=0;n<N;n++){
    if(o.isInstancedMesh) { o.getMatrixAt(n,m); m.premultiply(o.matrixWorld); } else m.copy(o.matrixWorld);
    const c=base.clone(); if(o.isInstancedMesh&&o.instanceColor) c.multiply(new THREE.Color().fromArray(o.instanceColor.array,n*3));
    const cnt=ia?ia.count:pa.count;
    const white=(c.r+c.g+c.b)/3>0.72; // weisse Werbe-/Platzhalterflaechen -> dunkles Panel
    for(let i=0;i<cnt;i+=3){ const e=em.r+em.g+em.b>0.01; const t3=[]; let rr=0;
      for(let k=0;k<3;k++){ const idx=ia?ia.getX(i+k):i+k; v.fromBufferAttribute(pa,idx).applyMatrix4(m); t3.push(v.x,v.y,v.z); rr+=Math.hypot(v.x,v.z)/3; }
      if(rr>CUT) continue; // schwebende Flaechen, Leinen und Masten ausserhalb des Hauptkoerpers
      tri.push(...t3);
      if(white) col.push(.10,.13,.19); else col.push(Math.min(1,c.r+em.r*.6),Math.min(1,c.g+em.g*.6),Math.min(1,c.b+em.b*.6)); emi.push(e?1:0); }
  }});
console.log('meshes',meshes,'tris',tri.length/9);
// quantisieren wie shipMeshDecode
let ext=0; for(const x of tri) ext=Math.max(ext,Math.abs(x));
const q=new Int16Array(tri.length); for(let i=0;i<tri.length;i++) q[i]=Math.round(tri[i]/ext*32767);
const b64=u=>Buffer.from(u.buffer,u.byteOffset,u.byteLength).toString('base64').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const cb=new Uint8Array(col.length); for(let i=0;i<col.length;i++) cb[i]=Math.round(col[i]*255);
const T3=tri.length/9, cbt=new Uint8Array(T3*3); for(let t=0;t<T3;t++){ cbt[t*3]=cb[t*3]; cbt[t*3+1]=cb[t*3+1]; cbt[t*3+2]=cb[t*3+2]; }
const eb=new Uint8Array(T3); for(let t=0;t<T3;t++) eb[t]=Math.round(emi[t]*255*0.0);
fs.writeFileSync('kardox_station.json',JSON.stringify({kardox_station:{name:'kardox',tris:T3,ext,pos:b64(new Uint8Array(q.buffer)),col:b64(cbt),emi:b64(eb)}}));
