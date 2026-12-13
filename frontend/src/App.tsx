import { copyText } from './utils/clipboard';
import { useKeyboardShortcuts } from './hooks/useKeyboardShortcuts';
import { FilePlus, FolderPlus, Pencil, Trash2, Copy } from 'lucide-react';
import { ContextMenu } from './components/common/ContextMenu';
import React, { useEffect, useState, useCallback } from 'react';
import { PythonApi } from './services/python-api';
import { useApp } from './hooks/useApp';
import { WelcomePage } from './pages/WelcomePage';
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
    updateSavedDocument,
    setCurrentFolder,
    updateSettings,
    initState,
    showToast,
    dismissToast,
  } = useApp();

  const [standalone,setStandalone] = useState(false);
  const [recentWorkspaces, setRecentWorkspaces] = useState<RecentWorkspace[]>([]);
  const [recentFiles, setRecentFiles] = useState<RecentFile[]>([]);
  const [folderItems, setFolderItems] = useState<FileItem[]>([]);
  const [folderName, setFolderName] = useState('');
  const [fileCount, setFileCount] = useState(0);
  const [folderCount, setFolderCount] = useState(0);
  const [sortBy, setSortBy] = useState('recently_modified');
  const [defaultWorkspaceBase, setDefaultWorkspaceBase] = useState('');

  const [menu, setMenu] = useState<{item: FileItem; x:number; y:number} | null>(null);
  const [creationTarget, setCreationTarget] = useState<{path:string; name:string} | null>(null);
  // Dialog states
  const [isWorkspaceDialogOpen, setWorkspaceDialogOpen] = useState(false);
  const [isFileDialogOpen, setFileDialogOpen] = useState(false);
  const [isFolderDialogOpen, setFolderDialogOpen] = useState(false);
  const [searchTarget, setSearchTarget] = useState<{path:string; line:number; query:string; stamp:number} | null>(null);
  const [isSearchDialogOpen, setSearchDialogOpen] = useState(false);
  const [renameTarget, setRenameTarget] = useState<{ path: string; name: string; isFile: boolean } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<{ path: string; name: string; isFile: boolean } | null>(null);

  // Initialize on mount
  useEffect(() => {
    async function loadInit() {
      try {
        const init = await PythonApi.getInitialState();
        initState(init);
        if(init.standalone && init.document){setStandalone(true);setDocument(init.document, [], []);return;}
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
  }, [initState,setDocument]);

  const [anchorTarget,setAnchorTarget] = useState('');
  const [navigationReset,setNavigationReset] = useState(0);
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
        setCurrentFolder(res.folder_path || path, res.breadcrumbs);
      } else {
        showToast(res.error || 'Failed to open folder', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Error opening folder', 'error');
    }
  }, [sortBy, setCurrentFolder, showToast]);

  useEffect(() => {
    if (state.view === "home" && state.workspace) void loadFolder(state.workspace.path);
  }, [state.view, state.workspace, loadFolder]);

  // Open a file helper
  const handleOpenFile = useCallback(async (path: string, linked = false) => {
    try {
      const res = await PythonApi.openFile(path);
      if (res.success && res.document) {
        if (!linked) { setNavigationReset(n=>n+1); setAnchorTarget(''); } else { setSearchTarget(null); setAnchorTarget(''); }
        setDocument(res.document, res.breadcrumbs || [], res.sidebar_items || []);
        setFolderItems(prev => [...prev]);
        // Refresh recent files
        void PythonApi.getInitialState().then(init=>{if (init.recent_files) setRecentFiles(init.recent_files);}).catch(()=>{});
        return true;
      } else {
        showToast(res.error || 'Failed to open file', 'error');
      }
    } catch (e: any) {
      showToast(e.message || 'Error opening file', 'error');
    }
    return false;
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
        updateSavedDocument(path, content, res.modified_at, res.word_count);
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
        setFolderItems(prev => [...prev]);
        showToast(`Deleted ${deleteTarget.name}`, 'success');
        if (state.view === "editor" && state.breadcrumbs.at(-2)) {
          loadFolder(state.breadcrumbs.at(-2)!.path);
        } else if (state.currentFolderPath) {
          loadFolder(state.currentFolderPath);
        } else if (state.view === 'editor') {
          if (state.breadcrumbs.length > 1) {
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
    try { await copyText(item.path); showToast('Path copied to clipboard', 'info'); } catch { showToast('Could not copy path', 'error'); }
  };

  // Reveal in explorer
  const handleReveal = async (item: FileItem) => {
    await PythonApi.revealInExplorer(item.path);
  };

  // Active folder for new items dialog
  const activeFolderPath = (state.view === "editor" ? state.breadcrumbs.at(-2)?.path : state.currentFolderPath) || state.workspace?.path || '';
  const activeFolderName = (state.view === "editor" ? state.breadcrumbs.at(-2)?.name : folderName) || state.workspace?.display_name || 'Workspace';

  const workspaceActive = !!state.workspace && ['home','category','editor'].includes(state.view);
  useKeyboardShortcuts({
    open: () => { if(state.view !== 'welcome') return false; void handleOpenExistingFolder(); },
    newFile: () => { if(!workspaceActive)return false; setCreationTarget(null);setFileDialogOpen(true); },
    newFolder: () => { if(!workspaceActive)return false; setCreationTarget(null);setFolderDialogOpen(true); },
    search: () => { if(!workspaceActive)return false;setSearchDialogOpen(true); },
  });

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
        {!standalone && <WorkspaceRail workspace={state.workspace} view={state.view} activePath={state.document?.path || state.currentFolderPath || state.workspace?.path}
          onHome={handleBackToProjects} onWorkspace={() => { if (state.workspace) loadFolder(state.workspace.path); }}
          onItemMenu={(item,x,y)=>setMenu({item,x,y})} onRenameItem={item=>setRenameTarget({path:item.path,name:item.name,isFile:!item.is_directory})} onDeleteItem={item=>setDeleteTarget({path:item.path,name:item.name,isFile:!item.is_directory})} onNewFile={() => {setCreationTarget(null);setFileDialogOpen(true);}} onNewFolder={() => {setCreationTarget(null);setFolderDialogOpen(true);}} treeRevision={folderItems}
          onSearch={() => setSearchDialogOpen(true)} onSettings={() => setView('settings')}
          onFolder={loadFolder} onFile={handleOpenFile} />}
      <main className="studio-content">
      {/* Dynamic Views */}
      {state.view === 'welcome' && (
        <WelcomePage
          onCreateWorkspace={() => setWorkspaceDialogOpen(true)}
          onOpenFolder={handleOpenExistingFolder}
          recentWorkspaces={recentWorkspaces}
          onOpenRecent={handleOpenRecentWorkspace}
          onRemoveRecent={handleRemoveRecent}
          onPinRecent={async (path, pinned) => {
            try { if (await PythonApi.pinRecentWorkspace(path,pinned)) setRecentWorkspaces(await PythonApi.getRecentWorkspaces()); else showToast('Could not update pin','error'); } catch { showToast('Could not update pin','error'); }
          }}
          onCopyRecent={async path => {
            try { if (await PythonApi.copyPathToClipboard(path)) showToast('Path copied to clipboard','info'); else showToast('Could not copy path','error'); } catch { showToast('Could not copy path','error'); }
          }}
          onOpenSettings={() => setView('settings')}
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
            if (state.breadcrumbs.length <= 1) {
              setView('home');
              refreshWorkspace();
            } else {
              loadFolder(state.breadcrumbs[state.breadcrumbs.length - 2].path);
            }
          }}
          onOpenFile={handleOpenFile}
          onOpenFolder={(path) => loadFolder(path)}
          onNewFile={() => {setCreationTarget(null);setFileDialogOpen(true);}}
          onNewFolder={() => {setCreationTarget(null);setFolderDialogOpen(true);}}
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
          key={standalone ? state.document.path : "workspace-editor"}
          standalone={standalone}
          navigationReset={navigationReset}
          onHistoryOpen={path=>handleOpenFile(path,true)}
          anchorTarget={anchorTarget}
          onAnchorTarget={setAnchorTarget}
          onLinkedDocument={(r) => {setDocument(r.document,r.breadcrumbs || [],r.sidebar_items || []);setFolderItems(prev=>[...prev]);}}
          searchTarget={searchTarget?.path === state.document.path ? searchTarget : null}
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
            if(standalone){void PythonApi.closeWindow();return;}
            if (state.breadcrumbs.length > 1) {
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
          onNewFile={() => {setCreationTarget(null);setFileDialogOpen(true);}}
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
      {menu && <ContextMenu position={menu} onClose={()=>setMenu(null)} items={[
        ...(menu.item.is_directory ? [
          {label:'New File',icon:<FilePlus size={15}/>,onClick:()=>{setCreationTarget(menu.item);setFileDialogOpen(true);}},
          {label:'New Folder',icon:<FolderPlus size={15}/>,onClick:()=>{setCreationTarget(menu.item);setFolderDialogOpen(true);}},
        ] : []),
        {label:'Copy Name',icon:<Copy size={15}/>,onClick:async()=>{try{await copyText(menu.item.name);showToast('Name copied','success');}catch{showToast('Could not copy name','error');}}},
        {label:'Rename',icon:<Pencil size={15}/>,onClick:()=>setRenameTarget({path:menu.item.path,name:menu.item.name,isFile:!menu.item.is_directory})},
        ...(!menu.item.is_directory ? [{label:'Copy Relative Path',icon:<Copy size={15}/>,onClick:async()=>{const root=state.workspace?.path;if(!root)return;const relative=menu.item.path.replace(/\\/g,'/').slice(root.replace(/\\/g,'/').replace(/\/$/,'').length+1);try{await copyText(relative);showToast('Relative path copied','success');}catch{showToast('Could not copy relative path','error');}}}] : []),
        {label:'Delete',icon:<Trash2 size={15}/>,danger:true,divider:true,onClick:()=>setDeleteTarget({path:menu.item.path,name:menu.item.name,isFile:!menu.item.is_directory})}
      ]}/>}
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
        onClose={() => {setFileDialogOpen(false);setCreationTarget(null);}}
        currentFolderPath={creationTarget?.path || activeFolderPath}
        currentFolderName={creationTarget?.name || activeFolderName}
        templates={state.templates}
        onCreated={(doc, bcs) => {
          setNavigationReset(n=>n+1);
          setDocument(doc, bcs);
          setFolderItems(prev => [...prev]);
          showToast(`Created ${doc.name}`, 'success');
        }}
      />

      <CreateFolderDialog
        isOpen={isFolderDialogOpen}
        onClose={() => {setFolderDialogOpen(false);setCreationTarget(null);}}
        currentFolderPath={creationTarget?.path || activeFolderPath}
        currentFolderName={creationTarget?.name || activeFolderName}
        onCreated={() => {
          setFolderItems(prev => [...prev]);
          showToast('Folder created', 'success');
          if (state.view === "editor" && state.breadcrumbs.at(-2)) {
            loadFolder(state.breadcrumbs.at(-2)!.path);
          } else if (state.currentFolderPath) {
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
          onRenamed={(newPath) => {
            setFolderItems(prev => [...prev]);
            if (state.view === "editor" && state.document?.path === renameTarget.path) { void handleOpenFile(newPath); return; }
            if (!renameTarget.isFile && state.currentFolderPath === renameTarget.path) { void loadFolder(newPath); return; }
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
          message={`Are you sure you want to delete "${deleteTarget.name}"? This item will be moved to the Recycle Bin.`}
          confirmLabel="Delete"
          danger={true}
        />
      )}

      <SearchDialog
        isOpen={isSearchDialogOpen}
        onClose={() => setSearchDialogOpen(false)}
        onOpenFolder={loadFolder}
        onOpenFile={(path,line,query) => { setSearchTarget(line ? {path,line,query:query || "",stamp:Date.now()} : null); void handleOpenFile(path); }}
      />

      {/* Custom Theme-Matching Tooltips */}
      <GlobalTooltip />

      {/* Toast notifications */}
      <ToastContainer toasts={state.toasts} onDismiss={dismissToast} />
    </div>
  );
}
