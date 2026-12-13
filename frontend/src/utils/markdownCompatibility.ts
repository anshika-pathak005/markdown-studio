// Keep source line numbers and offsets stable. Never rewrite fenced or inline code.
export function normalizeMath(source: string): string {
  let fence: {char:string; length:number} | undefined;
  let inline = 0;
  let math: 'inline' | 'display' | undefined;
  return source.split('\n').map(line => {
    const marker = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (fence) {
      if (marker && marker[1][0] === fence.char && marker[1].length >= fence.length && !marker[2].trim()) fence = undefined;
      return line;
    }
    if (marker && !inline && !math) { fence = {char:marker[1][0],length:marker[1].length}; return line; }
    if (/^(?: {4}|\t)/.test(line) && !math && !inline) return line;
    let out = '';
    for (let i=0;i<line.length;) {
      if (line[i]==='`' && !math) {
        const run = /^`+/.exec(line.slice(i))![0];
        if (!inline) inline=run.length; else if (inline===run.length) inline=0;
        out+=run; i+=run.length; continue;
      }
      if (!inline && line[i]==='\\') {
        const pair=line.slice(i,i+2);
        if (pair==='\\\\') {out+=pair;i+=2;continue;}
        if (pair==='\\(' && !math && /(?<!\\)\\\)/.test(line.slice(i+2))) {math='inline';out+='$ ';i+=2;continue;}
        if (pair==='\\)' && math==='inline') {math=undefined;out+=' $';i+=2;continue;}
        if (pair==='\\[' && !math && !line.slice(0,i).trim() && !line.slice(i+2).includes('\\]')) {math='display';out+='$$';i+=2;continue;}
        if (pair==='\\]' && math==='display' && !line.slice(i+2).trim()) {math=undefined;out+='$$';i+=2;continue;}
        // Single-line display delimiters become inline math with display style handled by KaTeX where possible.
        if (pair==='\\[' && !math && /(?<!\\)\\\]/.test(line.slice(i+2))) {math='inline';out+='$ ';i+=2;continue;}
        if (pair==='\\]' && math==='inline') {math=undefined;out+=' $';i+=2;continue;}
        out+=pair;i+=pair.length;continue;
      }
      out+=line[i++];
    }
    return out;
  }).join('\n');
}

// Preserve Markdown indentation, blank lines, literal entities and code. The
// Markdown parser decodes entities in prose; clipboard normalization is lossless.
export function cleanClipboard(text:string):string {
  return text.replace(/\r\n?/g,'\n').replace(/^\uFEFF/,'');
}

export function toggleTask(source:string,line:number,column:number,checked:boolean):string | undefined {
  const lines=source.split('\n');
  const value=lines[line-1]; if(value===undefined)return;
  const start=column-1;
  const match=/^(?:[-+*]|\d+[.)])[ \t]+\[([ xX])\](?=[ \t]|$)/.exec(value.slice(start));
  if(!match)return;
  const index=start+match[0].lastIndexOf('[')+1;
  lines[line-1]=value.slice(0,index)+(checked?'x':' ')+value.slice(index+1);
  return lines.join('\n');
}
