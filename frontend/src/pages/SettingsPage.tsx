import { shortcuts } from '../config/shortcuts';
import ThemedSelect from "../components/common/ThemedSelect";
import React, { useState, useEffect } from 'react';
import {
  ArrowLeft,
  Save,
  Check,
  Folder,
  FolderOpen,
  X,
  Type,
  Layout,
  Sliders,
  Keyboard,
  Info,
  Monitor,
} from 'lucide-react';
import type { SettingsData } from '../types';
import { PythonApi } from '../services/python-api';

interface SettingsPageProps {
  settings: SettingsData;
  activeWorkspacePath?: string;
  onSaveSettings: (settings: Partial<SettingsData>) => Promise<boolean>;
  onGoBack: () => void;
  onRevealWorkspace?: () => void;
}

export function SettingsPage({
  settings,
  activeWorkspacePath,
  onSaveSettings,
  onGoBack,
  onRevealWorkspace,
}: SettingsPageProps) {
  const [formData, setFormData] = useState<SettingsData>({ ...settings });
  const [isSaved, setIsSaved] = useState(false);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState<'workspace' | 'editor' | 'general' | 'shortcuts' | 'windows'>('workspace');

  const [integration,setIntegration]=useState<{success:boolean;registered:boolean;present?:boolean;hideConsole?:boolean;error?:string}>();
  const [integrationBusy,setIntegrationBusy]=useState(false);
  const runIntegration=async(action:'status'|'register'|'remove'|'hide_console_on'|'hide_console_off')=>{
    setIntegrationBusy(true);
    try {const api=window.pywebview?.api?.windows_integration; if(!api)throw Error('Windows integration unavailable');setIntegration(await api(action));}
    catch(e){setIntegration({success:false,registered:false,error:String(e)});}finally{setIntegrationBusy(false);}
  };
  useEffect(()=>{if(activeTab==='windows')void runIntegration('status');},[activeTab]);

  const handleChange = (key: keyof SettingsData, value: any) => {
    setFormData((prev) => ({ ...prev, [key]: value }));
    setIsSaved(false);
  };

  const handleBrowseDefaultLocation = async () => {
    const selected = await PythonApi.browseFolder(formData.default_workspace_base || undefined);
    if (selected) {
      handleChange('default_workspace_base', selected);
    }
  };

  const handleClearDefaultLocation = () => {
    handleChange('default_workspace_base', '');
  };

  const handleSubmit = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setSaving(true);
    const success = await onSaveSettings(formData);
    setSaving(false);
    if (success) {
      setIsSaved(true);
      setTimeout(() => setIsSaved(false), 2200);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-github-bg overflow-hidden select-none">
      {/* Header Bar */}
      <div className="px-8 py-5 border-b border-github-border flex items-center justify-between bg-github-bg flex-shrink-0">
        <div className="flex items-center gap-3">
          <button
            onClick={onGoBack}
            className="p-1.5 text-github-secondaryText hover:text-github-text hover:bg-github-secondary rounded-md border border-transparent hover:border-github-border transition-colors flex items-center justify-center cursor-pointer"
            title="Back"
          >
            <ArrowLeft size={16} />
          </button>
          <div>
            <h1 className="text-xl font-bold text-github-text tracking-tight">Settings</h1>
            <p className="text-xs text-github-muted">Customize your workspace storage, editor, and preferences</p>
          </div>
        </div>

        <button
          onClick={() => handleSubmit()}
          disabled={saving}
          className="flex items-center gap-2 bg-github-primaryButton hover:bg-github-primaryButtonHover text-github-primaryButtonText text-xs font-semibold px-4 py-2 rounded-lg transition-all shadow-sm cursor-pointer disabled:opacity-50"
        >
          {isSaved ? <Check size={14} className="stroke-[3]" /> : <Save size={14} />}
          <span>{saving ? 'Saving...' : isSaved ? 'Changes Saved!' : 'Save Settings'}</span>
        </button>
      </div>

      {/* Main Settings Body */}
      <div className="flex-1 flex overflow-hidden">
        {/* Navigation Sidebar */}
        <div className="w-56 border-r border-github-border bg-github-sidebar p-3 space-y-1 flex-shrink-0 overflow-y-auto">
          <button
            onClick={() => setActiveTab('workspace')}
            className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition-colors cursor-pointer ${
              activeTab === 'workspace'
                ? 'bg-github-secondary text-github-text font-semibold border border-github-border'
                : 'text-github-secondaryText hover:text-github-text hover:bg-github-card'
            }`}
          >
            <Folder size={15} className="text-github-blue" />
            <span>Workspace & Storage</span>
          </button>

          <button
            onClick={() => setActiveTab('editor')}
            className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition-colors cursor-pointer ${
              activeTab === 'editor'
                ? 'bg-github-secondary text-github-text font-semibold border border-github-border'
                : 'text-github-secondaryText hover:text-github-text hover:bg-github-card'
            }`}
          >
            <Type size={15} className="text-github-successText" />
            <span>Editor & Typography</span>
          </button>

          <button
            onClick={() => setActiveTab('general')}
            className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition-colors cursor-pointer ${
              activeTab === 'general'
                ? 'bg-github-secondary text-github-text font-semibold border border-github-border'
                : 'text-github-secondaryText hover:text-github-text hover:bg-github-card'
            }`}
          >
            <Sliders size={15} className="text-github-warning" />
            <span>General Preferences</span>
          </button>

          <button
            onClick={() => setActiveTab('shortcuts')}
            className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition-colors cursor-pointer ${
              activeTab === 'shortcuts'
                ? 'bg-github-secondary text-github-text font-semibold border border-github-border'
                : 'text-github-secondaryText hover:text-github-text hover:bg-github-card'
            }`}
          >
            <Keyboard size={15} className="text-github-editing" />
            <span>Keyboard Shortcuts</span>
          </button>
          <button onClick={() => setActiveTab('windows')} className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-left transition-colors cursor-pointer ${activeTab === 'windows' ? 'bg-github-secondary text-github-text font-semibold border border-github-border' : 'text-github-secondaryText hover:text-github-text hover:bg-github-card'}`}>
            <Monitor size={15} className="text-github-blue" />
            <span>Windows Integration</span>
          </button>
        </div>

        {/* Content Pane */}
        <div className="flex-1 min-w-0 overflow-y-auto p-8 max-w-4xl">
          {activeTab === 'windows' && (
            <section className="space-y-6 min-w-0">
              <div>
                <h2 className="text-base font-bold text-github-text mb-1">Windows Integration</h2>
                <p className="text-xs text-github-secondaryText">Manage how Markdown Studio opens files from Windows File Explorer.</p>
              </div>
              <div className="bg-github-card border border-github-border rounded-xl p-6 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h3 className="text-sm font-semibold text-github-text">File Context Menu</h3>
                  <span role="status" className="text-xs rounded-md border border-github-border bg-github-secondary px-2.5 py-1 text-github-text">{integrationBusy ? 'Checking…' : integration?.error ? 'Error' : integration?.registered ? 'Registered' : integration?.present ? 'Needs repair' : 'Not registered'}</span>
                </div>
                <p className="text-xs text-github-muted leading-relaxed">Right-click a .md or .markdown file and select Open with Markdown Studio. On Windows 11, check Show more options.</p>
                {integration?.error && <p role="alert" className="text-xs text-github-dangerText break-words">{integration.error}</p>}
                <div className="flex flex-wrap gap-2">
                  <button type="button" disabled={integrationBusy} className="bg-[#7C3AED] hover:bg-[#6D28D9] text-white text-xs font-semibold px-4 py-2 rounded-lg disabled:opacity-50" onClick={() => void runIntegration('register')}>{integration?.registered ? 'Repair registration' : 'Register'}</button>
                  <button type="button" disabled={integrationBusy || (!integration?.present && !integration?.registered && !integration?.error)} className="bg-github-secondary hover:bg-github-hover border border-github-border text-github-text text-xs font-semibold px-4 py-2 rounded-lg disabled:opacity-50" onClick={() => void runIntegration('remove')}>Remove</button>
                  <button type="button" disabled={integrationBusy} className="text-github-secondaryText hover:text-github-text text-xs px-3 py-2 disabled:opacity-50" onClick={() => void runIntegration('status')}>Refresh status</button>
                </div>
              </div>
              <div className="bg-github-card border border-github-border rounded-xl p-6 flex items-center justify-between gap-4">
                <div><h3 className="text-sm font-semibold text-github-text">Hide console window</h3><p className="text-xs text-github-muted mt-1">Hide the console on the next Explorer launch. Repair registration once after updating.</p></div>
                <button type="button" role="switch" aria-label="Hide console window" aria-checked={integration?.hideConsole === true} disabled={integrationBusy || integration?.hideConsole === undefined} onClick={() => void runIntegration(integration?.hideConsole ? 'hide_console_off' : 'hide_console_on')} className={`relative shrink-0 w-10 h-6 rounded-full disabled:opacity-50 ${integration?.hideConsole ? 'bg-[#7C3AED]' : 'bg-github-border'}`}><span className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${integration?.hideConsole ? 'left-5' : 'left-1'}`} /></button>
              </div>
              <div className="flex items-start gap-3 bg-github-card border border-github-border rounded-xl p-4">
                <Info size={16} className="text-github-blue shrink-0" />
                <p className="text-xs text-github-muted leading-relaxed">Registration applies only to your Windows account. Your default application stays unchanged. Changes take effect immediately and do not require Save Settings.</p>
              </div>
            </section>
          )}
          {/* TAB 1: WORKSPACE & STORAGE */}
          {activeTab === 'workspace' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-base font-bold text-github-text mb-1">Workspace Storage Location</h2>
                <p className="text-xs text-github-secondaryText">
                  Configure how Markdown Studio stores and selects workspaces on your local file system.
                </p>
              </div>

              {/* Default Workspace Base Folder */}
              <div className="bg-github-card border border-github-border rounded-xl p-6 shadow-sm">
                <div className="mb-4">
                  <label className="block text-sm font-semibold text-github-text mb-1">
                    Default Workspace Parent Directory
                  </label>
                  <p className="text-xs text-github-muted leading-relaxed">
                    By default, no directory is pre-selected. You can configure a preferred parent directory here, or leave it blank to manually browse and select a folder every time you create a workspace.
                  </p>
                </div>

                <div className="flex gap-2 items-center">
                  <div className="flex-1 flex items-center gap-2 bg-github-bg border border-github-border rounded-lg px-3.5 py-2.5 text-xs">
                    <Folder size={15} className="text-github-muted flex-shrink-0" />
                    <input
                      type="text"
                      className="flex-1 bg-transparent text-github-text focus:outline-none placeholder-github-muted truncate"
                      placeholder="No default location set (manual selection every time)"
                      value={formData.default_workspace_base || ''}
                      onChange={(e) => handleChange('default_workspace_base', e.target.value)}
                    />
                  </div>

                  <button
                    type="button"
                    onClick={handleBrowseDefaultLocation}
                    className="flex items-center gap-1.5 bg-github-secondary hover:bg-github-hover text-github-text border border-github-border text-xs font-semibold px-4 py-2.5 rounded-lg transition-colors cursor-pointer flex-shrink-0"
                  >
                    <FolderOpen size={14} />
                    <span>Browse...</span>
                  </button>

                  {formData.default_workspace_base && (
                    <button
                      type="button"
                      onClick={handleClearDefaultLocation}
                      className="p-2.5 text-github-muted hover:text-github-dangerText hover:bg-github-secondary rounded-lg border border-github-border transition-colors flex-shrink-0"
                      title="Clear default directory"
                    >
                      <X size={15} />
                    </button>
                  )}
                </div>
              </div>

              {/* Active Workspace Info */}
              {activeWorkspacePath && (
                <div className="bg-github-card border border-github-border rounded-xl p-6 shadow-sm">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-sm font-semibold text-github-text">Currently Active Workspace</h3>
                    <span className="text-xs px-2 py-0.5 rounded bg-github-green/15 text-github-successText border border-github-green/30 font-medium">
                      Active
                    </span>
                  </div>
                  <div className="bg-github-bg border border-github-border rounded-lg p-3 text-xs font-mono text-github-secondaryText break-all mb-3">
                    {activeWorkspacePath}
                  </div>
                  {onRevealWorkspace && (
                    <button
                      type="button"
                      onClick={onRevealWorkspace}
                      className="text-xs text-github-blue hover:underline font-medium flex items-center gap-1"
                    >
                      <span>Reveal Root Workspace in File Explorer</span>
                    </button>
                  )}
                </div>
              )}
            </div>
          )}

          {/* TAB 2: EDITOR & TYPOGRAPHY */}
          {activeTab === 'editor' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-base font-bold text-github-text mb-1">Editor & Typography</h2>
                <p className="text-xs text-github-secondaryText">
                  Customize the Markdown writing environment, fonts, and syntax presentation.
                </p>
              </div>

              <div className="bg-github-card border border-github-border rounded-xl p-6 shadow-sm space-y-5">
                <div>
                  <label className="block text-xs font-semibold text-github-secondaryText uppercase tracking-wider mb-2">
                    Font Family
                  </label>
                  <ThemedSelect
                    className="w-full bg-github-bg border border-github-border rounded-lg px-3 py-2 text-xs text-github-text focus:outline-none focus:border-github-blue cursor-pointer"
                    value={formData.font_family}
                    onChange={(e) => handleChange('font_family', e.target.value)}
                  >
                    <option value="Consolas">Consolas (Default Windows)</option>
                    <option value="'Fira Code', Consolas, monospace">Fira Code</option>
                    <option value="'JetBrains Mono', Consolas, monospace">JetBrains Mono</option>
                    <option value="'Cascadia Code', Consolas, monospace">Cascadia Code</option>
                    <option value="ui-monospace, SFMono-Regular, Menlo, monospace">System Monospace</option>
                  </ThemedSelect>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-github-secondaryText uppercase tracking-wider mb-2">
                      Font Size ({formData.font_size}px)
                    </label>
                    <input
                      type="range"
                      min="11"
                      max="22"
                      value={formData.font_size}
                      onChange={(e) => handleChange('font_size', parseInt(e.target.value) || 14)}
                      className="w-full accent-github-blue cursor-pointer"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-github-secondaryText uppercase tracking-wider mb-2">
                      Tab Indentation (Spaces)
                    </label>
                    <ThemedSelect
                      className="w-full bg-github-bg border border-github-border rounded-lg px-3 py-2 text-xs text-github-text focus:outline-none focus:border-github-blue cursor-pointer"
                      value={formData.tab_size}
                      onChange={(e) => handleChange('tab_size', parseInt(e.target.value) || 4)}
                    >
                      <option value={2}>2 spaces</option>
                      <option value={4}>4 spaces (Standard)</option>
                      <option value={8}>8 spaces</option>
                    </ThemedSelect>
                  </div>
                </div>

                <div className="pt-2 border-t border-github-border/40 space-y-3">
                  <label className="flex items-center gap-3 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.line_numbers}
                      onChange={(e) => handleChange('line_numbers', e.target.checked)}
                      className="w-4 h-4 rounded border-github-border text-github-blue focus:ring-github-blue cursor-pointer"
                    />
                    <div>
                      <div className="text-xs font-medium text-github-text">Show Line Numbers</div>
                      <div className="text-[11px] text-github-muted">Displays line gutters in source code and editing mode</div>
                    </div>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.word_wrap}
                      onChange={(e) => handleChange('word_wrap', e.target.checked)}
                      className="w-4 h-4 rounded border-github-border text-github-blue focus:ring-github-blue cursor-pointer"
                    />
                    <div>
                      <div className="text-xs font-medium text-github-text">Soft Word Wrap</div>
                      <div className="text-[11px] text-github-muted">Wraps long Markdown lines to fit the viewport horizontally</div>
                    </div>
                  </label>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: GENERAL PREFERENCES */}
          {activeTab === 'general' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-base font-bold text-github-text mb-1">General Preferences</h2>
                <p className="text-xs text-github-secondaryText">
                  Application behavior, startup sessions, and viewing modes.
                </p>
              </div>

              <div className="bg-github-card border border-github-border rounded-xl p-6 shadow-sm space-y-5">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-github-secondaryText uppercase tracking-wider mb-2">
                      Default Document Open Mode
                    </label>
                    <ThemedSelect
                      value={formData.default_open_mode}
                      onChange={(e) => handleChange('default_open_mode', e.target.value)}
                      className="w-full bg-github-bg border border-github-border rounded-lg px-3 py-2 text-xs text-github-text focus:outline-none focus:border-github-blue cursor-pointer"
                    >
                      <option value="preview">Preview Mode (Recommended)</option>
                      <option value="code">Source Code (Read-Only)</option>
                      <option value="edit">Direct Editing</option>
                    </ThemedSelect>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-github-secondaryText uppercase tracking-wider mb-2">
                      Default File Sorting
                    </label>
                    <ThemedSelect
                      value={formData.default_sort}
                      onChange={(e) => handleChange('default_sort', e.target.value)}
                      className="w-full bg-github-bg border border-github-border rounded-lg px-3 py-2 text-xs text-github-text focus:outline-none focus:border-github-blue cursor-pointer"
                    >
                      <option value="recently_modified">Recently Modified First</option>
                      <option value="recently_created">Recently Created</option>
                      <option value="alpha_az">Name A-Z</option>
                      <option value="alpha_za">Name Z-A</option>
                    </ThemedSelect>
                  </div>
                </div>

                <div className="pt-2 border-t border-github-border/40 space-y-3">
                  <label className="flex items-center gap-3 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.restore_last_session}
                      onChange={(e) => handleChange('restore_last_session', e.target.checked)}
                      className="w-4 h-4 rounded border-github-border text-github-blue focus:ring-github-blue cursor-pointer"
                    />
                    <div>
                      <div className="text-xs font-medium text-github-text">Restore Last Workspace on Launch</div>
                      <div className="text-[11px] text-github-muted">Automatically re-opens your last active workspace when launching Markdown Studio</div>
                    </div>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.confirm_before_delete}
                      onChange={(e) => handleChange('confirm_before_delete', e.target.checked)}
                      className="w-4 h-4 rounded border-github-border text-github-blue focus:ring-github-blue cursor-pointer"
                    />
                    <div>
                      <div className="text-xs font-medium text-github-text">Confirm Before Deleting Items</div>
                      <div className="text-[11px] text-github-muted">Show a confirmation dialog before deleting files or folders to Recycle Bin</div>
                    </div>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.unsaved_warnings}
                      onChange={(e) => handleChange('unsaved_warnings', e.target.checked)}
                      className="w-4 h-4 rounded border-github-border text-github-blue focus:ring-github-blue cursor-pointer"
                    />
                    <div>
                      <div className="text-xs font-medium text-github-text">Warn on Unsaved Changes</div>
                      <div className="text-[11px] text-github-muted">Prompt before navigating away from an editor with unsaved edits</div>
                    </div>
                  </label>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: KEYBOARD SHORTCUTS */}
          {activeTab === 'shortcuts' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-base font-bold text-github-text mb-1">Keyboard Shortcuts</h2>
                <p className="text-xs text-github-secondaryText">Quick navigation and formatting commands.</p>
              </div>

              <div className="bg-github-card border border-github-border rounded-xl divide-y divide-github-border/40 overflow-hidden shadow-sm">
                {shortcuts.map(([,key,desc])=>({key,desc})).map((s) => (
                  <div key={s.key} className="flex items-center justify-between px-5 py-3">
                    <span className="text-xs text-github-text">{s.desc}</span>
                    <kbd className="px-2.5 py-1 text-xs font-mono font-semibold bg-github-bg border border-github-border text-github-blue rounded-md shadow-sm">
                      {s.key}
                    </kbd>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
