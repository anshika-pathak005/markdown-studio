import React, { useState } from 'react';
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
  containerRef?: React.RefObject<HTMLDivElement | null>;
}

function CodeBlock({ code, language }: { code: string; language: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Language mappings for Prism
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

  const prismLang = langMap[language] || language;

  let highlightedHtml = '';
  if (prismLang && Prism.languages[prismLang]) {
    try {
      highlightedHtml = Prism.highlight(code, Prism.languages[prismLang], prismLang);
    } catch {
      highlightedHtml = '';
    }
  }

  const displayLang = language || 'code';

  return (
    <div className="rounded-lg overflow-hidden border border-[#30363D] bg-[#161B22] my-4 shadow-sm group">
      {/* Code Header Bar: Language Name + Copy Button (VS Code / ChatGPT Style) */}
      <div className="flex items-center justify-between px-4 py-1.5 bg-[#1F242C] border-b border-[#30363D] text-xs text-[#8B949E]">
        <span className="font-mono text-[11px] uppercase tracking-wider text-[#7D8590]">
          {displayLang}
        </span>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] text-[#C9D1D9] hover:text-white hover:bg-[#30363D] transition-colors cursor-pointer"
          data-tooltip="Copy code"
        >
          {copied ? (
            <>
              <Check size={12} className="text-[#3FB950]" />
              <span className="text-[#3FB950]">Copied!</span>
            </>
          ) : (
            <>
              <Copy size={12} />
              <span>Copy</span>
            </>
          )}
        </button>
      </div>

      {/* Highlighted Code Area */}
      <div className="p-4 overflow-x-auto text-[13px] leading-relaxed font-mono">
        {highlightedHtml ? (
          <pre className="!bg-transparent !p-0 !m-0">
            <code
              className={`language-${prismLang}`}
              dangerouslySetInnerHTML={{ __html: highlightedHtml }}
            />
          </pre>
        ) : (
          <pre className="!bg-transparent !p-0 !m-0">
            <code>{code}</code>
          </pre>
        )}
      </div>
    </div>
  );
}

export function MarkdownPreview({ content, containerRef }: MarkdownPreviewProps) {
  return (
    <div
      ref={containerRef as any}
      className="markdown-body px-8 py-6 flex-1 overflow-auto h-full"
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          code({ node, inline, className, children, ...props }: any) {
            const match = /language-(\w+)/.exec(className || '');
            const language = match ? match[1].toLowerCase() : '';
            const codeString = String(children).replace(/\n$/, '');

            if (!inline && (match || String(children).includes('\n'))) {
              return <CodeBlock code={codeString} language={language} />;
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
