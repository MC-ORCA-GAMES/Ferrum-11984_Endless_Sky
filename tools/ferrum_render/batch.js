// node batch.js outdir ppm  file1.json file2.json ...   (ppm = Pixel pro Meter im @2x)
const {chromium}=require('playwright'); const fs=require('fs'), path=require('path');
const [,,outdir,ppm,...files]=process.argv; fs.mkdirSync(outdir,{recursive:true});
(async()=>{
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const three=fs.readFileSync(path.join(__dirname,'node_modules/three/build/three.min.js'),'utf8');
  for(const f of files){
    const j=JSON.parse(fs.readFileSync(f));
    for(const key of Object.keys(j)){
      const d=j[key]; if(!d||!d.pos||!d.tris) continue;
      const p=await b.newPage({viewport:{width:64,height:64}});
      p.on('pageerror',e=>console.log('ERR',e.message));
      await p.setContent('<html><body style="margin:0"><canvas id=c></canvas></body></html>');
      await p.addScriptTag({content:three});
      const r=await p.evaluate(({d,ppm,TILT})=>{
        const b64=s=>{s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';const a=atob(s),u=new Uint8Array(a.length);for(let i=0;i<a.length;i++)u[i]=a.charCodeAt(i);return u;};
        const pb=b64(d.pos),q=new Int16Array(pb.buffer,0,pb.length>>1),cb=b64(d.col),eb=b64(d.emi);
        const n=q.length/3,pos=new Float32Array(q.length),col=new Float32Array(q.length),k=d.ext/32767;
        for(let i=0;i<q.length;i++)pos[i]=q[i]*k;
        for(let t=0;t<n/3;t++){const e=eb[t]/255;for(let v=0;v<3;v++){const o=(t*3+v)*3;for(let c=0;c<3;c++){const x=cb[t*3+c]/255;col[o+c]=Math.min(1,x*(1+e*.9)+e*.05);}}}
        const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));if(+TILT){g.rotateX(+TILT*Math.PI/180);} g.computeVertexNormals();g.computeBoundingBox();const bb=g.boundingBox;
        const ext=Math.max(bb.max.x-bb.min.x,bb.max.z-bb.min.z)*1.04, S=Math.ceil(ext*ppm);
        const cv=document.getElementById('c');
        const R=new THREE.WebGLRenderer({canvas:cv,alpha:true,antialias:true,preserveDrawingBuffer:true});R.setSize(S,S,false);R.setClearColor(0,0);
        const sc=new THREE.Scene();sc.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,metalness:.3,side:THREE.DoubleSide})));
        sc.add(new THREE.AmbientLight(0xffffff,.6));const L=new THREE.DirectionalLight(0xffffff,1.3);L.position.set(-6,10,-4);sc.add(L);const L2=new THREE.DirectionalLight(0x8fb4ff,.3);L2.position.set(5,2,6);sc.add(L2);
        const cx=(bb.max.x+bb.min.x)/2,cz=(bb.max.z+bb.min.z)/2,h=ext/2;const cam=new THREE.OrthographicCamera(-h,h,h,-h,-1e5,1e5);cam.position.set(cx,1000,cz);cam.up.set(0,0,-1);cam.lookAt(cx,0,cz);
        R.render(sc,cam);
        return {url:cv.toDataURL('image/png'),len:bb.max.z-bb.min.z,wid:bb.max.x-bb.min.x,S};
      },{d,ppm:+ppm,TILT:process.env.TILT||0});
      const name=key.replace(/_body$/,'');
      fs.writeFileSync(path.join(outdir,name+'.png'),Buffer.from(r.url.split(',')[1],'base64'));
      console.log(name,'len',r.len.toFixed(1),'wid',r.wid.toFixed(1),'px',r.S);
      await p.close();
    }
  }
  await b.close();
})();
