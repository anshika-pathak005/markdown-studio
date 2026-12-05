export interface Workspace {
  name: string;
  path: string;
  display_name: string;
  categories: CategoryInfo[];
  root_files?: FileItem[];
}

export interface CategoryInfo {
  name: string;
  path: string;
  file_count: number;
  folder_count?: number;
  modified_str?: string;
}

export interface FileItem {
  name: string;
  path: string;
  is_directory: boolean;
  is_markdown: boolean;
  modified_str: string;
  parent_name: string;
}

export interface DocumentData {
  name: string;
  path: string;
  content: string;
  title: string;
  modified_at: string;
  word_count: number;
  char_count: number;
  reading_time: string;
  is_new?: boolean;
}

export interface BreadcrumbItem {
  name: string;
  path: string;
}

export interface RecentWorkspace {
  name: string;
  path: string;
  last_opened: string;
  exists: boolean;
  pinned?: boolean;
}

export interface RecentFile {
  name: string;
  path: string;
  workspace?: string;
  last_opened: string;
}

export interface SettingsData {
  font_family: string;
  font_size: number;
  tab_size: number;
  word_wrap: boolean;
  line_numbers: boolean;
  autosave_interval: number;
  default_open_mode: string;
  default_sort: string;
  restore_last_session: boolean;
  confirm_before_delete: boolean;
  unsaved_warnings: boolean;
  default_workspace_base?: string;
}

export interface SearchResultItem {
  path: string;
  name: string;
  match_type: 'filename' | 'folder' | 'content';
  line_number?: number;
  line_text?: string;
  relative_location: string;
}

export type AppView = 'welcome' | 'home' | 'category' | 'editor' | 'settings';
