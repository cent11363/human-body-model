import fs from 'fs';import {MeshoptEncoder as E} from 'meshoptimizer';
import {fileURLToPath} from 'url';const HERE=fileURLToPath(new URL('.',import.meta.url)),W=(process.env.HEN_WORK||HERE+'work')+'/',OUT=HERE+'../data';
await E.ready; const b=fs.readFileSync(W+'all.bin'),[M,ix]=JSON.parse(fs.readFileSync(W+'all.json'));
const G={bone:'bone',cart:'bone',muscle:'muscle',skin:'skin',skinx:'skin',keratin:'skin',feather:'skin',brain:'brain',nerve:'brain',sense:'brain'};const F={};let t=0;
M.forEach((m,n)=>{const [o,nv,nf]=ix[n];const v=new Uint8Array(b.subarray(o,o+nv*8)),i=new Uint32Array(new Uint8Array(b.subarray(o+nv*8,o+nv*8+nf*12)).buffer);
 const [re,u]=E.reorderMesh(i,true,true);const v2=new Uint8Array(u*8);for(let k=0;k<nv;k++)if(re[k]<u)v2.set(v.subarray(k*8,k*8+8),re[k]*8);
 m.nv=u;const a=E.encodeVertexBuffer(v2,u,8),c=E.encodeIndexBuffer(new Uint8Array(i.buffer),i.length,4);t+=nf;
 m.v=Buffer.from(a).toString('base64');m.i=Buffer.from(c).toString('base64');m.en=m.en.replace(/, nsn/,'');m.s=+m.s.toPrecision(7);
 for(const k in m)if(m[k]===null||m[k]==='')delete m[k];(F[G[m.sys]||'organ']??=[]).push(m)});
fs.mkdirSync(OUT,{recursive:true});
for(const k in F){const s='[\n'+F[k].map(x=>JSON.stringify(x)).join(',\n')+'\n]';fs.writeFileSync(`${OUT}/${k}.json`,s);console.log(k,F[k].length,(Buffer.byteLength(s)/1e6).toFixed(2))}console.log('tris',t)
