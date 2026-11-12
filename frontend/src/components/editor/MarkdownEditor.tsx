import { SettingsData } from '../../types';

interface MarkdownEditorProps {
  content: string;
  onChange: (content: string) => void;
  settings: SettingsData;
  textareaRef?: React.RefObject<HTMLTextAreaElement | null>;
  readOnly?: boolean;
}

export function MarkdownEditor({
  content,
  onChange,
  settings,
  textareaRef,
  readOnly = false,
}: MarkdownEditorProps) {
  const lines = content.split('\n');

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const ta = e.currentTarget;
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      const spaces = ' '.repeat(settings.tab_size);
      const newContent = content.slice(0, start) + spaces + content.slice(end);
      onChange(newContent);
      requestAnimationFrame(() => {
        ta.selectionStart = ta.selectionEnd = start + spaces.length;
      });
    }
  };

  return (
    <div className="editor-container flex-1 overflow-hidden" style={{ fontFamily: settings.font_family, fontSize: settings.font_size }}>
      {settings.line_numbers && (
        <div className="line-numbers" aria-hidden="true">
          {lines.map((_, i) => (
            <div key={i}>{i + 1}</div>
          ))}
        </div>
      )}
      <textarea
        ref={textareaRef}
        className="editor-textarea"
        value={content}
        onChange={e => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        readOnly={readOnly}
        spellCheck={false}
        wrap={settings.word_wrap ? 'soft' : 'off'}
        style={{
          fontFamily: settings.font_family,
          fontSize: settings.font_size,
        }}
      />
    </div>
  );
}
