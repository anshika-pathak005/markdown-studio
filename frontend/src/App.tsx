import React, { useEffect, useState, useCallback } from 'react';
import { PythonApi } from './services/python-api';
import { useApp } from './hooks/useApp';
import { WelcomePage } from './pages/WelcomePage';
import { HomePage } from './pages/HomePage';
import { CategoryPage } from './pages/CategoryPage';
import { EditorPage } from './pages/EditorPage';
import { SettingsPage } from './pages/SettingsPage';
import { ToastContainer } from './components/common/Toast';
import { CreateWorkspaceDialog } from './components/dialogs/CreateWorkspaceDialog';
import { CreateFileDialog } from './components/dialogs/CreateFileDialog';
import { CreateFolderDialog } from './components/dialogs/CreateFolderDialog';
import { RenameDialog } from './components/dialogs/RenameDialog';
import { ConfirmDialog } from './components/dialogs/ConfirmDialog';
import { SearchDialog } from './components/dialogs/SearchDialog';
import { WorkspaceRail } from './components/layout/WorkspaceRail';
import { TitleBar } from './components/layout/TitleBar';
import { GlobalTooltip } from './components/common/Tooltip';
import type { RecentWorkspace, RecentFile, FileItem, DocumentData, BreadcrumbItem, CategoryInfo } from './types';

export default function App() {
  const {
    state,
    setView,
    setWorkspace,
    setDocument,
    setCurrentFolder,
    updateSettings,
    initState,
    showToast,
    dismissToast,
  } = useApp();

  const [recentWorkspaces, setRecentWorkspaces] = useState<RecentWorkspace[]>([]);
  const [recentFiles, setRecentFiles] = useState<RecentFile[]>([]);
  const [folderItems, setFolderItems] = useState<FileItem[]>([]);
  const [folderName, setFolderName] = useState('');
  const [fileCount, setFileCount] = useState(0);
  const [folderCount, setFolderCount] = useState(0);
  const [sortBy, setSortBy] = useState('recently_modified');
  const [defaultWorkspaceBase, setDefaultWorkspaceBase] = useState('');

  // Dialog states
  const [isWorkspaceDialogOpen, setWorkspaceDialogOpen] = useState(false);
  const [isFileDialogOpen, setFileDialogOpen] = useState(false);
  const [isFolderDialogOpen, setFolderDialogOpen] = useState(false);
  const [isSearchDialogOpen, setSearchDialogOpen] = useState(false);
  const [renameTarget, setRenameTarget] = useState<{ path: string; name: string; isFile: boolean } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<{ path: string; name: string; isFile: boolean } | null>(null);

  // Initialize on mount
  useEffect(() => {
    async function loadInit() {
      try {
        const init = await PythonApi.getInitialState();
        initState(init);
        if (init.default_workspace_base) {
          setDefaultWorkspaceBase(init.default_workspace_base);
        }
        if (init.recent_workspaces) {
          setRecentWorkspaces(init.recent_workspaces);
        }
        if (init.recent_files) {
          setRecentFiles(init.recent_files);
        }
        if (init.settings?.default_sort) {
          setSortBy(init.settings.default_sort);
        }
      } catch (e) {
        console.error('Failed to load initial state:', e);
      }
    }
    loadInit();
  }, [initState]);

  // Refresh active workspace categories
  const refreshWorkspace = useCallback(async () => {
    if (!state.workspace) return;
    try {
      const res = await PythonApi.openWorkspace(state.workspace.path);
      if (res.success && res.workspace) {
        setWorkspace(res.workspace);
      }
    } catch (e) {
      console.error('Error refreshing workspace:', e);
    }
  }, [state.workspace, setWorkspace]);

  // Load folder contents helper
  const loadFolder = useCallback(async (path: string, sort = sortBy) => {
    try {
      const res = await PythonApi.getFolderContents(path, sort);
      if (res.success) {
        setFolderName(res.folder_name);
        setFolderItems(res.items);
        setFileCount(res.file_count);
        setFolderCount(res.folder_count);
        setCurrentFolder(path, res.breadcrumbs);
      } else {
        showToast(res.error || 'Failed to open folder', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Error opening folder', 'error');
    }
  }, [sortBy, setCurrentFolder, showToast]);

  // Open a file helper
  const handleOpenFile = useCallback(async (path: string) => {
    try {
      const res = await PythonApi.openFile(path);
      if (res.success && res.document) {
        setDocument(res.document, res.breadcrumbs || [], res.sidebar_items || []);
        // Refresh recent files
        const init = await PythonApi.getInitialState();
        if (init.recent_files) setRecentFiles(init.recent_files);
      } else {
        showToast(res.error || 'Failed to open file', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Error opening file', 'error');
    }
  }, [setDocument, showToast]);

  // Open existing folder as Root Workspace
  const handleOpenExistingFolder = async () => {
    const selected = await PythonApi.browseFolder(defaultWorkspaceBase || undefined);
    if (selected) {
      const res = await PythonApi.openWorkspace(selected);
      if (res.success && res.workspace) {
        setWorkspace(res.workspace);
        const rws = await PythonApi.getRecentWorkspaces();
        setRecentWorkspaces(rws);
        showToast(`Opened project: ${res.workspace.display_name}`, 'success');
      } else {
        showToast(res.error || 'Could not open folder', 'error');
      }
    }
  };

  // Open recent workspace
  const handleOpenRecentWorkspace = async (path: string) => {
    const res = await PythonApi.openWorkspace(path);
    if (res.success && res.workspace) {
      setWorkspace(res.workspace);
      const rws = await PythonApi.getRecentWorkspaces();
      setRecentWorkspaces(rws);
      showToast(`Opened project: ${res.workspace.display_name}`, 'success');
    } else {
      const rws = await PythonApi.getRecentWorkspaces();
      setRecentWorkspaces(rws);
      showToast(res.error || 'Could not open folder', 'error');
    }
  };

  const handleRemoveRecent = async (path: string) => {
    await PythonApi.removeRecentWorkspace(path);
    setRecentWorkspaces((prev) => prev.filter((r) => r.path !== path));
  };

  const handleBackToProjects = useCallback(async () => {
    setView('welcome');
    try {
      const rws = await PythonApi.getRecentWorkspaces();
      setRecentWorkspaces(rws);
    } catch (e) {
      console.error('Failed to refresh projects list:', e);
    }
  }, [setView]);

  // Import an existing folder into current workspace as a category
  const handleImportFolder = async () => {
    const selected = await PythonApi.browseFolder();
    if (selected && state.workspace) {
      const res = await PythonApi.importFolderAsCategory(selected);
      if (res.success && res.workspace) {
        setWorkspace(res.workspace);
        showToast('Folder added as category', 'success');
      } else {
        showToast(res.error || 'Failed to add folder', 'error');
      }
    }
  };

  // Save document
  const handleSaveFile = async (path: string, content: string): Promise<boolean> => {
    try {
      const res = await PythonApi.saveFile(path, content);
      if (res.success) {
        if (state.document && state.document.path === path) {
          setDocument(
            {
              ...state.document,
              content,
              modified_at: res.modified_at || state.document.modified_at,
              word_count: res.word_count || state.document.word_count,
              is_new: false,
            },
            state.breadcrumbs,
            state.sidebarItems
          );
        }
        showToast('File saved successfully', 'success');
        return true;
      } else {
        showToast(res.error || 'Failed to save file', 'error');
        return false;
      }
    } catch (e: any) {
      showToast(e.message || 'Error saving file', 'error');
      return false;
    }
  };

  // Export document
  const handleExport = async (format: string) => {
    if (!state.document) return;
    try {
      const res = await PythonApi.exportDocument(state.document.path, format);
      if (res.success && res.out_path) {
        showToast(`Exported to ${res.out_path}`, 'success');
      } else {
        showToast(res.error || 'Export failed', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Export error', 'error');
    }
  };

  // Perform delete
  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    try {
      const res = await PythonApi.deleteItem(deleteTarget.path, deleteTarget.isFile);
      if (res.success) {
        showToast(`Deleted ${deleteTarget.name}`, 'success');
        if (state.currentFolderPath) {
          loadFolder(state.currentFolderPath);
        } else if (state.view === 'editor') {
          if (state.breadcrumbs.length > 2) {
            loadFolder(state.breadcrumbs[state.breadcrumbs.length - 2].path);
          } else {
            setView('home');
            refreshWorkspace();
          }
        } else if (state.view === 'home') {
          refreshWorkspace();
        }
      } else {
        showToast(res.error || 'Failed to delete item', 'error');
      }
    } finally {
      setDeleteTarget(null);
    }
  };

  // Perform duplicate
  const handleDuplicate = async (item: FileItem) => {
    try {
      const res = await PythonApi.duplicateFile(item.path);
      if (res.success) {
        showToast(`Duplicated ${item.name}`, 'success');
        if (state.currentFolderPath) loadFolder(state.currentFolderPath);
      } else {
        showToast(res.error || 'Failed to duplicate', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Error duplicating', 'error');
    }
  };

  // Copy path
  const handleCopyPath = async (item: FileItem) => {
    await PythonApi.copyPathToClipboard(item.path);
    showToast('Path copied to clipboard', 'info');
  };

  // Reveal in explorer
  const handleReveal = async (item: FileItem) => {
    await PythonApi.revealInExplorer(item.path);
  };

  // Active folder for new items dialog
  const activeFolderPath = state.currentFolderPath || state.workspace?.path || '';
  const activeFolderName = folderName || state.workspace?.display_name || 'Workspace';

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-github-bg text-github-text">
      {/* Modern Custom Window TitleBar (Frameless) */}
      <TitleBar
        title="Markdown Studio"
        subtitle={
          state.view === 'editor' && state.document
            ? state.document.name
            : state.workspace
            ? state.workspace.display_name
            : undefined
        }
      />

      <div className="studio-shell">
        <WorkspaceRail workspace={state.workspace} view={state.view} activePath={state.document?.path || state.currentFolderPath || undefined}
          onHome={handleBackToProjects} onWorkspace={() => { setCurrentFolder(null); refreshWorkspace(); }}
          onSearch={() => setSearchDialogOpen(true)} onSettings={() => setView('settings')}
          onFolder={loadFolder} onFile={handleOpenFile} />
      <main className="studio-content">
      {/* Dynamic Views */}
      {state.view === 'welcome' && (
        <WelcomePage
          onCreateWorkspace={() => setWorkspaceDialogOpen(true)}
          onOpenFolder={handleOpenExistingFolder}
          recentWorkspaces={recentWorkspaces}
          onOpenRecent={handleOpenRecentWorkspace}
          onRemoveRecent={handleRemoveRecent}
          onOpenSettings={() => setView('settings')}
        />
      )}

      {state.view === 'home' && state.workspace && (
        <HomePage
          workspace={state.workspace}
          recentFiles={recentFiles.filter(file => file.path.toLowerCase().replace(/\\/g, "/").startsWith(state.workspace!.path.toLowerCase().replace(/\\/g, "/").replace(/\/$/, "") + "/"))}
          onOpenCategory={(path) => loadFolder(path)}
          onOpenFile={handleOpenFile}
          onSearch={() => setSearchDialogOpen(true)}
          onNewCategory={() => {
            setCurrentFolder(null);
            setFolderDialogOpen(true);
          }}
          onImportFolder={handleImportFolder}
          onNewFile={() => {
            setCurrentFolder(null);
            setFileDialogOpen(true);
          }}
          onBackToProjects={handleBackToProjects}
          onOpenSettings={() => setView('settings')}
          onRenameCategory={(cat) =>
            setRenameTarget({ path: cat.path, name: cat.name, isFile: false })
          }
          onDeleteCategory={(cat) =>
            setDeleteTarget({ path: cat.path, name: cat.name, isFile: false })
          }
          onRevealCategory={(cat) => PythonApi.revealInExplorer(cat.path)}
          onRevealWorkspace={() => state.workspace && PythonApi.revealInExplorer(state.workspace.path)}
        />
      )}

      {state.view === 'category' && (
        <CategoryPage
          folderName={folderName}
          folderPath={state.currentFolderPath || ''}
          breadcrumbs={state.breadcrumbs}
          items={folderItems}
          fileCount={fileCount}
          folderCount={folderCount}
          sortBy={sortBy}
          sortOptions={state.sortOptions}
          onNavigateBreadcrumb={(path) => {
            if (state.workspace && path === state.workspace.path) {
              setView('home');
              refreshWorkspace();
            } else {
              loadFolder(path);
            }
          }}
          onGoBack={() => {
            if (state.breadcrumbs.length <= 2) {
              setView('home');
              refreshWorkspace();
            } else {
              loadFolder(state.breadcrumbs[state.breadcrumbs.length - 2].path);
            }
          }}
          onOpenFile={handleOpenFile}
          onOpenFolder={(path) => loadFolder(path)}
          onNewFile={() => setFileDialogOpen(true)}
          onNewFolder={() => setFolderDialogOpen(true)}
          onRename={(item) =>
            setRenameTarget({ path: item.path, name: item.name, isFile: !item.is_directory })
          }
          onDelete={(item) =>
            setDeleteTarget({ path: item.path, name: item.name, isFile: !item.is_directory })
          }
          onDuplicate={handleDuplicate}
          onCopyPath={handleCopyPath}
          onReveal={handleReveal}
          onChangeSort={(sort) => {
            setSortBy(sort);
            if (state.currentFolderPath) loadFolder(state.currentFolderPath, sort);
          }}
        />
      )}

      {state.view === 'editor' && state.document && (
        <EditorPage
          document={state.document}
          breadcrumbs={state.breadcrumbs}
          sidebarItems={state.sidebarItems}
          settings={state.settings}
          onNavigateBreadcrumb={(path) => {
            if (state.workspace && path === state.workspace.path) {
              setView('home');
              refreshWorkspace();
            } else {
              loadFolder(path);
            }
          }}
          onGoBack={() => {
            if (state.breadcrumbs.length > 2) {
              loadFolder(state.breadcrumbs[state.breadcrumbs.length - 2].path);
            } else {
              setView('home');
              refreshWorkspace();
            }
          }}
          onOpenFile={handleOpenFile}
          onSaveFile={handleSaveFile}
          onExport={handleExport}
          onDeleteFile={() =>
            setDeleteTarget({
              path: state.document!.path,
              name: state.document!.name,
              isFile: true,
            })
          }
          onNewFile={() => setFileDialogOpen(true)}
        />
      )}

      {state.view === 'settings' && (
        <SettingsPage
          settings={state.settings}
          activeWorkspacePath={state.workspace?.path}
          onSaveSettings={async (newSettings) => {
            const success = await PythonApi.saveSettings(newSettings);
            if (success) {
              updateSettings({ ...state.settings, ...newSettings });
              if (newSettings.default_workspace_base !== undefined) {
                setDefaultWorkspaceBase(newSettings.default_workspace_base);
              }
              showToast('Settings saved', 'success');
              return true;
            }
            showToast('Failed to save settings', 'error');
            return false;
          }}
          onGoBack={() => {
            if (state.workspace) {
              setView('home');
            } else {
              setView('welcome');
            }
          }}
          onRevealWorkspace={() => state.workspace && PythonApi.revealInExplorer(state.workspace.path)}
        />
      )}

      </main>
      </div>
      {/* Global Dialogs */}
      <CreateWorkspaceDialog
        isOpen={isWorkspaceDialogOpen}
        onClose={() => setWorkspaceDialogOpen(false)}
        defaultLocation={defaultWorkspaceBase}
        onCreated={async (ws) => {
          setWorkspace(ws);
          const rws = await PythonApi.getRecentWorkspaces();
          setRecentWorkspaces(rws);
          showToast(`Project created: ${ws.display_name}`, 'success');
        }}
      />

      <CreateFileDialog
        isOpen={isFileDialogOpen}
        onClose={() => setFileDialogOpen(false)}
        currentFolderPath={activeFolderPath}
        currentFolderName={activeFolderName}
        templates={state.templates}
        onCreated={(doc, bcs) => {
          setDocument(doc, bcs);
          showToast(`Created ${doc.name}`, 'success');
        }}
      />

      <CreateFolderDialog
        isOpen={isFolderDialogOpen}
        onClose={() => setFolderDialogOpen(false)}
        currentFolderPath={activeFolderPath}
        currentFolderName={activeFolderName}
        onCreated={() => {
          showToast('Folder created', 'success');
          if (state.currentFolderPath) {
            loadFolder(state.currentFolderPath);
          } else if (state.workspace) {
            refreshWorkspace();
          }
        }}
      />

      {renameTarget && (
        <RenameDialog
          isOpen={true}
          onClose={() => setRenameTarget(null)}
          itemPath={renameTarget.path}
          itemName={renameTarget.name}
          isFile={renameTarget.isFile}
          onRenamed={() => {
            showToast('Renamed item', 'success');
            if (state.currentFolderPath) {
              loadFolder(state.currentFolderPath);
            } else {
              refreshWorkspace();
            }
          }}
        />
      )}

      {deleteTarget && (
        <ConfirmDialog
          isOpen={true}
          onClose={() => setDeleteTarget(null)}
          onConfirm={handleConfirmDelete}
          title={`Delete ${deleteTarget.isFile ? 'File' : 'Folder'}`}
          message={`Are you sure you want to delete "${deleteTarget.name}"? This action cannot be undone.`}
          confirmLabel="Delete"
          danger={true}
        />
      )}

      <SearchDialog
        isOpen={isSearchDialogOpen}
        onClose={() => setSearchDialogOpen(false)}
        onOpenFile={handleOpenFile}
      />

      {/* Custom Theme-Matching Tooltips */}
      <GlobalTooltip />

      {/* Toast notifications */}
      <ToastContainer toasts={state.toasts} onDismiss={dismissToast} />
    </div>
  );
}
