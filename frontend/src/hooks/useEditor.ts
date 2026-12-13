import { useState, useCallback, useRef, useEffect } from 'react';
import type { DocumentData } from '../types';

export type EditorMode = 'preview' | 'code' | 'editing';

export function useEditor(document: DocumentData | null) {
  const [mode, setMode] = useState<EditorMode>(document?.is_new ? 'editing' : 'preview');
  const [editContent, setEditContent] = useState(document?.content ?? '');
  const [isModified, setIsModified] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // When document loads or changes
  useEffect(() => {
    if (document) {
      if (document.is_new) {
        setMode('editing');
        setEditContent(document.content);
        setIsModified(false);
        // Focus textarea immediately so user can type right away
        const timer = setTimeout(() => {
          if (textareaRef.current) {
            textareaRef.current.focus();
            const len = document.content.length;
            textareaRef.current.setSelectionRange(len, len);
          }
        }, 60);
        return () => clearTimeout(timer);
      } else {
        setMode('preview');
        setEditContent(document.content);
        setIsModified(false);
      }
    }
  }, [document?.path, document?.is_new]);

  const startEditing = useCallback(() => {
    setEditContent(document?.content ?? '');
    setMode('editing');
    setIsModified(false);
    setTimeout(() => {
      if (textareaRef.current) {
        textareaRef.current.focus();
      }
    }, 50);
  }, [document]);

  const cancelEditing = useCallback(() => {
    setMode('preview');
    setIsModified(false);
    setEditContent('');
  }, []);

  const handleContentChange = useCallback((content: string) => {
    setEditContent(content);
    setIsModified(content !== (document?.content ?? ''));
  }, [document]);

  const switchTab = useCallback((tab: 'preview' | 'code') => {
    if (mode === 'editing') return;
    setMode(tab);
  }, [mode]);

  const insertAtCursor = useCallback((before: string, after = '') => {
    const ta = textareaRef.current;
    if (!ta) return;
    const start = ta.selectionStart;
    const end = ta.selectionEnd;
    const selected = editContent.slice(start, end);
    const newContent =
      editContent.slice(0, start) + before + selected + after + editContent.slice(end);
    setEditContent(newContent);
    setIsModified(newContent !== (document?.content ?? ''));
    requestAnimationFrame(() => {
      ta.focus();
      ta.setSelectionRange(start + before.length, start + before.length + selected.length);
    });
  }, [editContent, document]);

  const toolbarActions = {
    bold: () => insertAtCursor('**', '**'),
    italic: () => insertAtCursor('_', '_'),
    h1: () => insertAtCursor('# '),
    h2: () => insertAtCursor('## '),
    h3: () => insertAtCursor('### '),
    code: () => insertAtCursor('`', '`'),
    codeBlock: () => insertAtCursor('```\n', '\n```'),
    link: () => insertAtCursor('[', '](./File.md)'),
    sectionLink: () => insertAtCursor('[', '](#summary)'),
    anchor: () => insertAtCursor('<a id="', '"></a>'),
    image: () => insertAtCursor('![alt](', ')'),
    bulletList: () => insertAtCursor('- '),
    numberedList: () => insertAtCursor('1. '),
    table: () =>
      insertAtCursor(
        '| Header 1 | Header 2 |\n|----------|----------|\n| Cell 1   | Cell 2   |\n'
      ),
    quote: () => insertAtCursor('> '),
    hr: () => insertAtCursor('\n---\n'),
  };

  return {
    mode,
    editContent,
    isModified,
    textareaRef,
    startEditing,
    cancelEditing,
    handleContentChange,
    switchTab,
    toolbarActions,
  };
}
