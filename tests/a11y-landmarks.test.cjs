// 地标（landmark）自带可访问名称时，同一页里不能重名。
// 屏幕阅读器的地标列表是按名字列出来的：三个都叫「技术与证据比较」的 region，
// 用户无法在列表里区分它们，axe 的 landmark-unique 会直接报错。
// 可滚动表格原本写成 role="region"，一页里有好几张表就必然撞名；
// 改成不带地标语义的 role="group" 既能保留名称，也不会进地标列表。
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.join(__dirname,'../site');
function pages(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>{
  const p=path.join(dir,e.name);
  return e.isDirectory()?pages(p):(p.endsWith('.html')?[p]:[]);
});}
const LANDMARK_ROLES=new Set(['region','navigation','main','complementary','contentinfo','banner','form','search']);

test('no page repeats a named landmark',()=>{
 for(const file of pages(root)){
  const s=fs.readFileSync(file,'utf8');
  const seen=new Map();
  for(const m of s.matchAll(/<([a-z][a-z0-9]*)\b([^>]*)>/gi)){
   const attrs=m[2];
   const explicit=attrs.match(/\brole="([^"]+)"/);
   const tag=m[1].toLowerCase();
   const implicit={header:'banner',nav:'navigation',main:'main',footer:'contentinfo',aside:'complementary'}[tag];
   const role=(explicit?explicit[1]:(implicit||'')).trim().toLowerCase();
   if(!role||!LANDMARK_ROLES.has(role))continue;
   const label=(attrs.match(/\baria-label="([^"]*)"/)||[])[1];
   if(!label)continue;
   const key=role+'|'+label;
   // 页眉页脚允许各出现一次；重复即视为冲突
   seen.set(key,(seen.get(key)||0)+1);
  }
  for(const [key,count] of seen)
   assert.equal(count,1,path.relative(root,file)+' 有 '+count+' 个同名地标 '+key);
 }
});
