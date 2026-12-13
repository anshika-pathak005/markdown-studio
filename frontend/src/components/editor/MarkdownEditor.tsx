import React, { useRef } from 'react';
import { cleanClipboard } from '../../utils/markdownCompatibility';
import type { SettingsData } from '../../types';

interface MarkdownEditorProps {
  content: string;
  onChange: (content: string) => void;
  settings: SettingsData;
  textareaRef?: React.RefObject<HTMLTextAreaElement | null>;
  readOnly?: boolean;
  onPasteImage?: (blob:Blob)=>Promise<string>;
}

export function MarkdownEditor({
  content,
  onChange,
  settings,
  textareaRef,
  readOnly = false,
  onPasteImage,
}: MarkdownEditorProps) {
  const localTextareaRef = useRef<HTMLTextAreaElement>(null);
  const activeTextareaRef = textareaRef || localTextareaRef;
  const lineNumbersRef = useRef<HTMLDivElement>(null);

  // Dynamic line count updated on every keystroke
  const lineCount = Math.max(1, content.split('\n').length);
  const fontSize = settings.font_size || 14;
  const lineHeightPx = fontSize * 1.6;

  // Perfectly synchronized scrolling between line numbers and editor content
  const handleScroll = (e: React.UIEvent<HTMLTextAreaElement>) => {
    if (lineNumbersRef.current) {
      lineNumbersRef.current.scrollTop = e.currentTarget.scrollTop;
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const ta = e.currentTarget;
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      const spaces = ' '.repeat(settings.tab_size || 4);
      const newContent = content.slice(0, start) + spaces + content.slice(end);
      onChange(newContent);
      requestAnimationFrame(() => {
        ta.selectionStart = ta.selectionEnd = start + spaces.length;
      });
    }
  };

  return (
    <div
      className="editor-container flex-1 flex h-full overflow-hidden relative bg-github-bg"
      style={{
        fontFamily: settings.font_family || 'ui-monospace, SFMono-Regular, "SF Mono", Consolas, monospace',
        fontSize: `${fontSize}px`,
        lineHeight: 1.6,
      }}
    >
      {settings.line_numbers && (
        <div
          ref={lineNumbersRef}
          className="line-numbers select-none overflow-hidden text-right border-r border-github-secondary text-github-muted flex-shrink-0"
          style={{
            width: `${Math.max(46, String(lineCount).length * 10 + 26)}px`,
            paddingTop: '14px',
            paddingBottom: '14px',
            paddingRight: '12px',
            paddingLeft: '6px',
            fontSize: 'inherit',
            lineHeight: `${lineHeightPx}px`,
            fontFamily: 'inherit',
          }}
          aria-hidden="true"
        >
          {Array.from({ length: lineCount }, (_, i) => (
            <div
              key={i + 1}
              style={{
                height: `${lineHeightPx}px`,
                lineHeight: `${lineHeightPx}px`,
              }}
            >
              {i + 1}
            </div>
          ))}
        </div>
      )}
      <textarea
        ref={activeTextareaRef as any}
        className="editor-textarea flex-1 h-full bg-transparent border-none outline-none text-github-text resize-none overflow-auto"
        value={content}
        onChange={(e) => onChange(e.target.value)}
        onPaste={e=>{
          if(readOnly)return;
          const image=Array.from(e.clipboardData.items).find(item=>item.kind==='file' && item.type.startsWith('image/'))?.getAsFile();
          if(image && onPasteImage){
            e.preventDefault();const ta=e.currentTarget;const start=ta.selectionStart;const end=ta.selectionEnd;const original=ta.value;
            void onPasteImage(image).then(link=>{if(!ta.isConnected || ta.value!==original){window.alert('Image saved, but document changed. Paste again to insert.');return;}onChange(original.slice(0,start)+link+original.slice(end));requestAnimationFrame(()=>ta.setSelectionRange(start+link.length,start+link.length));}).catch(err=>window.alert(String(err)));return;
          }
          const original=e.clipboardData.getData('text/plain');
          const clean=cleanClipboard(original);
          if(clean===original)return;
          e.preventDefault();
          const ta=e.currentTarget; const start=ta.selectionStart; const end=ta.selectionEnd;
          onChange(content.slice(0,start)+clean+content.slice(end));
          requestAnimationFrame(()=>ta.setSelectionRange(start+clean.length,start+clean.length));
        }}
        onScroll={handleScroll}
        onKeyDown={handleKeyDown}
        readOnly={readOnly}
        spellCheck={false}
        wrap={settings.word_wrap ? 'soft' : 'off'}
        style={{
          padding: '14px 16px',
          fontSize: 'inherit',
          lineHeight: `${lineHeightPx}px`,
          fontFamily: 'inherit',
          tabSize: settings.tab_size || 4,
          whiteSpace: settings.word_wrap ? 'pre-wrap' : 'pre',
        }}
      />
    </div>
  );
}
