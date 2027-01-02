// Native three.js film renderer. Every frame = N full renders at slightly different times, lens points, pixel offsets and sun points, averaged:
// that one trick gives real motion blur, depth of field, soft shadows and anti-aliasing. Each pass adds SSAO + one-bounce GI, screen-space reflections,
// light shafts, aerial haze and ink lines; then bloom, lens and colour grade.
import * as T from 'three';
export const rnd = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

// ---------- tileable noise: R soft fbm, G fine grain, B crack network, A streaky blotches
function noiseTex(n = 512) {
  const lat = (p, s) => { const r = rnd(s), g = new Float32Array(p * p).map(() => r()); return (x, y) => { const X = Math.floor(x), Y = Math.floor(y); let u = x - X, v = y - Y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const G = (i, j) => g[((j % p + p) % p) * p + (i % p + p) % p]; return mix(mix(G(X, Y), G(X + 1, Y), u), mix(G(X, Y + 1), G(X + 1, Y + 1), u), v); }; };
  const O = [4, 8, 16, 32, 64, 128].map((p, i) => lat(p, 11 + i)), F = [64, 128, 256].map((p, i) => lat(p, 31 + i)), W = [6, 12, 48].map((p, i) => lat(p, 51 + i)), r = rnd(5), c = 9, P = Array.from({ length: c * c }, () => [r(), r()]), d = new Uint8Array(n * n * 4);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const u = i / n, v = j / n, k = (j * n + i) * 4; let a = 0, w = .5; O.forEach((o, q) => { const p = 4 << q; a += w * o(u * p, v * p); w *= .5; }); a /= .984;
    const g = F[0](u * 64, v * 64) * .25 + F[1](u * 128, v * 128) * .35 + F[2](u * 256, v * 256) * .4, wx = u + (O[2](u * 16, v * 16) - .5) * .06, wy = v + (O[2](v * 16, u * 16) - .5) * .06, cx = Math.floor(wx * c), cy = Math.floor(wy * c); let d1 = 9, d2 = 9;
    for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { const X = cx + x, Y = cy + y, q = P[((Y % c + c) % c) * c + (X % c + c) % c], D = Math.hypot(X + q[0] - wx * c, Y + q[1] - wy * c); if (D < d1) { d2 = d1; d1 = D; } else if (D < d2) d2 = D; }
    d[k] = a * 255; d[k + 1] = g * 255; d[k + 2] = clamp((d2 - d1) * 2.2) * 255; d[k + 3] = clamp((W[0](u * 6, v * 6) * .5 + W[1](u * 12, v * 12) * .3 + W[2](u * 48, v * 48) * .2 - .5) * 2 + .5) * 255; }
  const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export const NOISE = { value: null }, TIME = { value: 0 }, SUN = { value: new T.Vector3(.52, .40, -.56).normalize() };
export const GLSL = `uniform sampler2D uNoise; uniform float uTime;
vec4 tri(vec3 p, vec3 n){ n=abs(n); n=pow(n,vec3(4.)); n/=(n.x+n.y+n.z); return texture2D(uNoise,p.zy)*n.x+texture2D(uNoise,p.xz)*n.y+texture2D(uNoise,p.xy)*n.z; }`;
const CRUSH = `uniform vec4 uCrush; // k, end x, length (signed), depth
vec3 crush(vec3 p){ float s=sign(uCrush.z), a=clamp(1.-abs(uCrush.y-p.x)/abs(uCrush.z),0.,1.)*uCrush.x; if(a<=0.) return p;
 float n=sin(p.y*5.3+p.z*3.1)*.5+sin(p.z*7.7-p.y*2.3+1.)*.35+sin(p.x*11.+p.y*4.)*.25; p.x-=s*uCrush.w*a*(.8+.38*n); p.y+=a*(.17*sin(p.x*7.+p.z*2.)+.12*n)-a*a*.1; p.z+=a*.12*sin(p.x*9.+p.y*6.)*(1.+.3*n)+sign(p.z)*a*.09; return p; }`;
T.ShaderChunk.dithering_pars_fragment += `\nlayout(location=1) out highp vec4 gNR; uniform float uInk;`;
T.ShaderChunk.dithering_fragment += `\n gNR=vec4(normal, roughnessFactor*.98+uInk*2.); gl_FragColor.a=1.;`;
// mat({color,rough,metal, frag: GLSL on (vec3 alb, float rgh, float hgt, float mtl) using vO = object point, vW = world point, N = noise at vO; bump; dirt; ink; vert; crush: {value:Vector4}})
// LOOK.shine = 1 (set before building a scene): cleaner paint, clear coat on everything hard, so the sky and the lamps slide over the surfaces
export const LOOK = { shine: 0 };
export function mat(o = {}) { const FL = LOOK.flat; if (FL) o = { ...o, ink: o.ink2 ?? LOOK.flatInk ?? 0, uniforms: { ...(o.uniforms || {}), ...FL }, vpars: (o.vpars || '') + ' uniform vec3 uFC,uFN; uniform float uFS;', fpars: (o.fpars || '') + ' uniform vec3 uFN; uniform float uFK;', nfrag: (o.nfrag || '') + ' normal=normalize(mix(normal,(viewMatrix*vec4(uFN,0.)).xyz,uFK));' }; if (LOOK.shine && !o.transparent && !o.alphaTest && !o.map) { o = { ...o, dirt: (o.dirt ?? 0) * .38 || undefined }; if (o.coat || o.metal || (o.rough ?? .6) <= .5) { o.coat = Math.max(o.coat ?? 0, .9); o.rough = (o.rough ?? .6) * .62; o.env = (o.env ?? 1) * 1.25; } }
  const m = new (o.coat ? T.MeshPhysicalMaterial : T.MeshStandardMaterial)({ color: o.color ?? '#fff', roughness: o.rough ?? .6, metalness: o.metal ?? 0, side: o.side ?? T.FrontSide, map: o.map ?? null, alphaTest: o.alphaTest ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1, vertexColors: !!o.vc, emissive: o.emissive ?? '#000', emissiveIntensity: o.ei ?? 1, emissiveMap: o.emissiveMap ?? null, envMapIntensity: o.env ?? 1 });
  if (o.coat) { m.clearcoat = o.coat; m.clearcoatRoughness = .06; }
  const U = { uNoise: NOISE, uTime: TIME, uInk: { value: o.ink ?? LOOK.ink ?? 1 }, uSun: SUN, ...(o.uniforms || {}) }; if (o.crush) U.uCrush = o.crush;
  const vtx = s => s.replace('#include <common>', `#include <common>\nvarying vec3 vO; varying vec3 vON; varying vec3 vW; varying float vId; ${GLSL} ${o.crush ? CRUSH : ''} ${o.vpars || ''}`)
    .replace('#include <begin_vertex>', `#include <begin_vertex>\n vO=position; vId=0.;
#ifdef USE_INSTANCING
 vId=fract(sin(dot(instanceMatrix[3].xyz,vec3(12.98,78.2,37.7)))*43758.5);
#endif
 ${o.vert || ''} ${o.crush ? 'transformed=crush(transformed);' : ''} vec4 _w=vec4(transformed,1.);
#ifdef USE_INSTANCING
 _w=instanceMatrix*_w;
#endif
 vW=(modelMatrix*_w).xyz;`).replace('#include <project_vertex>', `#include <project_vertex>${FL ? '\n{ vec3 fc=(viewMatrix*vec4(uFC,1.)).xyz, fn=normalize((viewMatrix*vec4(uFN,0.)).xyz); mvPosition.xyz-=fn*dot(mvPosition.xyz-fc,fn)*(1.-uFS); gl_Position=projectionMatrix*mvPosition; }' : ''}`);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = vtx(s.vertexShader).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n vON=objectNormal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO; varying vec3 vON; varying vec3 vW; varying float vId; uniform vec3 uSun; ${GLSL} ${o.crush ? CRUSH : ''} ${o.fpars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n vec4 N=tri(vO*${(o.scale ?? .37).toFixed(4)},vON), Nf=tri(vO*${((o.scale ?? .37) * 6.3).toFixed(4)},vON.yzx); vec3 alb=diffuseColor.rgb; float rgh=roughness, hgt=0., mtl=metalness; vec3 emi=vec3(0.);
 ${o.frag || ''}
 ${o.dirt ? `{ float d=${o.dirt.toFixed(2)}, low=smoothstep(1.7,.15,vO.y+(N.a-.5)*1.4), st=smoothstep(.55,.9,texture2D(uNoise,vec2(vO.x+vO.z*.7,vO.y*.07)*1.3).r+.12), sp=smoothstep(.62,.8,Nf.a)*.5; float dd=clamp(d*(low*.85+st*.35+sp*.35),0.,.85)*mix(.10,1.,smoothstep(.02,.35,max(alb.r,max(alb.g,alb.b)))); float sr=smoothstep(.80,.86,texture2D(uNoise,vec2(vO.x*.9+vO.y*.25,vO.y*3.1+vO.z)).a)*smoothstep(.5,.7,N.r); alb=mix(alb,alb*.45+.10,sr*.55*min(d*1.5,1.)); hgt-=sr*.0008;
 alb=mix(alb,vec3(.30,.215,.14)*(.7+.6*Nf.g),dd); rgh=mix(rgh,.92,dd); mtl*=1.-dd; hgt+=dd*.003*Nf.g; float cv=clamp(length(fwidth(vON))*1.6/(length(fwidth(vO))*30.+.02),0.,1.); alb=mix(alb,alb*1.35+.06,cv*.5*smoothstep(.35,.6,Nf.r)); }` : ''}
 diffuseColor.rgb=max(alb,vec3(0.));`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(rgh,.03,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=clamp(mtl,0.,1.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
 ${o.crush ? `{ float cm=clamp(1.-abs(uCrush.y-vO.x)/abs(uCrush.z),0.,1.)*uCrush.x; if(cm>.02){ vec3 fn=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition))); fn*=sign(dot(fn,vViewPosition)); normal=normalize(mix(normal,fn,clamp(cm*2.2,0.,.8))); } }` : ''}
 { hgt*=${(o.bump ?? 1).toFixed(3)}; vec3 px=dFdx(-vViewPosition), py=dFdy(-vViewPosition); float hx=dFdx(hgt), hy=dFdy(hgt); vec3 r1=cross(py,normal), r2=cross(normal,px); float det=dot(px,r1); vec3 g=sign(det)*(hx*r1+hy*r2); normal=normalize(abs(det)*normal-g); }
 ${o.nfrag || ''}`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance+=emi;'); };
  const key = JSON.stringify([o.frag, o.vert, o.vpars, o.fpars, o.nfrag, o.dirt, o.scale, o.bump, !!o.crush, !!FL]); m.customProgramCacheKey = () => key;
  if (o.vert || o.crush) { const d = new T.MeshDepthMaterial({ side: T.DoubleSide }); d.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = vtx(s.vertexShader); }; d.customProgramCacheKey = () => 'd' + key; m.userData.depth = d; }
  return m;
}
export const mesh = (g, m, { cast = true, recv = true, n } = {}) => { const o = n ? new T.InstancedMesh(g, m, n) : new T.Mesh(g, m); o.castShadow = cast; o.receiveShadow = recv; if (m.userData.depth) o.customDepthMaterial = m.userData.depth; o.frustumCulled = !n; return o; };

const VS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
export const SKYGLSL = `uniform sampler2D uNoise; uniform vec3 uSun; varying vec2 vUv;
float cl(vec2 p){ return texture2D(uNoise,p*.021).r*.55+texture2D(uNoise,p*.067+.3).r*.28+texture2D(uNoise,p*.19).a*.17; }
vec3 sky(vec3 d){ float h=max(d.y,0.), s=max(dot(d,uSun),0.); vec3 c=mix(vec3(.72,.83,.98),vec3(.055,.20,.66),pow(h,.42)); c=mix(c,vec3(1.35,.95,.62),exp(-h*9.)*(.30+.5*pow(s,3.))); c+=vec3(1.,.72,.42)*(pow(s,6.)*.18+pow(s,60.)*.9);
 if(d.y>.015){ vec2 p=d.xz/(d.y+.09)*3.2; float a=cl(p), b=cl(p+uSun.xz*.9), den=smoothstep(.50,.66,a+.03*sin(p.x*.4)), lit=clamp(.62+(a-b)*5.5,0.,1.25); vec3 cc=mix(vec3(.50,.58,.78),vec3(1.5,1.3,1.08),lit); c=mix(c,cc,den*smoothstep(.015,.12,d.y)*.96);
  float ci=smoothstep(.55,.8,texture2D(uNoise,vec2(p.x*.012+p.y*.03,p.y*.004)).r+.05); c=mix(c,vec3(1.1,1.08,1.05),ci*.28*smoothstep(.2,.6,d.y)); }
 if(d.y<0.) c=mix(c,vec3(.26,.22,.15),smoothstep(0.,-.12,d.y)); return c; }`;

export function engine(W, H, NS0) {
  const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H; const R = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setPixelRatio(1); R.setSize(W, H, false);
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; R.autoClear = false; NOISE.value = noiseTex();
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; qs.add(quad);
  const pass = (m, rt, clear) => { quad.material = m; R.setRenderTarget(rt); if (clear) R.clear(); R.render(qs, qc); }, SM = (fs, uniforms, o = {}) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...o });
  const RT = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, ...o });
  // sky, baked once: seen directly, used for image-based light, and for reflections
  const skyRT = RT(2048, 1024, { wrapS: T.RepeatWrapping }); skyRT.texture.mapping = T.EquirectangularReflectionMapping;
  pass(SM(SKYGLSL + `void main(){ float a=(vUv.x-.5)*6.2831853, b=(vUv.y-.5)*3.14159265; gl_FragColor=vec4(sky(vec3(cos(a)*cos(b),sin(b),sin(a)*cos(b))),1.); }`, { uNoise: NOISE, uSun: SUN }), skyRT);
  const env = new T.PMREMGenerator(R).fromEquirectangular(skyRT.texture).texture;
  const G = RT(W, H, { count: 2, depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.depthTexture = new T.DepthTexture(W, H, T.FloatType); G.textures[0].minFilter = G.textures[0].magFilter = T.LinearFilter;
  const acc = RT(W, H, { type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
  const V = v => ({ value: v }), cu = { tC: V(G.textures[0]), tN: V(G.textures[1]), tD: V(G.depthTexture), tS: V(skyRT.texture), tSh: V(null), uSM: V(new T.Matrix4()), uIP: V(new T.Matrix4()), uP: V(new T.Matrix4()), uVW: V(new T.Matrix4()), uCam: V(new T.Vector3()), uSun: SUN, uJ: V(new T.Vector4()), uRes: V(new T.Vector2(W, H)), uW: V(1), uHaze: V(new T.Vector2(.00042, .6)), uHz0: V(new T.Vector3(.40, .56, .86)), uHz1: V(new T.Vector3(1.2, .86, .56)), uNoise: NOISE };
  const comp = SM(`precision highp float; precision highp sampler2DShadow; uniform sampler2D tC,tN,tD,tS,uNoise; uniform sampler2DShadow tSh; uniform mat4 uIP,uP,uVW,uSM; uniform vec3 uCam,uSun,uHz0,uHz1; uniform vec4 uJ; uniform vec2 uRes,uHaze; uniform float uW; varying vec2 vUv;
vec3 vp(vec2 uv){ float d=texture2D(tD,uv).r; vec4 p=uIP*vec4(vec3(uv,d)*2.-1.,1.); return p.xyz/p.w; }
vec3 skyAt(vec3 d){ return texture2D(tS,vec2(atan(d.z,d.x)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/3.14159265+.5)).rgb; }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ float dz=texture2D(tD,vUv).r; vec3 col=texture2D(tC,vUv).rgb; vec4 nr=texture2D(tN,vUv); vec3 P=vp(vUv); vec3 rd=normalize(mat3(uVW)*P); float r1=fract(ign(gl_FragCoord.xy)+uJ.x), r2=fract(ign(gl_FragCoord.yx+37.)+uJ.y); float dist=length(P);
 if(dz>=1.){ { float ca=texture2D(tC,vUv).a; col=skyAt(rd)*(1.-ca)+col; }; dist=3000.; }
 else { float Tr=clamp(length(nr.xyz),0.,1.), A=(nr.a-(1.-Tr))/max(Tr,.03); float ink=step(1.5,A), rough=A-ink*2.; // Tr = how much of the surface shows through the smoke in front of it
 vec3 n=normalize(nr.xyz);
  // ambient occlusion + one bounce of colour from the surfaces around
  float occ=0.; vec3 gi=vec3(0.); float R=min(1.1,.05+dist*.12), pr=clamp(R*uP[1][1]*.5/(-P.z),.004,.22); vec2 asp=vec2(uRes.y/uRes.x,1.);
  for(int i=0;i<8;i++){ float a=(float(i)+r1)*.785398*3., q=(float(i)+r2)/8.; vec2 uv=vUv+vec2(cos(a),sin(a))*asp*pr*q*q; vec3 S=vp(uv)-P; float l=length(S); float w=max(dot(n,S/max(l,1e-4))-.12,0.)/(1.+l*l/(R*R)*2.); occ+=w; gi+=min(texture2D(tC,uv).rgb,vec3(3.))*w; }
  float ao=clamp(1.-occ/8.*2.1,0.,1.); ao=mix(1.,ao,Tr); col=col*mix(ao,1.,.12)+gi/8.*.55*col/(max(max(col.r,col.g),col.b)+.25);
  // reflections: march the depth buffer
  if(rough<.42&&Tr>.1){ vec3 jn=normalize(n+(vec3(r1,r2,fract(r1+r2))-.5)*rough*rough*1.6), v=P/dist, rf=reflect(v,jn); float F=mix(.05,1.,pow(1.-max(dot(-v,jn),0.),4.)); float st=.10+dist*.012, t=st*(.4+r1); vec3 hit=vec3(0.); float hk=0.;
   for(int i=0;i<26;i++){ vec3 q=P+rf*t; if(q.z>-.05) break; vec4 c=uP*vec4(q,1.); vec2 uv=c.xy/c.w*.5+.5; if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.) break; float z=vp(uv).z; if(z>q.z&&z-q.z<st*2.5+.35){ vec2 e=min(uv,1.-uv); hk=smoothstep(0.,.08,min(e.x,e.y)); hit=min(texture2D(tC,uv).rgb,vec3(6.)); break; } t+=st; st*=1.17; }
   col=mix(col,hit*(1.-rough),hk*F*Tr*smoothstep(.42,.1,rough)); }
  // ink: depth breaks and creases, thinner with distance
  if(ink>.5){ vec2 px=vec2(1.75)/uRes*uRes.y/1920.; float z0=P.z, k=0., nk=0.; for(int i=0;i<4;i++){ vec2 o=(i==0?vec2(1,0):i==1?vec2(0,1):i==2?vec2(.7,.7):vec2(.7,-.7))*px; float a=vp(vUv+o).z,b=vp(vUv-o).z; k=max(k,abs(a+b-2.*z0)); nk=max(nk,length(texture2D(tN,vUv+o).xyz-texture2D(tN,vUv-o).xyz)); }
   float e=max(smoothstep(.05,.16,k/(.35+dist*.10)),smoothstep(.55,1.25,nk)*.75)*smoothstep(75.,18.,dist); col=mix(col,col*.10+vec3(.004,.006,.014),e*.88*Tr*Tr); } }
 // air: haze that turns warm toward the sun, plus shafts of light through the shadow map
 float s=max(dot(rd,uSun),0.); vec3 hz=mix(uHz0,uHz1,pow(s,4.)*.75+.10); float hy=uCam.y+rd.y*min(dist,900.)*.5, f=1.-exp(-dist*uHaze.x*exp(-max(hy,0.)*.006)); if(dz<1.) col=mix(col,hz,f*.9);
 float sh=0.; for(int i=0;i<3;i++){ float t=(float(i)+r2)/3.; t=t*min(dist,38.); vec4 q=uSM*vec4(uCam+rd*t,1.); vec3 c=q.xyz/q.w; sh+=(c.x<0.||c.x>1.||c.y<0.||c.y>1.)?1.:texture(tSh,c); } col+=vec3(1.,.74,.46)*(sh/3.)*min(dist,38.)*.0011*(1.+5.*pow(s,3.))*uHaze.y;
 gl_FragColor=vec4(min(max(col,0.),vec3(24.))*uW,uW); }`, cu, { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation, transparent: true });
  const mips = [1, 2, 3, 4, 5, 6].map(i => RT(Math.max(2, W >> i), Math.max(2, H >> i))), ups = mips.map(m => RT(m.width, m.height));
  const down = SM(`uniform sampler2D t; uniform vec2 p; uniform float k; varying vec2 vUv; void main(){ vec3 c=(texture2D(t,vUv+p).rgb+texture2D(t,vUv-p).rgb+texture2D(t,vUv+p*vec2(1,-1)).rgb+texture2D(t,vUv-p*vec2(1,-1)).rgb)*.25; gl_FragColor=vec4(c,1.); }`, { t: V(null), p: V(new T.Vector2()), k: V(0) });
  const up = SM(`uniform sampler2D a,b; uniform vec2 p; varying vec2 vUv; void main(){ vec3 c=texture2D(b,vUv).rgb*4.; for(int i=0;i<4;i++){ float s=i<2?1.:-1.; vec2 o=vec2(i%2==0?1.:-1.,s)*p; c+=texture2D(b,vUv+o).rgb*1.+texture2D(b,vUv+o*vec2(1,0)).rgb+texture2D(b,vUv+o*vec2(0,1)).rgb; } gl_FragColor=vec4(texture2D(a,vUv).rgb*.55+c/16.*.75,1.); }`, { a: V(null), b: V(null), p: V(new T.Vector2()) });
  const gu = { t: V(acc.texture), b: V(null), m: V(null), uF: V(0), uRes: V(new T.Vector2(W, H)), uExp: V(1), uCA: V(0), uGlow: V(0), uSunS: V(new T.Vector3()), uTr: V(new T.Vector4(0, 0, 0, 1)) };
  const grade = SM(`uniform sampler2D t,b,m; uniform vec2 uRes; uniform float uF,uExp,uCA,uGlow; uniform vec3 uSunS; uniform vec4 uTr; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
vec2 mir(vec2 u){ return 1.-abs(1.-mod(u,2.)); }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 d=vUv-.5, u0=.5+d*uTr.w; vec3 c=vec3(texture2D(t,mir(u0+d*uCA)).r,texture2D(t,mir(u0)).g,texture2D(t,mir(u0-d*uCA)).b); if(abs(uTr.x)+abs(uTr.y)+uTr.z>.0005){ float j=h(vUv*uRes+uF)-.5; c=vec3(0.); for(int i=0;i<28;i++){ float k=(float(i)+.5+j)/28.-.5; c+=min(texture2D(t,mir(u0+uTr.xy*k-d*uTr.z*(k+.5))).rgb,vec3(6.)); } c/=28.; } vec3 bl=texture2D(b,vUv).rgb; c+=max(c-texture2D(m,vUv).rgb,-c*.5)*.16; c=mix(c,bl,.045)+max(bl-1.1,0.)*.10; c+=uGlow*(max(bl-.75,0.)*vec3(.34,.25,.18)+bl*.045);
 c*=uExp*(1.-.42*smoothstep(.35,.95,length(d*vec2(.95,1.)))); c=aces(c*.70); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,1.22); c+=(vec3(.010,.022,.060)*(1.-smoothstep(0.,.45,l))+vec3(.03,.012,-.03)*smoothstep(.5,1.,l)); c=mix(c,c*c*(3.-2.*c),.62);
 c=pow(clamp(c,0.,1.),vec3(1./2.2)); c+=(h(vUv*uRes+uF)-.5)*.022; gl_FragColor=vec4(c,1.); }`, gu);
  const scene = new T.Scene(); scene.environment = env; scene.environmentIntensity = .60; const sun = new T.DirectionalLight('#ffd6a2', 6.2), cam = new T.PerspectiveCamera(50, W / H, .12, 6000); sun.castShadow = true; const SMAP = 2048; sun.shadow.mapSize.set(SMAP, SMAP); sun.shadow.bias = -.0004; sun.shadow.normalBias = .035; scene.add(sun, sun.target);
  const c0 = new T.Color(0), rt = new T.Vector3(), upv = new T.Vector3(), fw = new T.Vector3(), jl = new T.Vector3();
  // scene changes (owner, Dec 31: "a millisecond blur or a bounce instead of abruptly switching"): about 3 frames before and 4-8 after every cut. whip = sideways blur, bounce = lands a little too close and springs back, zoom = blur towards the middle.
  // sc.transitions: false = plain cuts, or a list of kinds in cut order
  function transition(sc, f) { const L = sc.transitions ?? ['whip', 'bounce', 'zoom'], E = sc.edits ?? []; if (!L || !E.length) return [0, 0, 0, 1]; const t = f / sc.fps + 1e-4; let i = 0; for (let k = 1; k < E.length; k++) if (Math.abs(t - E[k]) < Math.abs(t - E[i])) i = k; const d = t - E[i], K = L[i % L.length], a = d < 0 ? Math.max(0, 1 + d / .10) ** 1.6 : Math.max(0, 1 - d / .14) ** 1.6, s = i % 2 ? -1 : 1, spring = d < 0 ? 0 : Math.exp(-9 * d) * Math.cos(24 * d);
    if (K === 'cut' || d < -.1 || d > .5) return [0, 0, 0, 1]; if (K === 'whip') return [s * .42 * a, .03 * a, 0, 1 - .05 * a]; if (K === 'bounce') return [0, .10 * a, .06 * a, d < 0 ? 1 - .10 * a : 1 - .11 * spring]; return [0, 0, .40 * a, 1 - .16 * a]; }
  // another sky (Jan 1, realistic night scenes): glsl = a 'vec3 sky(vec3 d)' body, env = equirect HDR photo that lights the scene, hz0/hz1 = colour of the air, sun = moonlight
  const relight = ({ sky, env: e, envI = .6, hz0, hz1, haze, sun: sc, sunI }) => { if (sky) pass(SM(`uniform sampler2D uNoise; uniform vec3 uSun; varying vec2 vUv;\n${sky}\nvoid main(){ float a=(vUv.x-.5)*6.2831853, b=(vUv.y-.5)*3.14159265; gl_FragColor=vec4(sky(vec3(cos(a)*cos(b),sin(b),sin(a)*cos(b))),1.); }`, { uNoise: NOISE, uSun: SUN }), skyRT); R.setRenderTarget(null); if (e) { e.mapping = T.EquirectangularReflectionMapping; scene.environment = new T.PMREMGenerator(R).fromEquirectangular(e).texture; } scene.environmentIntensity = envI; if (hz0) cu.uHz0.value.set(...hz0); if (hz1) cu.uHz1.value.set(...hz1); if (haze) cu.uHaze.value.set(...haze); if (sc) sun.color.set(sc); if (sunI !== undefined) sun.intensity = sunI; };
  function frame(sc, f, NS = NS0) {
    R.setRenderTarget(acc); R.setClearColor(c0, 0); R.clear();
    for (let s = 0; s < NS; s++) { const t = Math.max(0, f / sc.fps + ((s + .5) / NS - .5) * (sc.shutter ?? .55) / sc.fps), C = sc.update(t, cam, s); // C: {focus, half, dof, aperture}
      cam.updateMatrixWorld(); cam.updateProjectionMatrix(); cam.matrixWorld.extractBasis(rt, upv, fw); const a = 2 * Math.PI * halton(s + 1, 5), q = Math.sqrt(halton(s + 1, 7)) * (C.aperture ?? .01), dx = Math.cos(a) * q, dy = Math.sin(a) * q; cam.position.addScaledVector(rt, dx).addScaledVector(upv, dy); cam.updateMatrixWorld();
      const p = cam.projectionMatrix.elements; p[8] -= p[0] * dx / C.dof + (halton(s + 1, 2) - .5) * 2 / W; p[9] -= p[5] * dy / C.dof + (halton(s + 1, 3) - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      const h = C.half ?? 30, sh = sun.shadow.camera, sa = 2 * Math.PI * halton(s + 1, 3), sr = .016 * Math.sqrt(halton(s + 1, 2)); jl.set(Math.cos(sa) * sr, Math.sin(sa) * sr, Math.sin(sa * 1.7) * sr); sun.target.position.copy(C.focus); sun.position.copy(SUN.value).add(jl).multiplyScalar(90).add(C.focus); if (sh.right !== h) { sh.left = sh.bottom = -h; sh.right = sh.top = h; sh.near = 1; sh.far = 190; sh.updateProjectionMatrix(); }
      R.setRenderTarget(G); R.setClearColor(c0, 0); R.clear(); R.render(scene, cam);
      cu.uIP.value.copy(cam.projectionMatrixInverse); cu.uP.value.copy(cam.projectionMatrix); cu.uVW.value.copy(cam.matrixWorld); cu.uCam.value.copy(cam.position); cu.uSM.value.copy(sun.shadow.matrix); cu.tSh.value = sun.shadow.map.depthTexture ?? sun.shadow.map.texture; cu.uJ.value.set(halton(s + 1, 2), halton(s + 1, 3), 0, 0); cu.uW.value = 1 / NS; pass(comp, acc); if (s % 4 === 3) R.getContext().finish(); /* short GPU jobs: long queues get the session killed */ }
    let src = acc.texture; mips.forEach((m, i) => { down.uniforms.t.value = src; down.uniforms.p.value.set(.5 / m.width, .5 / m.height); pass(down, m); src = m.texture; }); let b = mips[5].texture; for (let i = 4; i >= 0; i--) { up.uniforms.a.value = mips[i].texture; up.uniforms.b.value = b; up.uniforms.p.value.set(1 / mips[i + 1].width, 1 / mips[i + 1].height); pass(up, ups[i]); b = ups[i].texture; }
    gu.uTr.value.set(...transition(sc, f)); gu.b.value = b; gu.m.value = mips[2].texture; gu.uF.value = f % 97; gu.uCA.value = sc.ca ?? .0016; gu.uExp.value = sc.exposure ?? 1; gu.uGlow.value = sc.glow ?? 0; pass(grade, null);
  }
  return { relight, T, R, scene, sun, cam, frame, canvas, env, cu, W, H };
}
