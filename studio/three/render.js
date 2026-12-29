// Draws a story baked by kit/three_export.py. Every frame is the average of S passes; each pass moves time (motion blur), the sub-pixel
// (antialiasing), the sun (soft shadows), one sky direction with its own shadow map (ambient occlusion) and the lens (depth of field).
import * as THREE from 'three';
const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1080), H = +(Q.get('h') || 1920), S = +(Q.get('s') || 16), DATA = Q.get('data') || '/data/';
const SM = +(Q.get('sm') || 2048), T = THREE;
const bin = async n => (await fetch(DATA + n)).arrayBuffer();
const CH = '?c=' + (Q.get('c') || 0), D = await (await fetch(DATA + 'scene.json')).json(), [gb, ab, sb, lb, tb] = await Promise.all(['geo.bin' + CH, 'anim.bin', ...(D.sky ? ['sky.bin'] : ['lut.bin']), 'lut.bin', 'geo.tab' + CH].map(bin));
{ const t = new Float64Array(tb); D.geo.forEach((g, i) => { g[0] = t[i]; }); }      // only the meshes this page's frames use are sent; -1 = not here
const cv = document.createElement('canvas'); document.body.append(cv);
const R = new T.WebGLRenderer({ canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.setPixelRatio(1); R.setSize(W, H); R.autoClear = false; R.outputColorSpace = T.LinearSRGBColorSpace; R.toneMapping = T.NoToneMapping; R.sortObjects = false;
const N = D.frames, F1 = N + 1, SHUT = D.shutter * .62;      // Blender caps its blur length; this matches how sharp its frames read

// ------------------------------------------------------------------ materials table: 4 texels each
const TY = { plain: 0, paint: 1, chrome: 2, rough: 3, skin: 4, cloth: 5, ink: 6, liquid: 7, glass: 8, skip: 9, none: 0 };
D.mats.forEach(m => { if (m.n.startsWith('fx_window')) m.t = 'glass'; });
const MW = 4, MH = Math.max(1, D.mats.length), mt = new Float32Array(MW * MH * 4);
const setEm = (i, es) => { const m = D.mats[i], o = i * MW * 4 + 8; for (let k = 0; k < 3; k++) mt[o + k] = m.e[k] * es; };
D.mats.forEach((m, i) => { mt.set([...m.c, m.r, m.m, m.s, TY[m.t] ?? 0, 0], i * MW * 4); setEm(i, m.es); });
const matTex = new T.DataTexture(mt, MW, MH, T.RGBAFormat, T.FloatType); matTex.needsUpdate = true;

// ------------------------------------------------------------------ geometry
const geos = D.geo.map(([off, nv, ni]) => {
  if (off < 0) return [null, null, 0];
  const st = 20, raw = new DataView(gb, off, nv * st); let p = new Float32Array(nv * 3), n = new Float32Array(nv * 3), m = new Float32Array(nv);
  for (let i = 0; i < nv; i++) { const o = i * st; for (let k = 0; k < 3; k++) { p[i * 3 + k] = raw.getFloat32(o + k * 4, true); n[i * 3 + k] = raw.getInt16(o + 12 + k * 2, true) / 32767; } m[i] = raw.getUint16(o + 18, true); }
  let idx = new Uint32Array(gb.slice(off + nv * st, off + nv * st + ni * 4)); const a = [], g = [];
  let ext = 0; for (let i = 0; i < nv * 3; i++) ext = Math.max(ext, Math.abs(p[i]));
  if (ext > 40) {      // road and ground slabs hundreds of metres long: split their triangles, or depth and edges lose precision near the camera
    const P = [...p], N_ = [...n], M_ = [...m], out = [], mid = new Map(), stack = []; for (let i = 0; i < ni; i += 3) stack.push([idx[i], idx[i + 1], idx[i + 2]]);
    const len = (a, b) => Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]), half = (a, b) => { const k = a < b ? a * 1e7 + b : b * 1e7 + a; if (!mid.has(k)) { mid.set(k, M_.length); for (let q = 0; q < 3; q++) { P.push((P[a * 3 + q] + P[b * 3 + q]) / 2); N_.push(N_[a * 3 + q]); } M_.push(M_[a]); } return mid.get(k); };
    while (stack.length) { const [x, y, z] = stack.pop(), l = [len(x, y), len(y, z), len(z, x)], w = Math.max(...l); if (w < 30) { out.push(x, y, z); continue; } if (l[0] === w) { const h = half(x, y); stack.push([x, h, z], [h, y, z]); } else if (l[1] === w) { const h = half(y, z); stack.push([x, y, h], [x, h, z]); } else { const h = half(z, x); stack.push([x, y, h], [h, y, z]); } }
    p = new Float32Array(P); n = new Float32Array(N_); m = new Float32Array(M_); idx = new Uint32Array(out); }
  for (let i = 0; i < idx.length; i += 3) { const t = D.mats[m[idx[i]]].t; if (t === 'skip') continue; (t === 'glass' ? g : a).push(idx[i], idx[i + 1], idx[i + 2]); }
  const mk = ix => { if (!ix.length) return null; const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(p, 3)); G.setAttribute('normal', new T.BufferAttribute(n, 3)); G.setAttribute('mid', new T.BufferAttribute(m, 1)); G.setIndex(new T.BufferAttribute(new Uint32Array(ix), 1)); return G; };
  return [mk(a), mk(g), a.length / 3];
});

// ------------------------------------------------------------------ animation tables
const A = new Float32Array(ab), ns = D.stat.length, nm = D.move.length, nf = D.nflip, np = D.puffs.length; let o_ = 0; const take = n => A.subarray(o_, o_ += n);
const aS = take(ns * 10), aM = take(F1 * nm * 10), aV = take(F1 * nm), aG = take(F1 * nf), aF = take(F1 * nf * 10), aP = take(F1 * np * 5);

// ------------------------------------------------------------------ sky: background, irradiance, blurred reflections
const [sw, sh, sk] = D.sky || [2, 1, 1]; const skyD = D.sky ? new Uint16Array(sb) : new Uint16Array(8);
const skyTex = new T.DataTexture(skyD, sw, sh, T.RGBAFormat, T.HalfFloatType); skyTex.wrapS = T.RepeatWrapping; skyTex.magFilter = T.LinearFilter; skyTex.minFilter = T.LinearMipmapLinearFilter; skyTex.generateMipmaps = true; skyTex.needsUpdate = true;
const irr = (() => {       // cosine-weighted irradiance / pi, computed once on a 64x32 copy
  const w = 64, h = 32, lo = new Float64Array(w * h * 3), fx = sw / w, fy = sh / h, hf = T.DataUtils.fromHalfFloat;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let c = 0, s = [0, 0, 0]; for (let j = Math.floor(y * fy); j < Math.max((y + 1) * fy, y * fy + 1); j += 1) for (let i = Math.floor(x * fx); i < Math.max((x + 1) * fx, x * fx + 1); i += 1) { const q = (j * sw + i) * 4; for (let k = 0; k < 3; k++) s[k] += hf(skyD[q + k]); c++; } for (let k = 0; k < 3; k++) lo[(y * w + x) * 3 + k] = s[k] / c; }
  const dir = (x, y, w, h) => { const a = -((x + .5) / w - .5) * 2 * Math.PI, e = ((y + .5) / h - .5) * Math.PI; return [Math.cos(e) * Math.cos(a), Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e)]; };
  const ow = 32, oh = 16, out = new Float32Array(ow * oh * 4);
  for (let y = 0; y < oh; y++) for (let x = 0; x < ow; x++) { const n = dir(x, y, ow, oh), s = [0, 0, 0]; let t = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const d = dir(i, j, w, h), c = n[0] * d[0] + n[1] * d[1] + n[2] * d[2]; if (c <= 0) continue; const k = c * d[3]; t += k; for (let q = 0; q < 3; q++) s[q] += lo[(j * w + i) * 3 + q] * k; } out.set([s[0] / t, s[1] / t, s[2] / t, 1], (y * ow + x) * 4); }
  const x = new T.DataTexture(out, ow, oh, T.RGBAFormat, T.FloatType); x.wrapS = T.RepeatWrapping; x.magFilter = x.minFilter = T.LinearFilter; x.needsUpdate = true; return x;
})();
R.extensions.get('OES_texture_float_linear'); R.extensions.get('EXT_color_buffer_float'); R.extensions.get('EXT_float_blend');

const FSQ = new T.Mesh(new T.PlaneGeometry(2, 2)), fsScene = new T.Scene(), fsCam = new T.Camera(); FSQ.frustumCulled = false; fsScene.add(FSQ);
const pass = (mat, target, clear = false) => { FSQ.material = mat; R.setRenderTarget(target); if (clear) { R.setClearColor(0, 0); R.clear(); } R.render(fsScene, fsCam); };
const fs = (frag, uniforms = {}, extra = {}) => new T.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;\n' + frag, ...extra });
const rt = (w, h, type = T.HalfFloatType, o = {}) => new T.WebGLRenderTarget(w, h, { type, magFilter: T.LinearFilter, minFilter: T.LinearFilter, depthBuffer: false, ...o });
const EQ = `const float PI=3.14159265;vec2 eq(vec3 d){return vec2(.5-atan(d.y,d.x)/(2.*PI),asin(clamp(d.z,-1.,1.))/PI+.5);}vec3 eqd(vec2 u){float a=-(u.x-.5)*2.*PI,e=(u.y-.5)*PI;return vec3(cos(e)*cos(a),cos(e)*sin(a),sin(e));}\n`;
const SC = (+(Q.get('sc') || 2)).toFixed(1), AOK = +(Q.get("ao") || .8), LV = 7, SW = 512, SH = 256, RG = [0.0, 0.08, 0.17, 0.3, 0.45, 0.65, 1.0], specRT = rt(SW, SH * LV); specRT.texture.wrapS = T.RepeatWrapping;
{ // GGX-blurred copies of the sky, stacked in one texture
  const m = fs(EQ + `uniform sampler2D sky;uniform float r;void main(){vec3 n=eqd(u);if(r<.01){gl_FragColor=vec4(min(textureLod(sky,eq(n),1.).rgb,vec3(${SC})),1.);return;}
  vec3 up=abs(n.z)<.99?vec3(0,0,1):vec3(1,0,0),t=normalize(cross(up,n)),b=cross(n,t);vec3 s=vec3(0);float w=0.;float a=r*r;
  for(int i=0;i<256;i++){float x=(float(i)+.5)/256.,p=2.39996323*float(i);float c=sqrt((1.-x)/(1.+(a*a-1.)*x)),q=sqrt(1.-c*c);vec3 h=t*q*cos(p)+b*q*sin(p)+n*c;vec3 l=2.*dot(n,h)*h-n;float k=dot(n,l);if(k>0.){float D_=a*a/(PI*pow(c*c*(a*a-1.)+1.,2.));float pdf=D_*.25+1e-4;float lod=.5*log2(${(sw * sh).toFixed(1)}/(256.*pdf*4.*PI))+1.;s+=min(textureLod(sky,eq(l),max(lod,0.)).rgb,vec3(${SC}))*k;w+=k;}}gl_FragColor=vec4(s/w,1.);}`, { sky: { value: skyTex }, r: { value: 0 } });
  R.setRenderTarget(specRT); R.clear();
  RG.forEach((r, i) => { m.uniforms.r.value = r; specRT.viewport.set(0, i * SH, SW, SH); specRT.scissorTest = false; pass(m, specRT); }); specRT.viewport.set(0, 0, SW, SH * LV);
}

// ------------------------------------------------------------------ shared uniforms and shading
const V3 = (...a) => new T.Vector3(...a), depthRT = n => { const r = new T.WebGLRenderTarget(n, n, { depthBuffer: true, type: T.UnsignedByteType }); r.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); r.depthTexture.compareFunction = T.LessEqualCompare; r.depthTexture.minFilter = r.depthTexture.magFilter = T.LinearFilter; return r; };
const shA = depthRT(SM), shB = depthRT(SM), shC = depthRT(SM / 2), mirRT = new T.WebGLRenderTarget(W >> 1, H >> 1, { type: T.HalfFloatType });
const U = {
  mats: { value: matTex }, sky: { value: skyTex }, irr: { value: irr }, spec: { value: specRT.texture }, skyK: { value: D.sky ? sk : 0 }, bg: { value: V3(...D.bg) },
  smA: { value: shA.depthTexture }, smB: { value: shB.depthTexture }, smC: { value: shC.depthTexture }, mA: { value: new T.Matrix4() }, mB: { value: new T.Matrix4() }, mC: { value: new T.Matrix4() },
  sunD: { value: V3(0, 0, 1) }, sunL: { value: V3(0, 0, 0) }, sunC: { value: V3(0, 0, 0) }, skyD: { value: V3(0, 0, 1) }, tx: { value: V3() }, bias: { value: V3() },
  nA: { value: 0 }, aP: { value: Array.from({ length: 4 }, () => V3()) }, aD: { value: Array.from({ length: 4 }, () => V3()) }, aC: { value: Array.from({ length: 4 }, () => V3()) },
  fogMin: { value: V3() }, fogMax: { value: V3() }, fogC: { value: V3() }, fogD: { value: 0 }, mir: { value: mirRT.texture }, res: { value: new T.Vector2(W, H) }, clipZ: { value: -1e9 }, aoK: { value: AOK }
};
const NOISE = `
float h1(vec3 p){uvec3 q=uvec3(ivec3(p)+ivec3(1<<20));uint n=q.x*1597334677u^q.y*3812015801u^q.z*2798796415u;n=(n^(n>>15))*2246822519u;n^=n>>13;return float(n&0xffffffu)/16777215.;}
float vn(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p,int o,float r,float px){float s=0.,a=1.,t=0.;for(int i=0;i<o;i++){float k=clamp(1.5-px*2.,0.,1.);s+=a*mix(.5,vn(p),k);t+=a;a*=r;p=p*2.+17.3;px*=2.;}return clamp((s/t-.5)*.7+.5,0.,1.);}
`;
const SHADE = EQ + NOISE + `
uniform sampler2D mats,sky,irr,spec,mir;uniform highp sampler2DShadow smA,smB,smC;uniform mat4 mA,mB,mC;uniform vec3 sunD,sunL,sunC,skyD,bg,tx,bias,fogMin,fogMax,fogC;uniform float skyK,fogD,clipZ,aoK;uniform vec2 res;
uniform int nA;uniform vec3 aP[4],aD[4],aC[4];
vec3 envI(vec3 n){return skyK>0.?texture(irr,eq(n)).rgb*skyK*.93:bg;}
vec3 lvl(vec2 e,float l){return textureLod(spec,vec2(e.x,(l+clamp(e.y,.5/${SH}.,1.-.5/${SH}.))/${LV}.),0.).rgb;}
vec3 envS(vec3 d,float r){if(skyK<=0.)return bg;float R_[${LV}]=float[](${RG.map(x => x.toFixed(3)).join(',')});float l=0.;for(int i=0;i<${LV - 1};i++)if(r>=R_[i])l=float(i)+clamp((r-R_[i])/(R_[i+1]-R_[i]),0.,1.);vec2 e=eq(d);float a=floor(l);return mix(lvl(e,a),lvl(e,min(a+1.,${LV - 1}.)),l-a)*skyK;}
float pcf(highp sampler2DShadow s,vec3 c,float t){float v=0.;for(int i=0;i<4;i++){float a=float(i)*1.5708+.6;v+=texture(s,vec3(c.xy+vec2(cos(a),sin(a))*t,c.z));}return v*.25;}
float shSun(vec3 p,vec3 n){float k=1.-clamp(dot(n,sunD),0.,1.);vec3 a=(mA*vec4(p+n*bias.x*(1.+2.*k),1.)).xyz;vec3 e=abs(a-.5);if(max(e.x,e.y)<.49&&e.z<.5)return pcf(smA,a,tx.x);a=(mB*vec4(p+n*bias.y*(1.+2.*k),1.)).xyz;e=abs(a-.5);if(max(e.x,e.y)<.49&&e.z<.5)return pcf(smB,a,tx.y);return 1.;}
float shSky(vec3 p,vec3 n){vec3 a=(mC*vec4(p+n*bias.z*2.,1.)).xyz;vec3 e=abs(a-.5);float f=smoothstep(.5,.4,max(e.x,e.y));if(f<=0.||e.z>.5)return 1.;return mix(1.,pcf(smC,a,tx.z*1.5),f);}
vec3 ab(vec3 F,float r,float nv){vec4 c0=vec4(-1.,-.0275,-.572,.022),c1=vec4(1.,.0425,1.04,-.04),q=r*c0+c1;float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;vec2 t=vec2(-1.04,1.04)*a+q.zw;return F*t.x+t.y;}
float ggx(vec3 n,vec3 v,vec3 l,float r,out float vh){vec3 h=normalize(v+l);float a=max(r*r,.002),a2=a*a,nh=max(dot(n,h),0.),nl=max(dot(n,l),1e-3),nv=max(dot(n,v),1e-3);vh=max(dot(v,h),0.);float d=nh*nh*(a2-1.)+1.;return a2/(PI*d*d)*.5/(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2));}
vec3 fogit(vec3 c,vec3 p){if(fogD<=0.)return c;vec3 o=cameraPosition,d=p-o;float L=length(d);d/=L;vec3 a=(fogMin-o)/d,b=(fogMax-o)/d,lo=min(a,b),hi=max(a,b);float t0=max(max(lo.x,lo.y),max(lo.z,0.)),t1=min(min(hi.x,hi.y),min(hi.z,min(L,140.)));float s=max(t1-t0,0.);float T_=exp(-fogD*s);float c_=dot(d,sunD),g=.55;float ph=(1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*c_,1.5));return c*T_+(1.-T_)*fogC*(sunL*ph+envI(vec3(0,0,1))*.45);}
vec3 bump(vec3 n,vec3 p,float h){vec3 a=dFdx(p),b=dFdy(p);vec3 r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}
`;
const VERT = `attribute float mid;varying vec3 wp,op,vn_;flat varying int vm;uniform mat4 vp;
#include <batching_pars_vertex>
void main(){
#include <batching_vertex>
op=position;vec4 w=batchingMatrix*vec4(position,1.);wp=w.xyz;mat3 m=mat3(batchingMatrix);vec3 s=vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));vn_=m*(normal/max(s,vec3(1e-9)));vm=int(mid+.5);gl_Position=projectionMatrix*viewMatrix*w;}`;
const FRAG = SHADE + `varying vec3 wp,op,vn_;flat varying int vm;
void main(){
 vec4 A0=texelFetch(mats,ivec2(0,vm),0),A1=texelFetch(mats,ivec2(1,vm),0);vec3 em=texelFetch(mats,ivec2(2,vm),0).rgb;int t=int(A1.z+.5);
 if(wp.z<clipZ)discard;bool fr=gl_FrontFacing;if(t==6&&!fr)discard;
 vec3 V=normalize(cameraPosition-wp),n=normalize(vn_);if(!fr)n=-n;vec3 c=A0.rgb;float r=A0.a,me=A1.x,sp=A1.y,coat=0.;vec3 gn=n;
#ifndef GLASS
 float px=length(fwidth(op));
 if(t==1||t==2||t==3){float big=fb(op*.35,5,.6,px*.35),mid_=fb(op*5.,5,.65,px*5.);float amt=t==1?.10:t==2?.04:.38;c=mix(c*(1.-amt),min(vec3(1.),c*(1.+amt)+.01*amt),big*.55+mid_*.45);float ra=t==3?.18:.10;r=clamp(r-.5*ra+mid_*ra,0.,1.);
  if(t==1){float low=clamp(1.-op.z/1.1,0.,1.);float d=clamp(pow(low,1.6)*mid_*1.7*.55,0.,1.);c=mix(c,vec3(.17,.125,.085),d);r=clamp(r+d*.6,0.,1.);coat=.5;}
  if(t==3){float h=fb(op*14.,5,.7,px*14.)+mid_*.6;n=normalize(mix(n,bump(n,wp,h*.03),.05*clamp(1.4-px*20.,0.,1.)));}}
 else if(t==5){n=normalize(mix(n,bump(n,wp,fb(op*90.,2,.6,px*90.)*.01),.16));}
#endif
 float nv=max(dot(n,V),.02),vs=shSky(wp,gn),w=max(dot(gn,skyD),0.),ao=1.-aoK*(1.-vs)*w*2.;
 vec3 F0=mix(vec3(.08*sp),c,me),dc=c*(1.-me),Rf=reflect(-V,n);
 vec3 I=envI(n);if(t==4){I=mix(I,envI(normalize(n+V)),.35);}
 float so=clamp(1.-(1.-ao)*.8,0.,1.);
 vec3 L=dc*I*ao+envS(Rf,r)*ab(F0,r,nv)*so;
 float nl=dot(n,sunD),wr=t==4?.25:0.,dl=max((nl+wr)/(1.+wr),0.);float sh=nl>-wr?shSun(wp,gn):0.,vh;
 if(dl>0.){float g=ggx(n,V,sunD,max(r,.045),vh);vec3 F=F0+(1.-F0)*pow(1.-vh,5.);L+=sunL*sh*(dc/PI*dl+(nl>0.?g*F*nl:vec3(0.)));
  if(coat>0.&&nl>0.){float g2=ggx(gn,V,sunD,.08,vh);L+=sunL*sh*coat*min(g2,60.)*(.04+.96*pow(1.-vh,5.))*nl;}}
 if(coat>0.){float f=coat*(.04+.96*pow(1.-max(dot(gn,V),0.),5.));L=L*(1.-f)+envS(reflect(-V,gn),.06)*f*so;}
 for(int i=0;i<nA;i++){vec3 q=aP[i]-wp;float d2=dot(q,q);q/=sqrt(d2);float k=max(dot(n,q),0.)*max(dot(aD[i],-q),0.)/max(d2,.05);if(k>0.){float g=ggx(n,V,q,max(r,.3),vh);L+=aC[i]*k*(dc/PI+g*F0);}}
 if(t==7){vec3 g_=vec3(vn(op*3.1)-.5,vn(op*3.1+40.)-.5,0.)+.6*vec3(vn(op*9.)-.5,vn(op*9.+40.)-.5,0.);n=normalize(n+g_*.16);nv=max(dot(n,V),.02);vec2 u=gl_FragCoord.xy/res;vec3 M_=mix(texture(mir,u+g_.xy*vec2(.05,.09)).rgb,envS(reflect(-V,n),.05),.4);float f=.04+.96*pow(1.-nv,5.);f=min(1.,f*2.3+.05);L=dc*I*ao+M_*f;}
 L+=em;
#ifdef GLASS
 float fc=1.-nv;fc=pow(fc,.35<.5?2.*.35:.5/(1.-.35));float a=mix(.30,.9,clamp(fc,0.,1.));gl_FragColor=vec4(fogit(L,wp),a);
#else
 gl_FragColor=vec4(min(fogit(L,wp),vec3(400.)),1.);
#endif
}`;
const matMain = new T.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG, side: T.DoubleSide });
const matGlass = new T.ShaderMaterial({ uniforms: U, defines: { GLASS: 1 }, vertexShader: VERT, fragmentShader: FRAG, side: T.FrontSide, transparent: true, depthWrite: false });
const matDepth = new T.ShaderMaterial({ uniforms: { mats: U.mats }, side: T.DoubleSide, colorWrite: false, vertexShader: `attribute float mid;uniform sampler2D mats;
#include <batching_pars_vertex>
void main(){
#include <batching_vertex>
float t=texelFetch(mats,ivec2(1,int(mid+.5)),0).z;gl_Position=(t>5.5&&t<7.5)?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*batchingMatrix*vec4(position,1.);}`, fragmentShader: 'void main(){gl_FragColor=vec4(1.);}' });

// ------------------------------------------------------------------ batches: everything opaque is one draw call, glass another
const scene = new T.Scene(), M4 = new T.Matrix4(), Pp = V3(), Qq = new T.Quaternion(), Ss = V3(), Q2 = new T.Quaternion();
// Places sit up to kilometres apart: draw relative to an origin near the camera, or float rounding makes thin layers (sign text) flicker
const OR = [0, 0]; const rel = v => { v.x -= OR[0]; v.y -= OR[1]; return v; };
function batch(which, mat) {
  let nv = 0, ni = 0; const need = new Set(); for (const g of [...D.stat, ...D.move]) need.add(g); for (const g of aG) if (g >= 0) need.add(g);
  const ids = [...need].filter(i => i >= 0 && geos[i][which]); ids.forEach(i => { nv += geos[i][which].attributes.position.count; ni += geos[i][which].index.count; });
  if (!ids.length) return null; const B = new T.BatchedMesh(ns + nm + nf, nv, ni, mat); B.frustumCulled = false; B.sortObjects = false; B.perObjectFrustumCulled = true; const map = new Map(ids.map(i => [i, B.addGeometry(geos[i][which])]));
  const inst = { B, st: [], mv: [], fl: [], map };
  D.stat.forEach((g, i) => { if (map.has(g)) { const k = B.addInstance(map.get(g)); inst.st.push([k, i]); } });
  inst.place = () => inst.st.forEach(([k, i]) => { rel(Pp.fromArray(aS, i * 10)); Qq.fromArray(aS, i * 10 + 3); Ss.fromArray(aS, i * 10 + 7); B.setMatrixAt(k, M4.compose(Pp, Qq, Ss)); }); inst.place();
  inst.mv = D.move.map(g => map.has(g) ? B.addInstance(map.get(g)) : -1); const any = map.values().next().value;
  for (let i = 0; i < nf; i++) { let h = false; for (let f = 0; f < F1 && !h; f++) h = map.has(aG[f * nf + i]); inst.fl.push(h ? B.addInstance(any) : -1); }
  scene.add(B); return inst;
}
const BA = batch(0, matMain), BG = batch(1, matGlass), batches = [BA, BG].filter(Boolean); if (BG) BG.B.renderOrder = 2;
const tris = [...D.stat, ...D.move].reduce((a, g) => a + (geos[g]?.[2] || 0), 0);
function pose(f, u) {       // u in 0..1 between frame f and f+1
  const a = f * nm, b = (f + 1) * nm;
  for (let i = 0; i < nm; i++) {
    const v = aV[a + i] > 0; let has = false;
    if (v) { const p = (a + i) * 10; Pp.fromArray(aM, p); Qq.fromArray(aM, p + 3); Ss.fromArray(aM, p + 7); if (u > 0 && aV[b + i] > 0) { const q = (b + i) * 10; Pp.x += (aM[q] - Pp.x) * u; Pp.y += (aM[q + 1] - Pp.y) * u; Pp.z += (aM[q + 2] - Pp.z) * u; Qq.slerp(Q2.fromArray(aM, q + 3), u); Ss.x += (aM[q + 7] - Ss.x) * u; Ss.y += (aM[q + 8] - Ss.y) * u; Ss.z += (aM[q + 9] - Ss.z) * u; } rel(Pp); M4.compose(Pp, Qq, Ss); }
    for (const X of batches) { const k = X.mv[i]; if (k < 0) continue; X.B.setVisibleAt(k, v); if (v) X.B.setMatrixAt(k, M4); }
  }
  for (let i = 0; i < nf; i++) { const g = aG[f * nf + i], p = (f * nf + i) * 10; for (const X of batches) { const k = X.fl[i]; if (k < 0) continue; const h = X.map.get(g); X.B.setVisibleAt(k, h !== undefined); if (h !== undefined) { X.B.setGeometryIdAt(k, h); rel(Pp.fromArray(aF, p)); Qq.fromArray(aF, p + 3); Ss.fromArray(aF, p + 7); X.B.setMatrixAt(k, M4.compose(Pp, Qq, Ss)); } } }
}

// ------------------------------------------------------------------ smoke, dust, steam: camera-facing puffs, far to near
const PG = new T.InstancedBufferGeometry(); PG.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); PG.setIndex([0, 1, 2, 0, 2, 3]);
const pA = new T.InstancedBufferAttribute(new Float32Array(Math.max(1, np) * 4), 4), pB = new T.InstancedBufferAttribute(new Float32Array(Math.max(1, np) * 4), 4), pC = new T.InstancedBufferAttribute(new Float32Array(Math.max(1, np)), 1); PG.setAttribute('pa', pA); PG.setAttribute('pb', pB); PG.setAttribute('pc', pC);
const puffM = new T.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, vertexShader: `attribute vec4 pa,pb;attribute float pc;varying vec3 wp;varying vec2 q;varying vec4 pc_;varying float rn;void main(){q=position.xy;pc_=pb;rn=pc;vec3 z=normalize(cameraPosition-pa.xyz),x=normalize(cross(vec3(0,0,1),z)),y=cross(z,x);wp=pa.xyz+(x*q.x+y*q.y)*pa.w;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
  fragmentShader: SHADE + `varying vec3 wp;varying vec2 q;varying vec4 pc_;varying float rn;void main(){float l=length(q);if(l>=1.||wp.z<clipZ)discard;float f=pow(1.-l,1.3),n=fb(vec3(q,0.)*1.7+rn*68.,6,.5,0.);float a=clamp(f*clamp((n-.22)*2.6,0.,1.)*pc_.a,0.,1.);vec3 z=normalize(cameraPosition-wp);float s=shSun(wp,sunD);vec3 c=pc_.rgb*(envI(z)+sunL*s*max(dot(z,sunD),0.)/PI+.18);gl_FragColor=vec4(fogit(c,wp),a);}` });
const puffs = new T.Mesh(PG, puffM); puffs.frustumCulled = false; puffs.renderOrder = 3; scene.add(puffs);
const rnd = D.puffs.map((_, i) => (Math.sin(i * 127.1 + 3.3) * 43758.5453) % 1 + 1);
function posePuffs(f, u, eye) {
  const L = []; for (let i = 0; i < np; i++) { const p = (f * np + i) * 5, q = ((f + 1) * np + i) * 5, k = u > 0 && aP[q + 3] > 0 ? u : 0; if (aP[p + 3] <= 0) continue; const v = [0, 1, 2, 3, 4].map(j => aP[p + j] + (aP[q + j] - aP[p + j]) * k); v[0] -= OR[0]; v[1] -= OR[1]; L.push([(v[0] - eye.x) ** 2 + (v[1] - eye.y) ** 2 + (v[2] - eye.z) ** 2, i, v]); }
  L.sort((a, b) => b[0] - a[0]); L.forEach(([, i, v], k) => { const P = D.puffs[i]; pA.setXYZW(k, v[0], v[1], v[2], v[3]); pB.setXYZW(k, ...P.c, v[4] * (D.dens[P.k] ?? 1)); pC.setX(k, rnd[i]); });
  PG.instanceCount = L.length; puffs.visible = L.length > 0; pA.needsUpdate = pB.needsUpdate = pC.needsUpdate = true;
}

// ------------------------------------------------------------------ passes
const cam = new T.PerspectiveCamera(60, W / H, .03, 3000), ocam = new T.OrthographicCamera(-1, 1, 1, -1, .1, 400), mcam = new T.PerspectiveCamera(); [cam, ocam, mcam].forEach(c => { c.matrixAutoUpdate = false; });
const BIAS = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
function shadow(target, dir, c, rad, mat, tex) {
  const up = Math.abs(dir.z) > .95 ? V3(1, 0, 0) : V3(0, 0, 1), far = rad * 2 + 120; M4.lookAt(dir, V3(), up); const q = new T.Quaternion().setFromRotationMatrix(M4), x = V3(1, 0, 0).applyQuaternion(q), y = V3(0, 1, 0).applyQuaternion(q), st = rad * 2 / target.width;
  const p = c.clone(); p.addScaledVector(x, Math.round(p.dot(x) / st) * st - p.dot(x)).addScaledVector(y, Math.round(p.dot(y) / st) * st - p.dot(y)).addScaledVector(dir, far / 2);
  ocam.left = ocam.bottom = -rad; ocam.right = ocam.top = rad; ocam.far = far; ocam.updateProjectionMatrix(); ocam.matrixWorld.compose(p, q, V3(1, 1, 1)); ocam.matrixWorldInverse.copy(ocam.matrixWorld).invert(); ocam.matrix.copy(ocam.matrixWorld); ocam.matrixWorldAutoUpdate = false;
  if (BG) BG.B.visible = false; const pv = puffs.visible; puffs.visible = false; bgM.visible = false; BA.B.material = matDepth; R.setRenderTarget(target); R.clear(); R.render(scene, ocam); BA.B.material = matMain; if (BG) BG.B.visible = true; puffs.visible = pv; bgM.visible = true;
  mat.multiplyMatrices(BIAS, ocam.projectionMatrix).multiply(ocam.matrixWorldInverse); return st;
}
const bgM = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: { ...U, ipv: { value: new T.Matrix4() } }, depthWrite: false, vertexShader: 'varying vec4 q;uniform mat4 ipv;void main(){vec4 a=ipv*vec4(position.xy,1.,1.);q=a;gl_Position=vec4(position.xy,1.,1.);}', fragmentShader: SHADE + 'varying vec4 q;void main(){vec3 d=normalize(q.xyz/q.w-cameraPosition);vec3 c=skyK>0.?textureLod(sky,eq(d),0.).rgb*skyK:bg;gl_FragColor=vec4(min(fogit(c,cameraPosition+d*2000.),vec3(400.)),1.);}' })); bgM.frustumCulled = false; bgM.renderOrder = -1; scene.add(bgM);
const hdr = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, magFilter: T.LinearFilter, minFilter: T.LinearFilter }), acc = rt(W, H, T.FloatType);
for (const r of [hdr, mirRT]) r.depthTexture = new T.DepthTexture(r.width, r.height, T.FloatType);     // the default 16-bit depth let surfaces 1 cm apart fight
const addM = fs('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(60.))*k,k);}', { a: { value: hdr.texture }, k: { value: 1 } }, { transparent: true, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor });
const ML = 7, dn = [], up = []; for (let i = 1; i <= ML; i++) { dn.push(rt(W >> i, H >> i)); up.push(rt(W >> i, H >> i)); }
const dnM = fs(`uniform sampler2D a;uniform vec2 t;uniform float th;void main(){vec3 s=vec3(0);float w=0.;for(int y=-1;y<=2;y++)for(int x=-1;x<=2;x++){vec2 o=(vec2(x,y)-.5);float k=(abs(o.x)<1.?3.:1.)*(abs(o.y)<1.?3.:1.);s+=k*texture2D(a,u+o*t).rgb;w+=k;}s/=w;if(th>0.){float l=max(s.r,max(s.g,s.b));s*=max(l-th,0.)/max(l,1e-4);s=min(s,vec3(20.));}gl_FragColor=vec4(s,1.);}`, { a: { value: null }, t: { value: new T.Vector2() }, th: { value: 0 } });
const upM = fs(`uniform sampler2D a,b;uniform vec2 t;uniform float k;void main(){vec3 s=vec3(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)s+=(2.-abs(float(x)))*(2.-abs(float(y)))*texture2D(b,u+vec2(x,y)*t).rgb;gl_FragColor=vec4(mix(texture2D(a,u).rgb,s/16.,k),1.);}`, { a: { value: null }, b: { value: null }, t: { value: new T.Vector2() }, k: { value: .7 } });
const LT = D.lut, lut3 = new T.Data3DTexture(new Uint8Array(lb), LT, LT, LT); lut3.minFilter = lut3.magFilter = T.LinearFilter; lut3.unpackAlignment = 1; lut3.needsUpdate = true;
const outM = fs(`uniform sampler2D a,b;uniform highp sampler3D lut;uniform float bk;void main(){vec3 c=texture2D(a,u).rgb+bk*texture2D(b,u).rgb;vec3 x=clamp((log2(max(c,vec3(1e-5)))+10.)/16.,0.,1.);gl_FragColor=vec4(texture(lut,x*${((LT - 1) / LT).toFixed(6)}+${(.5 / LT).toFixed(6)}).rgb,1.);}`, { a: { value: acc.texture }, b: { value: up[0].texture }, lut: { value: lut3 }, bk: { value: +(Q.get('bloom') || .55) } });

const NEAR = .1, hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const lights = D.lights.map(l => { const m = new T.Matrix4().set(...l.m), d = V3(0, 0, 1).transformDirection(m), p = V3().setFromMatrixPosition(m); return { ...l, d, p, col: V3(...l.c) }; });
const fog = D.fog[0]; const emK = Object.keys(D.emis);
window.renderFrame = async function (f, save = true) {
  const t0 = performance.now(); f = Math.min(N - 1, f); const isCut = D.cuts.includes(f + 1), c0 = D.cam[f], c1 = isCut ? c0 : D.cam[f + 1]; R.setClearColor(0, 0);
  { const ox = Math.round(c0[0] / 50) * 50, oy = Math.round(c0[1] / 50) * 50; if (ox !== OR[0] || oy !== OR[1]) { OR[0] = ox; OR[1] = oy; batches.forEach(b => b.place()); } }
  emK.forEach(k => { let e = D.emis[k][f]; if (e < 0) e = 0; setEm(+k, e); }); matTex.needsUpdate = true;
  const on = lights.filter((_, i) => D.lvis[f][i]), sun = on.find(l => l.k === 'SUN'), ar = on.filter(l => l.k !== 'SUN').map(l => [l, l.p.distanceTo(V3(...c0))]).filter(a => a[1] < 80).sort((a, b) => a[1] - b[1]).slice(0, 4);
  U.sunL.value.copy(sun ? sun.col : V3()).multiplyScalar(sun ? sun.e : 0); U.nA.value = ar.length;
  ar.forEach(([l], i) => { rel(U.aP.value[i].copy(l.p)); U.aD.value[i].copy(l.d).negate(); U.aC.value[i].copy(l.col).multiplyScalar(l.e / Math.PI); });
  U.fogD.value = 0; if (fog && Math.hypot(c0[0] - fog.at[0], c0[1] - fog.at[1]) < 500) { U.fogD.value = fog.d; U.fogC.value.set(...fog.c); rel(U.fogMin.value.set(fog.at[0] - fog.dim[0] / 2, fog.at[1] - fog.dim[1] / 2, fog.at[2])); rel(U.fogMax.value.set(fog.at[0] + fog.dim[0] / 2, fog.at[1] + fog.dim[1] / 2, fog.at[2] + fog.dim[2])); }
  let liq = -1; D.mats.forEach((m, i) => { if (m.t === 'liquid') liq = i; }); 
  R.setRenderTarget(acc); R.clear();
  for (let s = 0; s < S; s++) {
    const u = SHUT * (s + .5) / S, jx = hal(s + 1, 2) - .5, jy = hal(s + 1, 3) - .5, h5 = hal(s + 1, 5), h7 = hal(s + 1, 7);
    pose(f, u);
    Pp.set(c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u, c0[2] + (c1[2] - c0[2]) * u); rel(Pp); Qq.set(c0[3], c0[4], c0[5], c0[6]).slerp(Q2.set(c1[3], c1[4], c1[5], c1[6]), u); const eye = Pp.clone(), q = Qq.clone(), lens = c0[7] + (c1[7] - c0[7]) * u;
    const X = V3(1, 0, 0).applyQuaternion(q), Y = V3(0, 1, 0).applyQuaternion(q), Z = V3(0, 0, -1).applyQuaternion(q), hh = NEAR * 12 / lens, hw = hh * W / H; let ox = 0, oy = 0; const fd = c0[8];
    if (fd > 0 && c0[9] < 60) { const ap = lens / 1000 / c0[9] / 2, r = Math.sqrt(h5) * ap, a = h7 * 6.2832; ox = r * Math.cos(a); oy = r * Math.sin(a); }
    eye.addScaledVector(X, ox).addScaledVector(Y, oy); const sx = 2 * hw * jx / W - ox * NEAR / (fd || 1), sy = 2 * hh * jy / H - oy * NEAR / (fd || 1);
    cam.projectionMatrix.makePerspective(-hw + sx, hw + sx, hh + sy, -hh + sy, NEAR, 2500); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.matrixWorld.compose(eye, q, V3(1, 1, 1)); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); cam.matrix.copy(cam.matrixWorld); cam.matrixWorldAutoUpdate = false;
    const fwd = V3(Z.x, Z.y, 0).normalize(), ce = eye.clone().addScaledVector(fwd, 11), cf = eye.clone().addScaledVector(fwd, 70); ce.z = Math.max(0, Math.min(eye.z, 1.5)); cf.z = 0;
    if (sun) { const a = Math.sqrt(h5) * Math.max(sun.ang, .038) / 2, b = h7 * 6.2832, up = V3(0, 0, 1), t = up.clone().cross(sun.d).normalize(), w = sun.d.clone().cross(t); const d = sun.d.clone().addScaledVector(t, a * Math.cos(b)).addScaledVector(w, a * Math.sin(b)).normalize(); U.sunD.value.copy(d);
      U.bias.value.x = shadow(shA, d, ce, 16, U.mA.value) * 1.2; U.tx.value.x = .9 / shA.width; U.bias.value.y = shadow(shB, d, cf, 90, U.mB.value) * 1.2; U.tx.value.y = .7 / shB.width; }
    { const z = (s + .5) / S, a = s * 2.399963, r = Math.sqrt(1 - z * z); U.skyD.value.set(r * Math.cos(a), r * Math.sin(a), z); U.bias.value.z = shadow(shC, U.skyD.value, ce, 18, U.mC.value) * 1.0; U.tx.value.z = 1 / shC.width; }
    posePuffs(f, u, eye);
    const setBg = c => bgM.material.uniforms.ipv.value.copy(c.matrixWorld).multiply(c.projectionMatrixInverse);
    if (liq >= 0 && window.liqOn(f)) {       // planar reflection for the leaks
      const m = new T.Matrix4().makeScale(1, 1, -1).setPosition(0, 0, .09); mcam.projectionMatrix.copy(cam.projectionMatrix); mcam.projectionMatrixInverse.copy(cam.projectionMatrixInverse); mcam.matrixWorld.multiplyMatrices(m, cam.matrixWorld); mcam.matrixWorldInverse.copy(mcam.matrixWorld).invert(); mcam.matrix.copy(mcam.matrixWorld); mcam.matrixWorldAutoUpdate = false;
      U.clipZ.value = .075; setBg(mcam); U.mir.value = null; R.setRenderTarget(mirRT); R.clear(); R.render(scene, mcam); U.mir.value = mirRT.texture; U.clipZ.value = -1e9; }
    setBg(cam); R.setRenderTarget(hdr); R.clear(); R.render(scene, cam); addM.uniforms.k.value = 1 / S; pass(addM, acc);
  }
  let src = acc.texture, w = W, h = H; for (let i = 0; i < ML; i++) { dnM.uniforms.a.value = src; dnM.uniforms.t.value.set(1 / w, 1 / h); dnM.uniforms.th.value = i ? 0 : .9; pass(dnM, dn[i]); src = dn[i].texture; w = dn[i].width; h = dn[i].height; }
  let b = dn[ML - 1].texture, bw = dn[ML - 1]; for (let i = ML - 2; i >= 0; i--) { upM.uniforms.a.value = dn[i].texture; upM.uniforms.b.value = b; upM.uniforms.t.value.set(1 / bw.width, 1 / bw.height); pass(upM, up[i]); b = up[i].texture; bw = up[i]; }
  R.setRenderTarget(null); pass(outM, null); const gl = R.getContext(), px = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t1 = performance.now();
  if (save) { const bl = await new Promise(r => cv.toBlob(r, 'image/jpeg', .95)); await fetch('/save?f=' + (f + 1), { method: 'POST', body: bl }); }
  return [Math.round(t1 - t0), Math.round(performance.now() - t1)];
};
const liqG = new Set(); D.geo.forEach(([off, nv], i) => { if (off < 0) return; const m = new DataView(gb, off, 20).getUint16(18, true); if (D.mats[m].t === 'liquid') liqG.add(i); });
const liqI = D.move.map((g, i) => liqG.has(g) ? i : -1).filter(i => i >= 0); window.liqOn = f => liqI.some(i => aV[f * nm + i] > 0);
const dbg = R.getContext().getExtension('WEBGL_debug_renderer_info');
window.INFO = { frames: N, tris, gpu: dbg ? R.getContext().getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', multidraw: !!R.getContext().getExtension('WEBGL_multi_draw'), objects: ns + nm, mats: MH };
for (const r of [shA, shB, shC, mirRT]) { R.setRenderTarget(r); R.setClearColor(0, 0); R.clear(); }      // stories without a sun lamp or a spill never draw these: they must still exist
window.READY = true;
