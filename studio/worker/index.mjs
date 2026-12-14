// Private editing origin. The public GitHub Pages site remains a read-only
// production frontend with local drafts. No repository credential reaches HTML.
const PAGE="https://gabrielaulenti-grave.github.io/jazz-club-studio/";
const REPO="gabrielaulenti-grave/jazz-club-studio";
const PATH="studio/layout_patch.json";
const API="https://api.github.com/repos/"+REPO+"/contents/"+PATH;
const BASE="pass-F:16713432063";
const encoder=new TextEncoder();
class HttpError extends Error{constructor(status,message){super(message);this.status=status}}
function json(data,status=200){return new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}})}
function b64url(s){return Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/").padEnd(Math.ceil(s.length/4)*4,"=")),c=>c.charCodeAt(0))}
function parse64(s){return JSON.parse(new TextDecoder().decode(b64url(s)))}
let certCache;
async function identity(req,env){
  if(!env.ACCESS_TEAM_DOMAIN||!env.ACCESS_AUD||!env.OWNER_EMAIL||!env.GITHUB_TOKEN)throw new HttpError(503,"Studio authorization not configured.");
  const team=env.ACCESS_TEAM_DOMAIN.toLowerCase();
  if(!/^[a-z0-9-]+\.cloudflareaccess\.com$/.test(team))throw new HttpError(503,"Invalid Access configuration.");
  const issuer="https://"+team,token=req.headers.get("Cf-Access-Jwt-Assertion")||"";
  try{
    const parts=token.split(".");if(parts.length!==3||token.length>16000)throw Error();
    const [h,p,s]=parts,header=parse64(h),claims=parse64(p);
    if(header.alg!=="RS256"||typeof header.kid!=="string")throw Error();
    const now=Math.floor(Date.now()/1000);
    if(claims.iss!==issuer||!Array.isArray(claims.aud)||!claims.aud.includes(env.ACCESS_AUD)||!Number.isFinite(claims.exp)||claims.exp<=now||!Number.isFinite(claims.iat)||claims.iat>now+60||(claims.nbf!==undefined&&(!Number.isFinite(claims.nbf)||claims.nbf>now))||typeof claims.email!=="string"||claims.email.toLowerCase()!==env.OWNER_EMAIL.toLowerCase())throw Error();
    if(!certCache||certCache.issuer!==issuer||certCache.until<Date.now()||!certCache.keys.some(k=>k.kid===header.kid)){
      const res=await fetch(issuer+"/cdn-cgi/access/certs",{redirect:"error"});
      if(!res.ok)throw Error();
      const body=await res.json();if(!Array.isArray(body.keys))throw Error();
      certCache={issuer,until:Date.now()+300000,keys:body.keys};
    }
    const jwk=certCache.keys.find(k=>k.kid===header.kid);
    if(!jwk)throw Error();
    const key=await crypto.subtle.importKey("jwk",jwk,{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"]);
    if(!await crypto.subtle.verify("RSASSA-PKCS1-v1_5",key,b64url(s),encoder.encode(h+"."+p)))throw Error();
    return claims.email;
  }catch{throw new HttpError(403,"An authorized Cloudflare Access session is required.")}
}
function gh(env,method="GET",body){
  return fetch(API+(method==="GET"?"?ref=main":""),{method,redirect:"error",headers:{"Authorization":"Bearer "+env.GITHUB_TOKEN,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"Jazz-Club-Studio","Content-Type":"application/json"},...(body?{body:JSON.stringify(body)}:{})})
}
async function readProject(env){
  const res=await gh(env);
  if(res.status===404){
    // A private repo also returns 404 for an inaccessible token. Verify access
    // separately before treating it as a new file.
    const check=await fetch("https://api.github.com/repos/"+REPO,{redirect:"error",headers:{"Authorization":"Bearer "+env.GITHUB_TOKEN,"Accept":"application/vnd.github+json","User-Agent":"Jazz-Club-Studio"}});
    if(!check.ok)throw new HttpError(503,"Repository access is not configured.");
    return {sha:null,patch:null};
  }
  if(!res.ok)throw new HttpError(502,"Could not read the project layout.");
  const data=await res.json();
  if(data.type!=="file"||data.encoding!=="base64"||typeof data.sha!=="string")throw new HttpError(502,"Unexpected layout file response.");
  try{return {sha:data.sha,patch:JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(data.content.replace(/\s/g,"")),c=>c.charCodeAt(0))))}}
  catch{throw new HttpError(502,"The saved project layout is invalid.")}
}
async function frontend(){
  const res=await fetch(PAGE,{redirect:"error",headers:{"Accept":"text/html"}});
  if(!res.ok)throw new HttpError(503,"The public studio frontend is unavailable.");
  const html=await res.text(),m=html.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/);
  if(!m)throw new HttpError(503,"The frontend catalog is missing.");
  const cat=JSON.parse(m[1]);
  if(cat.baseline!==BASE||cat.schema!==1||cat.groups.length!==11)throw new HttpError(503,"Unsupported scene catalog.");
  return {html,cat};
}
const overlap=(a,b)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>.03&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>.03;
function box(b,g,e){const t=e.rotation*Math.PI/180,c=Math.cos(t),s=Math.sin(t),p=[];for(const x of [b[0],b[2]])for(const y of [b[1],b[3]])p.push([e.x+(x-g.center[0])*c-(y-g.center[1])*s,e.y+(x-g.center[0])*s+(y-g.center[1])*c]);return [Math.min(...p.map(v=>v[0])),Math.min(...p.map(v=>v[1])),Math.max(...p.map(v=>v[0])),Math.max(...p.map(v=>v[1]))]}
const exact=(x,keys)=>x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
export function validate(cat,p){
  const bad=msg=>{throw new HttpError(422,msg)};
  if(!exact(p,["schema","baseline","edits"])||p.schema!==1||p.baseline!==BASE||!Array.isArray(p.edits)||p.edits.length>cat.groups.length)bad("Invalid layout patch.");
  const states=new Map(cat.groups.map(g=>[g.id,{id:g.id,x:g.center[0],y:g.center[1],rotation:0,hidden:false}])),seen=new Set();
  for(const e of p.edits){
    if(!exact(e,["id","x","y","rotation","hidden"])||!states.has(e.id)||seen.has(e.id)||typeof e.hidden!=="boolean"||![e.x,e.y,e.rotation].every(Number.isFinite)||Math.abs(e.x)>18||Math.abs(e.y)>20||Math.abs(e.rotation)>180)bad("Invalid group transform.");
    seen.add(e.id);states.set(e.id,e);
  }
  const active=cat.groups.filter(g=>!states.get(g.id).hidden).map(g=>({g,bs:g.parts.map(p=>box(p.bounds,g,states.get(g.id)))}));
  for(const {g,bs} of active)for(let i=0;i<bs.length;i++){const b=bs[i];if(b[0]<cat.room[0]||b[1]<cat.room[1]||b[2]>cat.room[2]||b[3]>cat.room[3])bad(g.label+" crosses the room boundary.");for(const ob of [...cat.obstacles,{label:"Entrance approach",bounds:cat.entrance}])if(overlap(b,ob.bounds)&&!overlap(g.parts[i].bounds,ob.bounds))bad(g.label+" overlaps "+ob.label);}
  for(let i=0;i<active.length;i++)for(let j=i+1;j<active.length;j++){const {g,bs}=active[i],{g:h,bs:cs}=active[j];if(bs.some((b,k)=>cs.some((c,l)=>overlap(b,c)&&!overlap(g.parts[k].bounds,h.parts[l].bounds))))bad(g.label+" overlaps "+h.label);}
  return p;
}
async function smallJson(req){if(!(req.headers.get("Content-Type")||"").startsWith("application/json"))throw new HttpError(415,"JSON required.");const reader=req.body?.getReader();if(!reader)throw new HttpError(400,"Missing body.");let n=0,chunks=[];while(true){const {done,value}=await reader.read();if(done)break;n+=value.byteLength;if(n>16000){await reader.cancel();throw new HttpError(413,"Layout is too large.");}chunks.push(value)}const buf=new Uint8Array(n);let pos=0;for(const c of chunks){buf.set(c,pos);pos+=c.length}try{return JSON.parse(new TextDecoder().decode(buf))}catch{throw new HttpError(400,"Invalid JSON.")}}
const safeScript=x=>JSON.stringify(x).replace(/</g,"\\u003c");
export default {async fetch(req,env){
  const url=new URL(req.url);
  try{
    await identity(req,env);
    if(url.pathname==="/"&&req.method==="GET"){
      const [{html,cat},project]=await Promise.all([frontend(),readProject(env)]);
      if(project.patch)validate(cat,project.patch);
      if(!html.includes('id="studio-server">null</script>'))throw new HttpError(503,"The authenticated frontend update is not published yet.");
      const page=html.replace(/(<script type="application\/json" id="project-data">)[\s\S]*?(<\/script>)/,(_,a,b)=>a+safeScript(project.patch)+b).replace('id="studio-server">null</script>','id="studio-server">'+safeScript({sha:project.sha})+'</script>');
      return new Response(page,{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"no-store","Content-Security-Policy":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY"}});
    }
    if(url.pathname==="/api/layout"&&req.method==="POST"){
      if(req.headers.get("Origin")!==url.origin||req.headers.get("X-Studio-Request")!=="save-layout")throw new HttpError(403,"Cross-origin saves are not allowed.");
      const input=await smallJson(req);
      if(!exact(input,["patch","expectedSha"])||!(input.expectedSha===null||typeof input.expectedSha==="string"&&/^[0-9a-f]{40}$/.test(input.expectedSha)))throw new HttpError(400,"Invalid save revision.");
      const [{cat},current]=await Promise.all([frontend(),readProject(env)]);
      const p=validate(cat,input.patch);
      if(current.sha!==input.expectedSha)throw new HttpError(409,"Project changed since this editor opened. Export your draft, reload and review before saving again.");
      const str=JSON.stringify(p,null,2)+"\n";
      if(current.patch&&JSON.stringify(current.patch)===JSON.stringify(p))return json({sha:current.sha,unchanged:true});
      const content=btoa(String.fromCharCode(...encoder.encode(str)));
      const res=await gh(env,"PUT",{message:"Save studio layout from authenticated editor",content,branch:"main",...(current.sha?{sha:current.sha}:{})});
      if(res.status===409||res.status===422)throw new HttpError(409,"GitHub rejected the revision. Reload and review before retrying.");
      if(!res.ok)throw new HttpError(502,"GitHub did not accept the save.");
      const data=await res.json();
      if(!data.content?.sha||!data.commit?.sha)throw new HttpError(502,"GitHub returned an unexpected save response. Reload to verify.");
      return json({sha:data.content.sha,commit:data.commit.sha,workflow:"https://github.com/"+REPO+"/actions"});
    }
    return json({error:"Not found"},404);
  }catch(e){return json({error:e instanceof HttpError?e.message:"Studio service unavailable."},e instanceof HttpError?e.status:500)}
}};
