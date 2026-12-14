import test from "node:test";
import assert from "node:assert/strict";
import worker,{validate} from "./index.mjs";
const cat={schema:1,baseline:"pass-F:16713432063",room:[-18,-20,18,20],entrance:[-3,-20,3,-7],obstacles:[{label:"Stage",bounds:[-12,10,12,20]}],groups:[{id:"table-01",label:"Table 01",center:[-8,-10],parts:[{bounds:[-9,-11,-7,-9]}]},{id:"table-02",label:"Table 02",center:[8,-10],parts:[{bounds:[7,-11,9,-9]}]}]};
const patch=(edits=[])=>({schema:1,baseline:cat.baseline,edits});
const edit=(x,y,hidden=false)=>({id:"table-01",x,y,rotation:0,hidden});
test("unchanged, relocated and hidden layouts accepted",()=>{validate(cat,patch());validate(cat,patch([edit(-8,-13)]));validate(cat,patch([edit(0,-10,true)]))});
test("reject wrong baseline, unknown IDs, duplicates, extra fields and overlaps",()=>{
  for(const p of [{...patch(),baseline:"wrong"},patch([{...edit(-8,-10),id:"table-99"}]),patch([edit(-8,-10),edit(-9,-10)]),patch([{...edit(-8,-10),cmd:"anything"}]),patch([edit(8,-10)]),patch([edit(0,-10)]),patch([edit(0,12)]),patch([edit(18,0)]),patch([edit(NaN,0)])])assert.throws(()=>validate(cat,p));
});
test("missing configuration or forged JWT cannot write",async()=>{
  const req=new Request("https://studio.example/api/layout",{method:"POST"});
  assert.equal((await worker.fetch(req,{})).status,503);
  const env={ACCESS_TEAM_DOMAIN:"example.cloudflareaccess.com",ACCESS_AUD:"test",OWNER_EMAIL:"owner@example.com",GITHUB_TOKEN:"placeholder"};
  assert.equal((await worker.fetch(req,env)).status,403);
  const forged=new Request(req.url,{method:"POST",headers:{"Cf-Access-Jwt-Assertion":"eyJhbGciOiJub25lIn0.e30."}});
  assert.equal((await worker.fetch(forged,env)).status,403);
});
