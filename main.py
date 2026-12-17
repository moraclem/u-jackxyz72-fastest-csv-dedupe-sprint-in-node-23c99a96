"""Emit the Node dedupe program judged for this bounty.

The shipped text is a complete main.mjs: it discovers /input/*.in,
writes /output/<id>.out, peels the header off before deduping, then
makes one indexOf scan over the data rows with a single Set probe
per row (add + size check, never has-then-add). An empty row in the
final position is dropped as the ignored trailing empty line; an
empty row anywhere earlier stays data and dedupes like any other.
"""

from pathlib import Path

NODE_PROGRAM = r"""// main.mjs: one scan, one probe/row, header peeled
import fs from'node:fs';
fs.mkdirSync('/output',{recursive:true});
for(const name of fs.readdirSync('/input')){
 if(!name.endsWith('.in'))continue;
 const text=fs.readFileSync('/input/'+name,'utf8');
 const cut=text.indexOf('\n'),hEnd=cut<0?text.length:cut;
 // header once; equal data row kept
 const header=text.slice(0,text[hEnd-1]==='\r'?hEnd-1:hEnd);
 const seen=new Set(),kept=[header];
 let start=cut<0?text.length:cut+1;
 while(start<text.length){ // one pass, no split() array
  let end=text.indexOf('\n',start);
  if(end<0)end=text.length; // no final newline ok
  const row=text.slice(start,text[end-1]==='\r'?end-1:end);
  const before=seen.size;
  if((row||end+1<text.length)&&seen.add(row).size>before)kept.push(row);
  start=end+1;
 } // trailing blank dropped; inner blank kept once
 fs.writeFileSync('/output/'+name.slice(0,-3)+'.out',kept.join('\n')+'\n');
}
"""

out_dir = Path("/output")
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "entry.txt").write_text(NODE_PROGRAM, encoding="utf-8")
