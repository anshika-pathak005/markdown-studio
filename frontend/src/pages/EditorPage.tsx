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
    <div className="flex-1 flex h-full overflow-hidden bg-github-bg select-none">
      {/* Collapsible Left Explorer Sidebar */}
      <div className="w-64 border-r border-github-border bg-github-sidebar flex flex-col flex-shrink-0">
        <div className="p-3 border-b border-github-border flex items-center justify-between">
          <span className="text-xs font-semibold text-github-muted tracking-wider uppercase">
            EXPLORER
          </span>
          <button
            onClick={onNewFile}
            className="p-1 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded transition-colors"
            data-tooltip="New File"
          >
            <FilePlus size={14} />
          </button>
        </div>

        {/* Explorer tree / items list */}
        <div className="flex-1 overflow-y-auto p-2 space-y-0.5">
          {sidebarItems && sidebarItems.length > 0 ? (
            sidebarItems.map((item) => {
              const isSelected = item.path === document.path;
              return (
                <div
                  key={item.path}
                  onClick={() => !item.is_directory && onOpenFile(item.path)}
                  className={`flex items-center gap-2 px-2.5 py-1.5 rounded-md text-xs cursor-pointer transition-colors ${
                    isSelected
                      ? 'studio-active bg-github-selected text-github-text font-medium border border-github-border/80'
                      : 'text-github-secondaryText hover:text-github-text hover:bg-github-secondary/40'
                  }`}
                >
                  {item.is_directory ? (
                    <Folder size={14} className="text-github-secondaryText flex-shrink-0" />
                  ) : (
                    <FileText size={14} className="text-github-blue flex-shrink-0" />
                  )}
                  <span className="truncate flex-1">{item.name}</span>
                </div>
              );
            })
          ) : (
            <div className="text-xs text-github-muted p-2">No files in directory</div>
          )}
        </div>
      </div>

      {/* Main Document Content Area */}
      <div className="flex-1 flex flex-col h-full min-w-0 bg-github-bg">
        {/* Top Header Bar */}
        <div className="px-6 py-3 border-b border-github-border flex items-center justify-between bg-github-bg">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={onGoBack}
              className="p-1.5 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-md border border-transparent hover:border-github-border transition-colors flex items-center justify-center cursor-pointer"
              data-tooltip="Back"
            >
              <ArrowLeft size={15} />
            </button>
            <Breadcrumb items={breadcrumbs} onNavigate={onNavigateBreadcrumb} />
          </div>

          <div className="flex items-center gap-2">
            {/* Status indicator */}
            {mode === 'editing' ? (
              <span className="px-2 py-0.5 text-xs font-semibold rounded bg-[#252525] text-github-editing border border-[#2d2d2d]">
                Editing
              </span>
            ) : (
              <span className="px-2 py-0.5 text-xs font-semibold rounded bg-[#252525] text-github-successText border border-[#2d2d2d]">
                Saved
              </span>
            )}

            {/* Mode toggle / Edit button */}
            {mode !== 'editing' ? (
              <>
                <button
                  onClick={startEditing}
                  className="flex items-center gap-1.5 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-medium px-3 py-1.5 rounded-md transition-colors cursor-pointer"
                >
                  <Edit3 size={13} />
                  <span>Edit</span>
                </button>

                <div className="relative">
                  <button
                    onClick={() => setShowExportMenu(!showExportMenu)}
                    className="p-1.5 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded transition-colors cursor-pointer"
                    data-tooltip="Export file"
                  >
                    <Download size={15} />
                  </button>

                  {showExportMenu && (
                    <div className="absolute right-0 top-full mt-1 w-32 bg-github-card border border-github-border rounded-md shadow-xl py-1 z-30">
                      <button
                        onClick={() => {
                          onExport('html');
                          setShowExportMenu(false);
                        }}
                        className="w-full text-left px-3 py-1.5 text-xs text-github-text hover:bg-github-secondary cursor-pointer"
                      >
                        Export as HTML
                      </button>
                      <button
                        onClick={() => {
                          onExport('pdf');
                          setShowExportMenu(false);
                        }}
                        className="w-full text-left px-3 py-1.5 text-xs text-github-text hover:bg-github-secondary cursor-pointer"
                      >
                        Export as PDF
                      </button>
                    </div>
                  )}
                </div>
              </>
            ) : null}
          </div>
        </div>

        {/* Secondary Sub-Bar (Tabs & Metadata) */}
        <div className="px-6 py-2 border-b border-github-border/60 flex items-center justify-between bg-github-bg text-xs">
          <div className="flex items-center gap-2">
            {mode !== 'editing' ? (
              <div className="flex items-center bg-github-card p-0.5 rounded-md border border-github-border">
                <button
                  onClick={() => switchTab('preview')}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs transition-colors cursor-pointer ${
                    mode === 'preview'
                      ? 'studio-tab-active bg-github-secondary text-github-text font-medium shadow-sm'
                      : 'text-github-secondaryText hover:text-github-text'
                  }`}
                >
                  <Eye size={13} />
                  <span>Preview</span>
                </button>
                <button
                  onClick={() => switchTab('code')}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs transition-colors cursor-pointer ${
                    mode === 'code'
                      ? 'studio-tab-active bg-github-secondary text-github-text font-medium shadow-sm'
                      : 'text-github-secondaryText hover:text-github-text'
                  }`}
                >
                  <CodeIcon size={13} />
                  <span>Code</span>
                </button>
              </div>
            ) : (
              <span className="text-github-secondaryText font-medium">Source Editor</span>
            )}
          </div>

          <div className="text-github-muted text-xs">
            {document.modified_at && <span>Last Modified: {document.modified_at}</span>}
          </div>
        </div>

        {/* Toolbar when in Edit Mode */}
        {mode === 'editing' && <EditorToolbar actions={toolbarActions} />}

        {/* Central Viewport / Editor / Preview */}
        <div className="flex-1 flex flex-col min-h-0 overflow-hidden relative">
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

          {/* Floating Page Scroller: Visible in all 3 modes while Markdown file is open */}
          <PageScroller onScrollUp={handleScrollUp} onScrollDown={handleScrollDown} />
        </div>

        {/* Bottom Bar: Action bar during edit OR Status bar during view */}
        {mode === 'editing' ? (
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
        ) : (
          <div className="px-6 py-2 border-t border-github-border/60 flex items-center justify-between text-xs text-github-muted bg-github-bg">
            <div>Markdown</div>
            <div className="flex items-center gap-4">
              <span>Words: {document.word_count || 0}</span>
              <span>Characters: {document.char_count || 0}</span>
              {document.reading_time && <span>{document.reading_time}</span>}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
