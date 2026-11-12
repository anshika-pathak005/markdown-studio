import { useState, useCallback, useRef } from 'react';
import { DocumentData } from '../types';

export type EditorMode = 'preview' | 'code' | 'editing';

export function useEditor(document: DocumentData | null) {
  const [mode, setMode] = useState<EditorMode>('preview');
  const [editContent, setEditContent] = useState('');
  const [isModified, setIsModified] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const startEditing = useCallback(() => {
    setEditContent(document?.content ?? '');
    setMode('editing');
    setIsModified(false);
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
    if (mode === 'editing') return; // in editing mode, Code is active tab, can toggle to preview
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
    // restore cursor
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
    link: () => insertAtCursor('[', '](url)'),
    image: () => insertAtCursor('![alt](', ')'),
    bulletList: () => insertAtCursor('- '),
    numberedList: () => insertAtCursor('1. '),
    quote: () => insertAtCursor('> '),
    table: () => insertAtCursor('| Column 1 | Column 2 |\n|---|---|\n| Cell 1 | Cell 2 |\n'),
    hr: () => insertAtCursor('\n---\n'),
    undo: () => { document?.content && setEditContent(document.content); setIsModified(false); },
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
