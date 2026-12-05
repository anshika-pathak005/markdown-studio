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

export function MarkdownPreview({ content, containerRef, fontSize }: MarkdownPreviewProps) {
  return (
    <div
      ref={containerRef as any}
      style={{fontSize}}
      className="markdown-body px-8 py-6 flex-1 overflow-auto h-full"
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          pre: PreBlock,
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
