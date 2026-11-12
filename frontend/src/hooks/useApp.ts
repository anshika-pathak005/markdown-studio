import { useState, useCallback } from 'react';
import {
  AppView,
  Workspace,
  DocumentData,
  BreadcrumbItem,
  FileItem,
  SettingsData,
} from '../types';

export interface Toast {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info';
}

export interface AppState {
  view: AppView;
  workspace: Workspace | null;
  document: DocumentData | null;
  breadcrumbs: BreadcrumbItem[];
  sidebarItems: FileItem[];
  currentFolderPath: string | null;
  settings: SettingsData;
  templates: string[];
  sortOptions: Record<string, string>;
  toasts: Toast[];
  isLoading: boolean;
}

const defaultSettings: SettingsData = {
  font_family: 'Consolas',
  font_size: 14,
  tab_size: 4,
  word_wrap: true,
  line_numbers: true,
  autosave_interval: 0,
  default_open_mode: 'preview',
  default_sort: 'recently_modified',
  restore_last_session: true,
  confirm_before_delete: true,
  unsaved_warnings: true,
};

export function useApp() {
  const [state, setState] = useState<AppState>({
    view: 'welcome',
    workspace: null,
    document: null,
    breadcrumbs: [],
    sidebarItems: [],
    currentFolderPath: null,
    settings: defaultSettings,
    templates: ['Blank Document', 'Project Documentation', 'Meeting Notes', 'Learning Notes', 'API Documentation', 'Technical Documentation', 'Daily Notes'],
    sortOptions: {
      recently_modified: 'Recently Modified',
      recently_created: 'Recently Created',
      oldest_first: 'Oldest First',
      newest_first: 'Newest First',
      alpha_az: 'Name A-Z',
      alpha_za: 'Name Z-A',
    },
    toasts: [],
    isLoading: false,
  });

  const setView = useCallback((view: AppView) => {
    setState(s => ({ ...s, view }));
  }, []);

  const setWorkspace = useCallback((workspace: Workspace | null) => {
    setState(s => ({
      ...s,
      workspace,
      view: workspace ? 'home' : 'welcome',
      document: null,
      breadcrumbs: [],
      sidebarItems: [],
      currentFolderPath: null,
    }));
  }, []);

  const setDocument = useCallback((document: DocumentData | null, breadcrumbs: BreadcrumbItem[] = [], sidebarItems: FileItem[] = []) => {
    setState(s => ({
      ...s,
      document,
      breadcrumbs,
      sidebarItems,
      view: document ? 'editor' : s.view,
    }));
  }, []);

  const setCurrentFolder = useCallback((path: string | null, breadcrumbs: BreadcrumbItem[] = []) => {
    setState(s => ({
      ...s,
      currentFolderPath: path,
      breadcrumbs,
      view: path ? 'category' : 'home',
      document: null,
    }));
  }, []);

  const updateSettings = useCallback((settings: SettingsData) => {
    setState(s => ({ ...s, settings }));
  }, []);

  const setLoading = useCallback((isLoading: boolean) => {
    setState(s => ({ ...s, isLoading }));
  }, []);

  const initState = useCallback((data: any) => {
    setState(s => ({
      ...s,
      workspace: data.workspace || null,
      view: data.workspace ? 'home' : 'welcome',
      settings: data.settings || defaultSettings,
      templates: data.templates || s.templates,
      sortOptions: data.sort_options || s.sortOptions,
    }));
  }, []);

  const showToast = useCallback((message: string, type: Toast['type'] = 'info') => {
    const id = Date.now().toString();
    setState(s => ({
      ...s,
      toasts: [...s.toasts, { id, message, type }],
    }));
    setTimeout(() => {
      setState(s => ({ ...s, toasts: s.toasts.filter(t => t.id !== id) }));
    }, 3500);
  }, []);

  const dismissToast = useCallback((id: string) => {
    setState(s => ({ ...s, toasts: s.toasts.filter(t => t.id !== id) }));
  }, []);

  return {
    state,
    setView,
    setWorkspace,
    setDocument,
    setCurrentFolder,
    updateSettings,
    setLoading,
    initState,
    showToast,
    dismissToast,
  };
}
