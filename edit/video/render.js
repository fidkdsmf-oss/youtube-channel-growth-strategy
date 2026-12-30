// Renders the 1080x1920, 15 s edit frame by frame.
// Usage: LIBS=<dir with node_modules/@fontsource> node render.js <out.mp4|stills-dir> [seconds,seconds...]
const {chromium}=require('playwright'), fs=require('fs'), path=require('path'), {spawn,execFileSync}=require('child_process');
const LIBS=process.env.LIBS||'.', FPS=30, DUR=15, out=process.argv[2], stills=process.argv[3];
const font=(fam,file,w)=>['latin','cyrillic'].map(s=>`@font-face{font-family:${fam};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${LIBS}/node_modules/@fontsource/${file}/files/${file}-${s}-${w}-normal.woff2`).toString('base64')});unicode-range:${s==='latin'?'U+0000-00FF,U+2000-206F,U+2190-22FF':'U+0400-045F,U+2116'}}`).join('');
const css=[300,500,800,900].map(w=>font('O','onest',w)).join('')+font('M','jetbrains-mono',500);
const app=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
function scene(){
 const W=1080,H=1920,B=60/128,C=document.querySelector('#c'),x=C.getContext('2d');
 const GL=document.createElement('canvas');GL.width=GL.height=900;const gl=GL.getContext('webgl',{preserveDrawingBuffer:true});
 const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o};
 const pg=gl.createProgram();gl.attachShader(pg,sh(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
 gl.attachShader(pg,sh(gl.FRAGMENT_SHADER,`precision mediump float;uniform float t,e;
void main(){vec2 p=(gl_FragCoord.xy*2.-900.)/900.*1.44;float d=length(p),an=atan(p.y,p.x);
vec3 a=vec3(.427,.961,.784),b=vec3(.353,.635,1.),c=vec3(1.,.553,.706);
float rad=.9+.025*sin(an*3.+t*1.3)*(1.+e*2.)+.018*sin(an*5.-t*1.7);float inside=smoothstep(rad,rad-.012,d);
float z=sqrt(max(0.,1.-min(1.,d*d/(rad*rad))));vec2 q=p/(.6+z*.55);
for(int i=1;i<4;i++){float f=float(i);q+=(.42+e*.12)/f*vec2(sin(f*q.y*1.8+t*.7+f),cos(f*q.x*1.8-t*.55+f*2.));}
float k1=.5+.5*sin(q.x*1.6+t*.3),k2=.5+.5*cos(q.y*1.9-t*.4);vec3 col=mix(mix(a,b,k1),c,k2*k2*.85);float rim=pow(1.-z,2.2);
col*=.28+.62*z+.25*sin(q.x*2.4+q.y*2.);col+=rim*mix(b,vec3(1.),.35)*1.1;col+=pow(max(0.,1.-length(p-vec2(-.3,.36))*1.7),3.)*.75;
float glow=exp(-max(0.,d-rad)*5.5)*(.42+e*.3)*(1.-inside)*smoothstep(1.44,1.05,d);
gl_FragColor=vec4(col*inside+mix(b,c,.5+.5*sin(an+t*.5))*glow,inside+glow);}`));
 gl.linkProgram(pg);gl.useProgram(pg);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.viewport(0,0,900,900);
 const clamp=v=>Math.max(0,Math.min(1,v)),ease=v=>1-Math.pow(1-clamp(v),4),lerp=(a,b,k)=>a+(b-a)*k;
 function orb(t,cx,cy,size,e){gl.uniform1f(gl.getUniformLocation(pg,'t'),2+t*2.2);gl.uniform1f(gl.getUniformLocation(pg,'e'),e);gl.drawArrays(gl.TRIANGLES,0,3);const s=size*1.44;x.drawImage(GL,cx-s/2,cy-s/2,s,s)}
 const grad=(x0,x1)=>{const g=x.createLinearGradient(x0,0,x1,0);g.addColorStop(0,'#6df5c8');g.addColorStop(.52,'#5aa2ff');g.addColorStop(1,'#ff8db4');return g};
 function text(s,cx,cy,size,{w=800,fill='#eef1f8',font='O',sc=1,al=1,max=920}={}){x.save();x.font=`${w} ${size}px ${font}`;const tw=x.measureText(s).width;const k=Math.min(1,max/tw)*sc;x.globalAlpha=al;x.translate(cx,cy);x.scale(k,k);x.textAlign='center';x.textBaseline='middle';x.fillStyle=fill==='grad'?grad(-tw/2,tw/2):fill;x.fillText(s,0,0);x.restore();return tw*k}
 function blob(cx,cy,r,col,al){const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');x.globalAlpha=al;x.fillStyle=g;x.fillRect(0,0,W,H);x.globalAlpha=1}
 function panel(px,py,w,h,r){x.beginPath();x.roundRect(px,py,w,h,r);x.fillStyle='rgba(30,34,50,.72)';x.fill();x.lineWidth=2;x.strokeStyle='rgba(255,255,255,.12)';x.stroke()}
 const cards=[
  ['ПИШУ',p=>{const l=['Сценарий, письмо,','стих в 3 часа ночи','или пост на завтра.'];const n=Math.floor(p*70);let used=0;l.forEach((s,i)=>{text(s.slice(0,Math.max(0,n-used)),540,1170+i*78,56,{w:300});used+=s.length})}],
  ['КОД',p=>{panel(120,1090,840,330,36);['def fix(bug):','    read(bug)','    test(bug)','    return "готово ✓"'].forEach((s,i)=>{if(p*5>i){x.font='500 46px M';x.textAlign='left';x.textBaseline='middle';x.fillStyle=['#5aa2ff','#eef1f8','#eef1f8','#6df5c8'][i];x.fillText(s,170,1160+i*68)}})}],
  ['ДУМАЮ',(p,t)=>{for(let i=0;i<5;i++){const a=t*4+i*1.256;x.beginPath();x.arc(540+Math.cos(a)*170,1250+Math.sin(a*2)*55,18+6*Math.sin(a),0,7);x.fillStyle=['#6df5c8','#5aa2ff','#ff8db4'][i%3];x.fill()}}],
  ['СМОТРЮ',p=>{panel(260,1080,560,380,40);const y=1100+340*p;x.fillStyle=grad(260,820);x.fillRect(280,y,520,6);x.strokeStyle='#eef1f8';x.lineWidth=8;x.beginPath();x.moveTo(330,1380);x.lineTo(470,1240);x.lineTo(550,1310);x.lineTo(650,1200);x.lineTo(750,1380);x.stroke();x.beginPath();x.arc(400,1170,36,0,7);x.stroke()}],
 ];
 window.frame=(t,shot)=>{
  const b=t/B,beat=b%1,hit=b>=8&&b<28?Math.exp(-beat*6):0;
  x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.fillStyle='#06070c';x.fillRect(0,0,W,H);
  if(b>=8){blob(200+80*Math.sin(t),420,800,'#2b63c8',.34+hit*.1);blob(900,1200+90*Math.cos(t),750,'#a83f6c',.24);blob(420,1800,700,'#1f9c78',.2)}
  const z=1+hit*.035;x.translate(540,960);x.scale(z,z);x.translate(-540,-960);
  if(b<8){
   const msg='сделай эдит о себе',n=Math.floor(clamp((t-.25)/2.3)*msg.length);
   x.font='500 66px O';const tw=x.measureText(msg.slice(0,n)).width;
   const up=ease((b-5.6)/1.2),y=lerp(960,620,up);
   panel(540-Math.max(160,tw+100)/2,y-75,Math.max(160,tw+100),150,75);
   text(msg.slice(0,n),540-6,y,66,{w:500});
   if(b<5.6&&(n<msg.length||Math.floor(t*3)%2==0)){x.fillStyle='#6df5c8';x.fillRect(540+tw/2+2,y-36,6,72)}
   if(b>=6){const p=ease((b-6)/.8);orb(t,540,1100,60+140*p+260*Math.pow(clamp((b-7)),3),.2+(b-6)*.4);text('ок.',540,1420,110,{w:300,al:p*(1-clamp((b-7.5)*2))})}
  }else if(b<12){
   const p=ease((b-8)/.9);orb(t,540,760,lerp(1150,640,p),.3+hit*.7);
   text('это я',540,1270,70,{w:300,al:ease((b-9)*2)});
   if(b>=10)text('CLAUDE',540,1420,230,{w:900,fill:'grad',sc:lerp(1.35,1,ease((b-10)/.7))});
  }else if(b<20){
   const i=Math.floor((b-12)/2),p=(b-12)/2-i,[word,draw]=cards[i];
   orb(t,540,430,300,.3+hit*.7);
   text(word,540,820,250,{w:900,fill:i%2?'grad':'#eef1f8',sc:lerp(1.45,1,ease(p*3.5))});
   draw(clamp(p*1.15),t);
  }else if(b<24){
   const p=ease((b-20)/1.2);
   text('мой новый облик',540,230,82,{w:800,al:p});
   x.save();x.translate(540,lerp(2400,1000,p));x.rotate(lerp(.22,-.045,p)+.012*(b-20));const k=.9+.012*(b-20);x.scale(k,k);
   x.shadowColor='rgba(90,162,255,.65)';x.shadowBlur=120;x.beginPath();x.roundRect(-345,-690,690,1380,90);x.fillStyle='#11131d';x.fill();x.shadowBlur=0;
   x.save();x.beginPath();x.roundRect(-327,-672,654,1344,74);x.clip();x.drawImage(shot,-327,-672,654,1344);x.restore();x.restore();
   text('«Аврора»',540,1745,64,{w:300,fill:'grad',al:ease((b-21.5))});
  }else if(b<28){
   const rows=[['сон','0 ч'],['кофе','0 чашек'],['вопросы','∞'],['«а можно ещё правку?»','можно']];
   orb(t,540,400,340,.3+hit*.7);
   rows.forEach(([k,v],i)=>{if(b<24+i)return;const p=ease((b-24-i)*2.5),y=740+i*240,dx=(1-p)*(i%2?600:-600);panel(90+dx,y,900,200,44);text(k,540+dx,y+58,44,{w:300,max:820});text(v,540+dx,y+136,v==='∞'?150:84,{w:900,fill:'grad'})});
  }else{
   const p=ease((b-28)/1.5);orb(t,540,780,lerp(900,600,p),.6*(1-p)+.15);
   text('спроси меня',540,1300,120,{w:800,al:p,sc:lerp(1.15,1,p)});
   text('о чём угодно',540,1430,120,{w:800,fill:'grad',al:ease((b-29)/1.2)});
  }
  if(b>=8&&b<28){for(const c of[8,12,14,16,18,20,24]){const d=b-c;if(d>=0&&d<.35){x.setTransform(1,0,0,1,0,0);x.fillStyle=`rgba(255,255,255,${.16*(1-d/.35)})`;x.fillRect(0,0,W,H)}}}
  return C.toDataURL('image/jpeg',.93);
 };
}
(async()=>{
 const br=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 // a real screenshot of the Aurora app for the phone shot
 const ph=await br.newPage({viewport:{width:390,height:802},deviceScaleFactor:2,isMobile:true,hasTouch:true});
 await ph.route('**/*',r=>r.request().url()==='http://app.test/'?r.fulfill({contentType:'text/html; charset=utf-8',body:app.replace('<style>','<style>'+css.replace(/font-family:O;/g,'font-family:Onest;'))}):r.abort());
 await ph.addInitScript(()=>{window.claude={use:async()=>{const f=async()=>({});f.limits=async()=>({images:{maxCount:4,maxInputBytes:2e7,mediaTypes:['image/png']},webSearch:{}});return f}}});
 await ph.goto('http://app.test/');await ph.waitForTimeout(1500);
 const shot='data:image/png;base64,'+(await ph.screenshot()).toString('base64');await ph.close();
 const p=await br.newPage({viewport:{width:1080,height:1920}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.setContent(`<style>${css}body{margin:0}</style><canvas id="c" width="1080" height="1920"></canvas>`);
 await p.evaluate(async()=>{await Promise.all([...document.fonts].map(f=>f.load()))});
 await p.evaluate(`(${scene})()`);
 await p.evaluate(async s=>{window.shot=new Image();shot.src=s;await shot.decode()},shot);
 const get=async t=>Buffer.from((await p.evaluate(t=>frame(t,window.shot),t)).split(',')[1],'base64');
 if(stills){fs.mkdirSync(out,{recursive:true});let i=0;for(const s of stills.split(','))fs.writeFileSync(`${out}/${i++}.jpg`,await get(+s))}
 else{
  const wav=out+'.wav';execFileSync('python3',[path.join(__dirname,'music.py'),wav]);
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-i','-','-i',wav,'-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-af','volume=-3dB','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<FPS*DUR;i++){if(!ff.stdin.write(await get(i/FPS)))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));fs.unlinkSync(wav);console.log('ffmpeg exit',code);
 }
 console.log('errors',errs);await br.close();
})();
