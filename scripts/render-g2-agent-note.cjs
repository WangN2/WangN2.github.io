// Regenerate using node scripts/render-g2-agent-note.cjs, then npm run build.
const fs=require('node:fs'),path=require('node:path'),katex=require('katex');
const root=path.join(__dirname,'..');
let body=fs.readFileSync(path.join(root,'content/articles/g2-agent-architecture-body.html'),'utf8');
const headings=[...body.matchAll(/<h2 id="([^"]+)">([^<]+)<\/h2>/g)];
body=body.replace(/\\\[([\s\S]*?)\\\]/g,(_,tex)=>katex.renderToString(tex,{displayMode:true,throwOnError:true,output:'htmlAndMathml'}));
const toc='<nav class="toc" aria-labelledby="toc-title"><p class="toc-title" id="toc-title">本文目录</p><ol>'+headings.map(([,id,title])=>`<li><a href="#${id}">${title}</a></li>`).join('')+'</ol></nav>';
let html=fs.readFileSync(path.join(root,'templates/g2-agent-note.html'),'utf8').replace('{{ARTICLE_BODY}}',toc+body);
const plain=html.slice(html.indexOf('<article'),html.indexOf('</article>')).replace(/<div class="article-meta">[\s\S]*?<\/div>/,'').replace(/<nav class="toc"[\s\S]*?<\/nav>/,'').replace(/<math[\s\S]*?<\/math>/g,' ').replace(/<[^>]+>/g,' ');
const minutes=Math.ceil((plain.match(/[\u4e00-\u9fff]/g)||[]).length/400+(plain.match(/[A-Za-z][A-Za-z0-9_.+-]*/g)||[]).length/220);
html=html.replace(/约 \d+ 分钟/,`约 ${minutes} 分钟`);
fs.writeFileSync(path.join(root,'site/notes/g2-agent-architecture.html'),html);
const file=path.join(root,'content/notes.json');const d=JSON.parse(fs.readFileSync(file,'utf8'));d.notes.find(n=>n.slug==='g2-agent-architecture').minutes=minutes;fs.writeFileSync(file,JSON.stringify(d,null,2)+'\n');
console.log(`Rendered tactile article: ${headings.length} sections, ${minutes} minutes`);
