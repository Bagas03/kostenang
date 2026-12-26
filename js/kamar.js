/* Tampilan 360 derajat. kamar360.webp berisi enam sisi kamar dalam satu gambar (3 kolom, 2 baris):
   depan, kanan, belakang, kiri, atas, bawah. Digambar dengan WebGL, atau dihitung biasa kalau WebGL tidak ada. */
const LAYAR3=document.createElement('canvas');LAYAR3.className='c360';
const SISI=768,ATLAS=new Image();let atlasSiap=false,gl=null,uni=null,data3=null;
ATLAS.onload=()=>{atlasSiap=true};ATLAS.src='img/kamar360.webp';
LAYAR3.addEventListener('webglcontextlost',e=>e.preventDefault());LAYAR3.addEventListener('webglcontextrestored',()=>{gl=null});
const VS='attribute vec2 q;void main(){gl_Position=vec4(q,0.,1.);}';
const FS=`precision highp float;uniform vec2 r;uniform float z;uniform vec2 a;uniform sampler2D t;
void main(){
  vec2 p=gl_FragCoord.xy-r*.5;vec3 d=vec3(p,z);
  float c=cos(a.y),s=sin(a.y);d=vec3(d.x,d.y*c+d.z*s,d.z*c-d.y*s);
  c=cos(a.x);s=sin(a.x);d=vec3(d.x*c+d.z*s,d.y,d.z*c-d.x*s);
  vec3 m=abs(d);vec2 u;float i;
  if(m.z>=m.x&&m.z>=m.y){if(d.z>0.){i=0.;u=vec2(d.x,-d.y)/m.z;}else{i=2.;u=vec2(-d.x,-d.y)/m.z;}}
  else if(m.x>=m.y){if(d.x>0.){i=1.;u=vec2(-d.z,-d.y)/m.x;}else{i=3.;u=vec2(d.z,-d.y)/m.x;}}
  else{if(d.y>0.){i=4.;u=vec2(d.x,d.z)/m.y;}else{i=5.;u=vec2(d.x,-d.z)/m.y;}}
  u=clamp(u*.5+.5,.0009,.9991);
  gl_FragColor=texture2D(t,(vec2(mod(i,3.),floor(i/3.))+u)/vec2(3.,2.));
}`;
function siapkan(){
  try{gl=LAYAR3.getContext('webgl',{antialias:false,alpha:false})}catch(_){gl=null}
  if(gl){
    const buat=(j,k)=>{const o=gl.createShader(j);gl.shaderSource(o,k);gl.compileShader(o);return o};
    const pr=gl.createProgram();gl.attachShader(pr,buat(gl.VERTEX_SHADER,VS));gl.attachShader(pr,buat(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);
    if(gl.getProgramParameter(pr,gl.LINK_STATUS)){
      gl.useProgram(pr);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
      const q=gl.getAttribLocation(pr,'q');gl.enableVertexAttribArray(q);gl.vertexAttribPointer(q,2,gl.FLOAT,false,0,0);
      gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,ATLAS);
      for(const[k,n]of[[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,n);
      uni=['r','z','a'].map(n=>gl.getUniformLocation(pr,n));return}
    gl=null}
  const c=document.createElement('canvas');c.width=SISI*3;c.height=SISI*2;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(ATLAS,0,0);data3=new Uint32Array(x.getImageData(0,0,c.width,c.height).data.buffer)}
/* gambar pandangan: y dan p dalam derajat, z jarak fokus, w dan h ukuran layar aplikasi */
function gambar360(y,p,z,w,h){
  if(!atlasSiap)return;if(!gl&&!data3)siapkan();
  const k=gl?Math.min(2,(window.devicePixelRatio||1)*1.25):.62,W=Math.round(w*k),H=Math.round(h*k);if(LAYAR3.width!==W||LAYAR3.height!==H){LAYAR3.width=W;LAYAR3.height=H}
  y*=Math.PI/180;p*=Math.PI/180;
  if(gl){gl.viewport(0,0,W,H);gl.uniform2f(uni[0],W,H);gl.uniform1f(uni[1],z*k);gl.uniform2f(uni[2],y,p);gl.drawArrays(gl.TRIANGLES,0,3);return}
  const x=LAYAR3.getContext('2d'),o=x.createImageData(W,H),b=new Uint32Array(o.data.buffer),cp=Math.cos(p),sp=Math.sin(p),cy=Math.cos(y),sy=Math.sin(y),f=z*k,n=SISI-1;let j=0;
  for(let v=0;v<H;v++){const a=H/2-v,e=a*cp+f*sp,g=f*cp-a*sp;for(let u=0;u<W;u++){const q=u-W/2,dx=q*cy+g*sy,dz=g*cy-q*sy,ax=dx<0?-dx:dx,ay=e<0?-e:e,az=dz<0?-dz:dz;let i,s,t;
    if(az>=ax&&az>=ay){t=-e/az;if(dz>0){i=0;s=dx/az}else{i=2;s=-dx/az}}else if(ax>=ay){t=-e/ax;if(dx>0){i=1;s=-dz/ax}else{i=3;s=dz/ax}}else if(e>0){i=4;s=dx/ay;t=dz/ay}else{i=5;s=dx/ay;t=-dz/ay}
    const X=(i%3)*SISI+((s*.5+.5)*n|0),Y=(i>2?SISI:0)+((t*.5+.5)*n|0);b[j++]=data3[Y*SISI*3+X]}}
  x.putImageData(o,0,0)}
