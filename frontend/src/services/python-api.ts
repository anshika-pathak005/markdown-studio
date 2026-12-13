import type {
  Workspace,
  FileItem,
  DocumentData,
  BreadcrumbItem,
  RecentWorkspace,
  RecentFile,
  SettingsData,
  SearchResultItem,
} from '../types';

declare global {
  interface Window {
    pywebview?: {
      api: {
        get_initial_state: () => Promise<any>;
        windows_integration?: (action: 'status'|'register'|'remove'|'hide_console_on'|'hide_console_off') => Promise<{success:boolean;registered:boolean;present?:boolean;hideConsole?:boolean;error?:string}>;
        poll_open_request?: () => Promise<{token?:string;name?:string;error?:string}|null>;
        finish_open_request?: (token:string,action:string,content?:string) => Promise<{success:boolean;error?:string;document?:DocumentData}>;
        set_dirty?: (dirty:boolean)=>Promise<void>;
        create_workspace: (name: string, location: string) => Promise<{ success: boolean; error?: string; workspace?: Workspace }>;
        open_workspace: (path: string) => Promise<{ success: boolean; error?: string; workspace?: Workspace }>;
        get_recent_workspaces: () => Promise<RecentWorkspace[]>;
        pin_recent_workspace: (path: string, pinned: boolean) => Promise<boolean>;
        remove_recent_workspace: (path: string) => Promise<boolean>;
        browse_folder: (initialDirectory?: string) => Promise<string | null>;
        import_folder_as_category: (sourcePath: string) => Promise<{ success: boolean; error?: string; workspace?: Workspace }>;
        get_folder_contents: (path: string, sortBy?: string) => Promise<{
          success: boolean;
          error?: string;
          folder_name: string;
          folder_path: string;
          breadcrumbs: BreadcrumbItem[];
          items: FileItem[];
          file_count: number;
          folder_count: number;
        }>;
        create_folder: (name: string, parentPath: string) => Promise<{ success: boolean; error?: string; path?: string }>;
        create_file: (name: string, location: string, template: string) => Promise<{
          success: boolean;
          error?: string;
          path?: string;
          document?: DocumentData;
          breadcrumbs?: BreadcrumbItem[];
        }>;
        open_file: (path: string) => Promise<{
          success: boolean;
          error?: string;
          document?: DocumentData;
          breadcrumbs?: BreadcrumbItem[];
          sidebar_items?: FileItem[];
          parent_name?: string;
        }>;
        save_file: (path: string, content: string) => Promise<{
          success: boolean;
          error?: string;
          modified_at?: string;
          word_count?: number;
        }>;
        rename_item: (path: string, newName: string, isFile: boolean) => Promise<{ success: boolean; error?: string; new_path?: string }>;
        delete_item: (path: string, isFile: boolean) => Promise<{ success: boolean; error?: string }>;
        duplicate_file: (path: string) => Promise<{ success: boolean; error?: string; new_path?: string }>;
        save_media: (source: string, data: string) => Promise<{success:boolean;path?:string;error?:string}>;
        copy_text_to_clipboard: (text: string) => Promise<boolean>;
        copy_path_to_clipboard: (path: string) => Promise<boolean>;
        reveal_in_explorer: (path: string) => Promise<boolean>;
        search_workspace: (query: string) => Promise<SearchResultItem[]>;
        export_document: (path: string, format: string) => Promise<{ success: boolean; error?: string; out_path?: string }>;
        get_settings: () => Promise<SettingsData>;
        save_settings: (settings: Partial<SettingsData>) => Promise<boolean>;
        minimize_window?: () => Promise<boolean>;
        toggle_maximize_window?: () => Promise<boolean>;
        close_window?: () => Promise<boolean>;
        start_drag?: () => Promise<void>;
      };
    };
  }
}

// Wait for pywebview to be ready if running inside desktop app
function waitForPywebview(): Promise<void> {
  if (window.pywebview?.api) {
    return Promise.resolve();
  }
  return new Promise((resolve) => {
    const handler = () => {
      window.removeEventListener('pywebviewready', handler);
      resolve();
    };
    window.addEventListener('pywebviewready', handler);
    setTimeout(resolve, 300);
  });
}

export const PythonApi = {
  async getInitialState() {
    await waitForPywebview();
    if (window.pywebview?.api?.get_initial_state) {
      return await window.pywebview.api.get_initial_state();
    }
    // Clean fallback development state - NO dummy data
    return {
      app_name: "Markdown Studio",
      default_workspace_base: "",
      workspace: null,
      recent_workspaces: [],
      recent_files: [],
      settings: {
        font_family: "Consolas",
        font_size: 14,
        tab_size: 4,
        word_wrap: true,
        line_numbers: true,
        autosave_interval: 0,
        default_open_mode: "preview",
        default_sort: "recently_modified",
        restore_last_session: true,
        confirm_before_delete: true,
        unsaved_warnings: true,
        default_workspace_base: "",
      },
      templates: [
        "Blank Document",
        "Project Documentation",
        "Meeting Notes",
        "Learning Notes",
        "API Documentation",
        "Technical Documentation",
        "Daily Notes",
      ],
      sort_options: {
        recently_modified: "Recently Modified",
        recently_created: "Recently Created",
        oldest_first: "Oldest First",
        newest_first: "Newest First",
        alpha_az: "Name A-Z",
        alpha_za: "Name Z-A",
      },
    };
  },

  async createWorkspace(name: string, location: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.create_workspace) {
      return await window.pywebview.api.create_workspace(name, location);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async openWorkspace(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.open_workspace) {
      return await window.pywebview.api.open_workspace(path);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async getRecentWorkspaces() {
    await waitForPywebview();
    if (window.pywebview?.api?.get_recent_workspaces) {
      return await window.pywebview.api.get_recent_workspaces();
    }
    return [];
  },

  async pinRecentWorkspace(path: string, pinned: boolean) {
    await waitForPywebview();
    return await window.pywebview?.api?.pin_recent_workspace?.(path, pinned) ?? false;
  },

  async removeRecentWorkspace(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.remove_recent_workspace) {
      return await window.pywebview.api.remove_recent_workspace(path);
    }
    return true;
  },

  async browseFolder(initialDirectory?: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.browse_folder) {
      return await window.pywebview.api.browse_folder(initialDirectory);
    }
    return null;
  },

  async importFolderAsCategory(sourcePath: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.import_folder_as_category) {
      return await window.pywebview.api.import_folder_as_category(sourcePath);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async getFolderContents(path: string, sortBy = "recently_modified") {
    await waitForPywebview();
    if (window.pywebview?.api?.get_folder_contents) {
      return await window.pywebview.api.get_folder_contents(path, sortBy);
    }
    return {
      success: false,
      error: "PyWebView API not available",
      folder_name: "",
      folder_path: "",
      breadcrumbs: [],
      items: [],
      file_count: 0,
      folder_count: 0,
    };
  },

  async createFolder(name: string, parentPath: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.create_folder) {
      return await window.pywebview.api.create_folder(name, parentPath);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async createFile(name: string, location: string, template: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.create_file) {
      return await window.pywebview.api.create_file(name, location, template);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async openFile(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.open_file) {
      return await window.pywebview.api.open_file(path);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async saveFile(path: string, content: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.save_file) {
      return await window.pywebview.api.save_file(path, content);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async renameItem(path: string, newName: string, isFile: boolean) {
    await waitForPywebview();
    if (window.pywebview?.api?.rename_item) {
      return await window.pywebview.api.rename_item(path, newName, isFile);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async deleteItem(path: string, isFile: boolean) {
    await waitForPywebview();
    if (window.pywebview?.api?.delete_item) {
      return await window.pywebview.api.delete_item(path, isFile);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async duplicateFile(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.duplicate_file) {
      return await window.pywebview.api.duplicate_file(path);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async copyPathToClipboard(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.copy_path_to_clipboard) {
      return await window.pywebview.api.copy_path_to_clipboard(path);
    }
    try {
      await navigator.clipboard.writeText(path);
      return true;
    } catch {
      return false;
    }
  },

  async revealInExplorer(path: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.reveal_in_explorer) {
      return await window.pywebview.api.reveal_in_explorer(path);
    }
    return false;
  },

  async searchWorkspace(query: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.search_workspace) {
      return await window.pywebview.api.search_workspace(query);
    }
    return [];
  },

  async exportDocument(path: string, format: string) {
    await waitForPywebview();
    if (window.pywebview?.api?.export_document) {
      return await window.pywebview.api.export_document(path, format);
    }
    return { success: false, error: "PyWebView API not available" };
  },

  async getSettings() {
    await waitForPywebview();
    if (window.pywebview?.api?.get_settings) {
      return await window.pywebview.api.get_settings();
    }
    return {
      font_family: "Consolas",
      font_size: 14,
      tab_size: 4,
      word_wrap: true,
      line_numbers: true,
      autosave_interval: 0,
      default_open_mode: "preview",
      default_sort: "recently_modified",
      restore_last_session: true,
      confirm_before_delete: true,
      unsaved_warnings: true,
      default_workspace_base: "",
    };
  },

  async saveSettings(settings: Partial<SettingsData>) {
    await waitForPywebview();
    if (window.pywebview?.api?.save_settings) {
      return await window.pywebview.api.save_settings(settings);
    }
    return true;
  },

  async minimizeWindow() {
    await waitForPywebview();
    if (window.pywebview?.api?.minimize_window) {
      return await window.pywebview.api.minimize_window();
    }
    return false;
  },

  async toggleMaximizeWindow() {
    await waitForPywebview();
    if (window.pywebview?.api?.toggle_maximize_window) {
      return await window.pywebview.api.toggle_maximize_window();
    }
    return false;
  },

  async closeWindow() {
    await waitForPywebview();
    if (window.pywebview?.api?.close_window) {
      return await window.pywebview.api.close_window();
    }
    return false;
  },

  startDrag() {
    if (window.pywebview?.api?.start_drag) {
      window.pywebview.api.start_drag();
    }
  },
};
