import { RichImage, isImageLink, svgImage } from './RichImage';
import { copyText } from '../../utils/clipboard';
import React, { useState, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import 'katex/dist/katex.min.css';
import mermaid from 'mermaid';
import './MarkdownEnhancements.css';
import Prism from 'prismjs';
import 'prismjs/components/prism-javascript';
import 'prismjs/components/prism-typescript';
import 'prismjs/components/prism-python';
import 'prismjs/components/prism-java';
import 'prismjs/components/prism-json';
import 'prismjs/components/prism-bash';
import 'prismjs/components/prism-sql';
import 'prismjs/components/prism-css';
import 'prismjs/components/prism-markup';
import 'prismjs/components/prism-c';
import 'prismjs/components/prism-cpp';
import 'prismjs/components/prism-csharp';
import 'prismjs/components/prism-yaml';
import 'prismjs/components/prism-powershell';
import 'prismjs/components/prism-markdown';
import 'prismjs/components/prism-jsx';
import 'prismjs/components/prism-tsx';
import 'prismjs/components/prism-toml';
import 'prismjs/components/prism-ini';
import 'prismjs/components/prism-docker';
import 'prismjs/components/prism-batch';
import 'prismjs/components/prism-properties';
import { normalizeMath, toggleTask } from '../../utils/markdownCompatibility';
import { Check, Copy } from 'lucide-react';

interface MarkdownPreviewProps {
  content: string;
  onTaskChange?: (content:string) => void;
  taskBusy?: boolean;
  onLink?: (href: string) => void;
  onImage?: (src: string) => Promise<string | undefined>;
  onSaveImage?: (src:string)=>Promise<string>;
  fontSize?: number;
  containerRef?: React.RefObject<HTMLDivElement | null>;
}

// Language alias mappings for Prism
const langMap: Record<string, string> = {
  js: 'javascript',
  ts: 'typescript',
  py: 'python',
  sh: 'bash',
  shell: 'bash',
  zsh: 'bash',
  html: 'markup',
  xml: 'markup',
  svg: 'markup',
  md: 'markdown', ps1: 'powershell', yml: 'yaml', 'c++': 'cpp', 'c#': 'csharp', cs: 'csharp', dockerfile: 'docker', bat: 'batch',
};

const languageNames: Record<string,string> = {javascript:'JavaScript',typescript:'TypeScript',java:'Java',python:'Python',markup:'HTML / XML',json:'JSON',sql:'SQL',css:'CSS',bash:'Bash',powershell:'PowerShell',cpp:'C++',csharp:'C#',c:'C',yaml:'YAML',jsx:'JSX',tsx:'TSX',mermaid:'Mermaid'};
mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme:'dark', flowchart:{htmlLabels:false}});
let diagramId = 0;
function Diagram({source}:{source:string}) {
  const ref = useRef<HTMLDivElement>(null);
  const [error,setError] = useState(false);
  React.useEffect(()=>{let live=true; setError(false); if(ref.current) ref.current.textContent='';
    mermaid.render(`studio-diagram-${++diagramId}`,source).then(({svg})=>{if(live && ref.current) ref.current.innerHTML=svg;}).catch(()=>{if(live)setError(true);});
    return ()=>{live=false};},[source]);
  return <><div ref={ref} className="studio-diagram"/>{error && <p>Diagram could not be rendered. See source below.</p>}</>;
}
function PreBlock({children,node,onSaveImage,...props}:any) {
  const [wrap,setWrap]=useState(false);
  const [copied,setCopied]=useState(false);
  const [failed,setFailed]=useState(false);
  const [numbers,setNumbers]=useState(()=>{try{return localStorage.getItem('studio.codeNumbers')==='true'}catch{return false}});
  const timer=useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  React.useEffect(()=>()=>clearTimeout(timer.current),[]);
  const child=React.Children.toArray(children).find(React.isValidElement) as React.ReactElement<any> | undefined;
  const source=String(child?.props.children ?? '').replace(/\n$/,'');
  const label=/language-([^\s]+)/.exec(child?.props.className || '')?.[1]?.toLowerCase() || '';
  const lang=langMap[label] || label;
  const copy=async()=>{try{await copyText(source);setCopied(true);setFailed(false);}catch{setFailed(true);setCopied(false);}clearTimeout(timer.current);timer.current=setTimeout(()=>{setCopied(false);setFailed(false)},2000)};
  return <div className="studio-code-block" {...props}>
    <div className="studio-code-header"><span>{languageNames[lang] || label || 'Plain text'}</span><div><button type="button" aria-pressed={wrap} onClick={()=>setWrap(v=>!v)}>Word wrap</button><button type="button" disabled={wrap} title={wrap?"Line numbers hidden while wrapping":undefined} aria-pressed={numbers && !wrap} onClick={()=>{setNumbers(!numbers);try{localStorage.setItem('studio.codeNumbers',String(!numbers))}catch{}}}>Line numbers</button><button type="button" onClick={copy}>{copied?<Check size={13}/>:<Copy size={13}/>} {copied?'Copied!':failed?'Copy failed':'Copy code'}</button></div></div>
    {label==='svg' && <RichImage src={svgImage(source)} alt="SVG preview" onSave={onSaveImage}/>}
    {lang==='mermaid' && <Diagram source={source}/>}
    <div className={`studio-code-scroll${wrap?" studio-code-wrap":""}`}><pre className="studio-code-pre">{numbers && !wrap && <span className="studio-code-gutter" aria-hidden="true">{source.split('\n').map((_,i)=><span key={i}>{i+1}</span>)}</span>}{children}</pre></div>
  </div>;
}

function CopyTable({source,...props}:any) {
  const [status,setStatus]=useState('Copy table');
  const timer=useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  React.useEffect(()=>()=>clearTimeout(timer.current),[]);
  return <div className="studio-table-container"><div className="studio-table-actions"><button type="button" onClick={async()=>{try{await copyText(source);setStatus('Copied!')}catch{setStatus('Copy failed')}clearTimeout(timer.current);timer.current=setTimeout(()=>setStatus('Copy table'),2000)}}><Copy size={13}/> {status}</button></div><div className="studio-table-scroll"><table {...props}/></div></div>;
}
export function MarkdownPreview({ content, containerRef, fontSize, onLink, onImage, onTaskChange, taskBusy, onSaveImage }: MarkdownPreviewProps) {
  const ids = new Map<string, number>();
  const heading = (Tag: any) => ({node, children, ...props}: any) => {
    const plain = (n:any):string => n?.value || (n?.children || []).map(plain).join('');
    const base = plain(node).toLowerCase().trim().replace(/[^\p{L}\p{N}\s_-]/gu,'').replace(/\s/g,'-');
    const count = ids.get(base) || 0; ids.set(base,count+1);
    return <Tag {...props} id={count ? `${base}-${count}` : base}>{children}</Tag>;
  };
  return (
    <div
      ref={containerRef as any}
      tabIndex={0}
      style={{fontSize}}
      className="markdown-body studio-link-preview px-8 py-6 flex-1 min-w-0 overflow-auto h-full"
    >
      <style>{`
        .studio-link-preview a[href] { color: #A78BFA; text-decoration: underline; cursor: pointer; border-radius: 3px; }
        .studio-link-preview a[href]:hover, .studio-link-preview a[href]:focus-visible { color: #C4B5FD; background: #281A40; }
        .studio-link-preview [id] { scroll-margin-top: 16px; }
      `}</style>
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath, () => (tree:any) => {
          const visit=(n:any)=>{
            if(n.type==='inlineMath' && typeof n.position?.start?.offset==='number'){
              const start=n.position.start.offset;
              if(content.slice(start,start+2)==='\\[' || content.slice(start,start+2)==='$$'){
                n.data={...n.data,hProperties:{...n.data?.hProperties,className:['language-math','math-display']}};
              }
            }
            n.children?.forEach(visit);
          };visit(tree);
        }]}
        urlTransform={(url)=>url}
        rehypePlugins={[rehypeKatex, () => (tree:any) => {
          // Convert only empty, explicitly allowed HTML anchors. Inline HTML
          // arrives as separate opening and closing raw nodes.
          const walk = (n: any) => {
            if (n.type === 'element' && n.position?.start?.line) {
              n.properties = {...n.properties, 'data-source-line': n.position.start.line, 'data-source-end': n.position.end.line};
            }
            if (!Array.isArray(n.children)) return;
            const result: any[] = [];
            for (let i = 0; i < n.children.length; i++) {
              const c = n.children[i];
              if (c.type === 'raw') {
                const value = c.value.trim();
                if (/^<svg[\s>]/i.test(value)) {
                  const image = svgImage(value);
                  if(image){result.push({type:'element',tagName:'img',properties:{src:image,alt:'SVG preview'},children:[]});continue;}
                }
                const complete = /^<a\s+id=["']([\w-]+)["']\s*>\s*<\/a>$/i.exec(value);
                const opening = /^<a\s+id=["']([\w-]+)["']\s*>$/i.exec(value);
                const next = n.children[i + 1];
                const paired = opening && next?.type === 'raw' && /^<\/a>$/i.test(next.value.trim());
                const id = complete?.[1] || (paired ? opening?.[1] : undefined);
                if (id) {
                  result.push({type:'element', tagName:'span', properties:{id}, children:[]});
                  if (!complete && paired) i++;
                  continue;
                }
              }
              walk(c);
              result.push(c);
            }
            n.children = result;
          };
          walk(tree);
        }]}
        components={{
          pre: (props:any)=><PreBlock {...props} onSaveImage={onSaveImage}/>,
          table: ({node,...props}:any)=><CopyTable source={content.split('\n').slice((node?.position?.start?.line || 1)-1,node?.position?.end?.line).join('\n')} {...props}/>,
          input: ({node,...props}:any)=><input {...props}/>,
          li: ({node,children,...props}:any)=>{
            const pos=node?.position?.start;
            const task=pos && toggleTask(content,pos.line,pos.column,true)!==undefined;
            if(!task)return <li {...props}>{children}</li>;
            const replace=(items:React.ReactNode):React.ReactNode=>React.Children.map(items,child=>{
              if(!React.isValidElement<any>(child))return child;
              if(child.type==='input' || child.props.node?.tagName==='input')return React.cloneElement(child,{checked:toggleTask(content,pos.line,pos.column,false)!==content,disabled:taskBusy || !onTaskChange,onChange:(e:React.ChangeEvent<HTMLInputElement>)=>{const next=toggleTask(content,pos.line,pos.column,e.target.checked);if(next!==undefined)onTaskChange?.(next);}});
              if(child.type==='p' || child.props.node?.tagName==='p')return React.cloneElement(child,{},replace(child.props.children));
              return child;
            });
            return <li {...props}>{replace(children)}</li>;
          },
          blockquote: ({node,children,...props}:any)=>{
            const first=node?.children?.find((n:any)=>n.type==='element');
            const marker=first?.children?.[0]?.value?.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\](?:\n|$)/);
            if(!marker)return <blockquote {...props}>{children}</blockquote>;
            const kind=marker[1].toLowerCase();
            const items=React.Children.toArray(children); const i=items.findIndex(React.isValidElement);
            if(i>=0){const el=items[i] as React.ReactElement<any>;const parts=React.Children.toArray(el.props.children);if(typeof parts[0]==='string')parts[0]=parts[0].replace(/^\[!\w+\]\n?/,'');items[i]=React.cloneElement(el,{},...parts);}
            return <blockquote {...props} className={`studio-alert studio-alert-${kind}`}><strong>{kind[0].toUpperCase()+kind.slice(1)}</strong>{items}</blockquote>;
          },
          h1: heading('h1'), h2: heading('h2'), h3: heading('h3'), h4: heading('h4'), h5: heading('h5'), h6: heading('h6'),
          a: ({node,href,children,...props}:any) => isImageLink(href || "") ? <RichImage src={href} alt={typeof children==='string'?children:undefined} onImage={onImage} onSave={onSaveImage}/> : <a {...props} href={href} onClick={e=>{e.preventDefault(); if(href && !window.getSelection()?.toString()) onLink?.(href);}}>{children}</a>,
          img: ({node,...props}:any) => <RichImage {...props} onImage={onImage} onSave={onSaveImage}/>,
          code({ node, inline, className, children, ...props }: any) {
            const match = /language-([^\s]+)/.exec(className || '');
            const language = match ? match[1].toLowerCase() : '';
            const codeString = String(children).replace(/\n$/, '');

            const prismLang = langMap[language] || language;

            if (!inline && prismLang && Prism.languages[prismLang] && !className?.includes("math-")) {
              try {
                const highlighted = Prism.highlight(
                  codeString,
                  Prism.languages[prismLang],
                  prismLang
                );
                return (
                  <code
                    className={className}
                    dangerouslySetInnerHTML={{ __html: highlighted }}
                    {...props}
                  />
                );
              } catch {
                // fallback to plain text if highlighting fails
              }
            }

            return (
              <code className={className} {...props}>
                {children}
              </code>
            );
          },
        }}
      >
        {normalizeMath(content)}
      </ReactMarkdown>
    </div>
  );
}
