import React, { useState, useEffect, useRef } from 'react';
import {
  ArrowLeft,
  Edit3,
  FileText,
  Folder,
  Eye,
  Code as CodeIcon,
  Download,
  Share2,
  Trash2,
  Copy,
  ChevronRight,
  ChevronDown,
  FolderPlus,
  FilePlus,
  Save,
  X,
} from 'lucide-react';
import { DocumentData, BreadcrumbItem, FileItem, SettingsData } from '../types';
import { Breadcrumb } from '../components/layout/Breadcrumb';
import { MarkdownPreview } from '../components/preview/MarkdownPreview';
import { MarkdownEditor } from '../components/editor/MarkdownEditor';
import { EditorToolbar } from '../components/editor/EditorToolbar';
import { PageScroller } from '../components/editor/PageScroller';
import { useEditor } from '../hooks/useEditor';

interface EditorPageProps {
  document: DocumentData;
  breadcrumbs: BreadcrumbItem[];
  sidebarItems: FileItem[];
  settings: SettingsData;
  onNavigateBreadcrumb: (path: string) => void;
  onGoBack: () => void;
  onOpenFile: (path: string) => void;
  onSaveFile: (path: string, content: string) => Promise<boolean>;
  onExport: (format: string) => void;
  onDeleteFile: () => void;
  onNewFile: () => void;
}

export function EditorPage({
  document,
  breadcrumbs,
  sidebarItems,
  settings,
  onNavigateBreadcrumb,
  onGoBack,
  onOpenFile,
  onSaveFile,
  onExport,
  onDeleteFile,
  onNewFile,
}: EditorPageProps) {
  const {
    mode,
    editContent,
    isModified,
    textareaRef,
    startEditing,
    cancelEditing,
    handleContentChange,
    switchTab,
    toolbarActions,
  } = useEditor(document);

  const [saving, setSaving] = useState(false);
  const [showExportMenu, setShowExportMenu] = useState(false);

  // References to active content containers for accurate 70% viewport scrolling
  const previewContainerRef = useRef<HTMLDivElement>(null);
  const codeTextareaRef = useRef<HTMLTextAreaElement>(null);

  // Automatically start in writable Edit Mode for new files and focus cursor
  useEffect(() => {
    if (document.is_new) {
      startEditing();
    }
  }, [document.is_new, startEditing]);

  const handleSave = async () => {
    setSaving(true);
    const success = await onSaveFile(document.path, editContent);
    setSaving(false);
    if (success) {
      cancelEditing();
    }
  };

  // Get currently active scrollable content container based on mode
  const getActiveScrollContainer = (): HTMLElement | null => {
    if (mode === 'preview') {
      return previewContainerRef.current;
    }
    if (mode === 'code') {
      return codeTextareaRef.current;
    }
    if (mode === 'editing') {
      return textareaRef.current;
    }
    return null;
  };

  // Page Scroller: Scroll down by 70% of active container visible height
  const handleScrollDown = () => {
    const container = getActiveScrollContainer();
    if (!container) return;
    const delta = container.clientHeight * 0.7;
    container.scrollBy({ top: delta, behavior: 'smooth' });
  };

  // Page Scroller: Scroll up by 70% of active container visible height
  const handleScrollUp = () => {
    const container = getActiveScrollContainer();
    if (!container) return;
    const delta = container.clientHeight * 0.7;
    container.scrollBy({ top: -delta, behavior: 'smooth' });
  };

  return (
    <div className="studio-editor-page flex-1 flex h-full overflow-hidden bg-github-bg select-none">
      {/* Main Document Content Area */}
      <div className="relative flex-1 flex flex-col h-full min-w-0 bg-github-bg">
        <div className="studio-breadcrumb"><Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} onBack={onGoBack}/></div>
        <div className="studio-document-toolbar">
          <div className="studio-document-name"><FileText size={16}/><span>{document.name}</span><button onClick={onGoBack} title="Close file"><X size={14}/></button></div>
          <div className="flex items-center gap-2">
            {mode !== 'editing' && <><button className={mode === 'preview' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('preview')}><Eye size={16}/> Preview</button><button className={mode === 'code' ? 'studio-mode active' : 'studio-mode'} onClick={() => switchTab('code')}><CodeIcon size={16}/> Code</button><button className="studio-mode" onClick={startEditing}><Edit3 size={16}/> Edit</button></>}
            <div className="relative"><button className="studio-mode" title="Export" onClick={() => setShowExportMenu(!showExportMenu)}><Download size={16}/></button>{showExportMenu && <div className="absolute right-0 top-full z-30 bg-github-card border border-github-border rounded p-2 w-36">{['html','pdf'].map(format => <button key={format} className="block p-2" onClick={() => {onExport(format); setShowExportMenu(false);}}>Export {format.toUpperCase()}</button>)}</div>}</div>
          </div>
        </div>
        {/* Toolbar when in Edit Mode */}
        {mode === 'editing' && <EditorToolbar actions={toolbarActions} />}

        {/* Central Viewport / Editor / Preview */}
        <div className="flex-1 flex flex-col min-h-0 overflow-hidden relative studio-document-body">
          {mode === 'preview' && (
            <MarkdownPreview
              content={document.content}
              containerRef={previewContainerRef}
            />
          )}

          {mode === 'code' && (
            <MarkdownEditor
              content={document.content}
              onChange={() => {}}
              settings={settings}
              readOnly={true}
              textareaRef={codeTextareaRef}
            />
          )}

          {mode === 'editing' && (
            <MarkdownEditor
              content={editContent}
              onChange={handleContentChange}
              settings={settings}
              textareaRef={textareaRef}
              readOnly={false}
            />
          )}

        </div>

        {/* Keep save controls only while editing. */}
        {mode === 'editing' && (
          <div className="px-6 py-3 border-t border-github-border flex items-center justify-end gap-2 bg-github-card">
            <button
              onClick={cancelEditing}
              className="px-4 py-1.5 text-xs text-github-text hover:bg-github-secondary rounded-md border border-github-border transition-colors cursor-pointer"
            >
              Cancel
            </button>
            <button
              onClick={handleSave}
              disabled={saving}
              className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-medium px-4 py-1.5 rounded-md transition-colors cursor-pointer"
            >
              <Save size={13} />
              <span>{saving ? 'Saving...' : 'Save Changes'}</span>
            </button>
          </div>
        )}
        <div className={mode === 'editing' ? "studio-scroller-anchor editing" : "studio-scroller-anchor"}>
          <PageScroller onScrollUp={handleScrollUp} onScrollDown={handleScrollDown} />
        </div>
      </div>
    </div>
  );
}
