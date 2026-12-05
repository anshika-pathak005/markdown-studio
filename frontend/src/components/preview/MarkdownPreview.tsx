import React, { useState, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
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
import { Check, Copy } from 'lucide-react';

interface MarkdownPreviewProps {
  content: string;
  onLink?: (href: string) => void;
  onImage?: (src: string) => Promise<string | undefined>;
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
  md: 'markdown',
};

// Single clean Pre block with a floating copy button at the top-right corner
function PreBlock({ children, ...props }: any) {
  const [copied, setCopied] = useState(false);
  const preRef = useRef<HTMLPreElement>(null);

  const handleCopy = () => {
    if (preRef.current) {
      const text = preRef.current.innerText || '';
      navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="relative group my-4">
      {/* Floating Copy Button in top-right corner */}
      <button
        onClick={handleCopy}
        className="absolute top-2.5 right-2.5 z-10 px-2 py-1 rounded bg-github-secondary/90 hover:bg-github-border text-github-secondaryText hover:text-github-text border border-github-border text-[11px] opacity-0 group-hover:opacity-100 transition-all flex items-center gap-1 cursor-pointer shadow-md select-none"
        data-tooltip="Copy code"
        aria-label="Copy code"
      >
        {copied ? (
          <>
            <Check size={12} className="text-[#d4d4d4]" />
            <span className="text-[#d4d4d4] font-medium">Copied!</span>
          </>
        ) : (
          <>
            <Copy size={12} />
            <span>Copy</span>
          </>
        )}
      </button>

      {/* Normal single code box without extra header or nested box layers */}
      <pre ref={preRef} className="!m-0" {...props}>
        {children}
      </pre>
    </div>
  );
}

function LocalImage({src, alt, onLink, onImage}: any) {
  const [url, setUrl] = useState<string>();
  React.useEffect(() => { let live = true; setUrl(undefined); if(src) onImage?.(src).then((v:string|undefined)=>{if(live)setUrl(v)}); return ()=>{live=false}; }, [src,onImage]);
  return <img src={url} alt={alt} style={{cursor:'zoom-in'}} onClick={()=>onLink?.(src)} />;
}

export function MarkdownPreview({ content, containerRef, fontSize, onLink, onImage }: MarkdownPreviewProps) {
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
      className="markdown-body studio-link-preview px-8 py-6 flex-1 overflow-auto h-full"
    >
      <style>{`
        .studio-link-preview a[href] { color: #A78BFA; text-decoration: underline; cursor: pointer; border-radius: 3px; }
        .studio-link-preview a[href]:hover, .studio-link-preview a[href]:focus-visible { color: #C4B5FD; background: #281A40; }
        .studio-link-preview [id] { scroll-margin-top: 16px; }
      `}</style>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        urlTransform={(url)=>url}
        rehypePlugins={[() => (tree:any) => {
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
          pre: PreBlock,
          h1: heading('h1'), h2: heading('h2'), h3: heading('h3'), h4: heading('h4'), h5: heading('h5'), h6: heading('h6'),
          a: ({node,href,children,...props}:any) => <a {...props} href={href} onClick={e=>{e.preventDefault(); if(href && !window.getSelection()?.toString()) onLink?.(href);}}>{children}</a>,
          img: ({node,...props}:any) => <LocalImage {...props} onLink={onLink} onImage={onImage}/>,
          code({ node, inline, className, children, ...props }: any) {
            const match = /language-(\w+)/.exec(className || '');
            const language = match ? match[1].toLowerCase() : '';
            const codeString = String(children).replace(/\n$/, '');

            const prismLang = langMap[language] || language;

            if (!inline && prismLang && Prism.languages[prismLang]) {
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
        {content}
      </ReactMarkdown>
    </div>
  );
}
