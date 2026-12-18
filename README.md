# Markdown Studio

![Version](https://img.shields.io/badge/version-4.2.0-7C3AED)
![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6)
![Status](https://img.shields.io/badge/status-active_development-success)

A modern, workspace-based desktop Markdown editor designed for
developers, students, technical writers, and personal knowledge
management.

Markdown Studio combines a powerful Markdown editing environment
with structured workspace management, advanced document rendering,
internal navigation, rich media support, and native Windows
integration.

Built with Python, React, TypeScript, and PyWebView.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Application Modes](#application-modes)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Building the Executable](#building-the-executable)
- [Windows Explorer Integration](#windows-explorer-integration)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Security and Privacy](#security-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Version History](#version-history)
- [Project Status](#project-status)
- [Author](#author)

---

## Overview

Markdown Studio is a local-first desktop application for creating,
organizing, editing, and managing Markdown documents.

Unlike a basic Markdown editor, Markdown Studio provides a
workspace-oriented environment where related documents can be
organized into projects, connected through internal links, and
accessed using integrated search and navigation tools.

The application is designed to provide a clean and distraction-free
experience while supporting advanced Markdown features required for
technical documentation and personal knowledge management.

### Homepage & Project Management

The homepage provides a centralized dashboard for managing
Markdown workspaces. Users can open existing directories,
create new project folders, and access registered projects
directly from the dashboard.

![Markdown Studio Homepage](docs/screenshots/homepage.png)

### Workspace Explorer

A VS Code-inspired file explorer provides a structured view of
files and nested folders within the active workspace.

Users can create, organize, rename, move, and navigate Markdown
documents without leaving the application.

![Workspace Explorer](docs/screenshots/workspace-explorer.png)

### Workspace Creation

Users can create a new workspace by specifying a folder name
and selecting a parent directory.

The newly created directory is automatically registered as
a project and becomes accessible from the homepage.

![Workspace Creation](docs/screenshots/create-workspace.png)

### Markdown Editor

The dedicated editing interface provides a Markdown source editor
with an integrated formatting toolbar, line numbers, adjustable
font size, and document editing controls.

Users can write and modify Markdown content while maintaining
full control over the original source.

![Markdown Editor](docs/screenshots/markdown-editor.png)

### Advanced Rendering — Mermaid Diagrams

Markdown Studio supports Mermaid diagram rendering directly
within Markdown documents.

Users can visualize flowcharts, workflows, system architectures,
and other supported diagrams without using external tools.

![Mermaid Diagram Preview](docs/screenshots/mermaid-preview.png)

### Advanced Rendering — SVG Graphics

SVG graphics can be rendered directly within Markdown documents,
including SVG code blocks.

The preview provides syntax highlighting, image copying,
link copying, and options for saving graphics to the workspace.

![SVG Rendering](docs/screenshots/svg-preview.png)

### Workspace Search

The integrated search interface allows users to search across
the active workspace using four categories:

- All
- Files
- Folders
- Content

Search results provide direct navigation to matching documents
and locations, making it easier to explore large collections
of Markdown files.

![Workspace Search](docs/screenshots/workspace-search.png)

---

## Features

### Workspace Management

- Project-based workspace organization.
- Independent and isolated project directories.
- VS Code-inspired file explorer.
- Nested file and folder management.
- Create, rename, move, and delete files and folders.
- Workspace boundary validation.
- Automatic active-file highlighting.
- Context menu-based file operations.

### Markdown Editing

- Markdown source editor.
- Rendered Markdown preview.
- Markdown formatting toolbar.
- Configurable font size.
- Word wrap support.
- Clipboard integration.
- Keyboard shortcut support.
- Unsaved changes protection.
- Local file saving.

### Advanced Markdown Rendering

- GitHub Flavored Markdown.
- Syntax-highlighted code blocks.
- Code language labels.
- Copy code functionality.
- Optional code block line numbers.
- Inline code formatting.
- Markdown tables.
- Table copying.
- GitHub-style alerts.
- Mathematical expressions using KaTeX.
- Mermaid diagram rendering.
- Footnotes.
- Interactive task lists.
- Document outline.

### Search and Navigation

- In-document search.
- Workspace-wide search.
- File and folder search.
- Content search.
- Highlighted search results.
- Internal Markdown links.
- Heading anchor navigation.
- Relative file path resolution.
- Backward and forward link navigation.
- Scroll position restoration.
- Missing linked-file creation.

### Rich Media Support

- Local and remote images.
- GIF rendering.
- SVG rendering.
- Base64-encoded images.
- Image preview and viewer.
- Image zoom and fit controls.
- Image copying.
- Image link copying.
- Saving images to the workspace.
- Clipboard image pasting.
- Automatic image asset management.
- Broken image placeholders.

Remote media availability may depend on network access and
external resource restrictions.

### Windows Integration

- Windows Explorer context menu integration.
- Direct opening of `.md` and `.markdown` files.
- Standalone Markdown editing.
- Single-instance standalone window management.
- Safe file switching.
- Unsaved changes confirmation.
- Configurable console visibility.
- Integration registration and removal through Settings.
- Current-user registration without administrator privileges.

### User Interface

- Minimal desktop interface.
- Dark grayscale theme.
- Purple accent styling.
- Organized workspace layout.
- Consistent application controls.
- Distraction-free document editing.
- Integrated application settings.

## Application Modes

Markdown Studio supports two independent operating modes.

### Workspace Mode

Workspace Mode is designed for managing collections of related
Markdown documents.

It provides:

- Project selection homepage.
- Workspace file explorer.
- File and folder management.
- Internal document linking.
- Workspace-wide search.
- Project-specific navigation.

Each project is associated with a root directory that defines its
workspace boundary.

### Standalone Mode

Standalone Mode is designed for opening individual Markdown files
without creating a project.

It provides:

- Direct file opening from Windows Explorer.
- Independent Markdown editing and preview.
- Saving changes to the original file.
- Single-instance window reuse.
- Unsaved changes protection.
- Independent operation from Workspace Mode.

When another Markdown file is opened, the existing standalone
window is reused after checking for unsaved modifications.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend application logic |
| PyWebView | Native desktop application window |
| React | Frontend user interface |
| TypeScript | Type-safe frontend development |
| Vite | Frontend development and build tooling |
| CSS | Application styling |
| React Markdown | Markdown rendering |
| Remark | Markdown processing |
| Rehype | HTML processing |
| Prism | Code syntax highlighting |
| KaTeX | Mathematical expression rendering |
| Mermaid | Diagram rendering |
| PyInstaller | Windows executable packaging |
| Windows Registry | Windows Explorer integration |
| Windows Named Pipes | Local inter-process communication |

## Prerequisites

Before setting up the project, ensure the following tools are
installed.

| Requirement | Recommended Version |
| --- | --- |
| Operating System | Windows 10 or Windows 11 |
| Python | 3.13 |
| Node.js | 22 LTS or a compatible newer LTS version |
| npm | Included with Node.js |
| Git | Latest stable version |
| Microsoft Edge WebView2 Runtime | Latest stable version |

### Download Links

- [Python](https://www.python.org/downloads/)
- [Node.js](https://nodejs.org/)
- [Git](https://git-scm.com/downloads)
- [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/en-us/microsoft-edge/webview2/)

Verify the development tools:

```powershell
python --version
node --version
npm --version
git --version
```

## Installation and Setup

The following instructions describe the complete development setup
on a fresh Windows system.

### Step 1 — Clone the Repository

Copy the repository URL from GitHub and run:

```powershell
git clone <repository-url>
```

Navigate to the cloned project directory:

```powershell
cd Markdown_Studio
```

All subsequent commands should be executed from the project root
unless otherwise specified.

### Step 2 — Create a Python Virtual Environment

Create an isolated Python environment for the project:

```powershell
python -m venv .venv
```

This keeps the project's Python dependencies separate from the
global Python installation.

### Step 3 — Activate the Virtual Environment

Using PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Using Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

After successful activation, the terminal should display the
virtual environment name:

```text
(.venv) PS C:\path\to\Markdown_Studio>
```

### Step 4 — Install Python Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the required backend dependencies:

```powershell
python -m pip install -r requirements.txt
```

Verify the installed dependencies:

```powershell
python -m pip check
```

### Step 5 — Install Frontend Dependencies

Navigate to the frontend directory:

```powershell
cd frontend
```

Install the Node.js dependencies:

```powershell
npm install
```

For reproducible installations, when a valid `package-lock.json`
file is available, use:

```powershell
npm ci
```

Only one of these installation commands is required.

### Step 6 — Build the Frontend

Generate the production frontend build:

```powershell
npm run build
```

The generated frontend files are placed in the Vite build output
directory, normally:

```text
frontend/dist/
```

Return to the project root:

```powershell
cd ..
```

The initial setup is now complete.

## Running the Application

Ensure the Python virtual environment is active:

```powershell
.\.venv\Scripts\Activate.ps1
```

Launch Markdown Studio:

```powershell
python .\main_webview.py
```

The application opens in a native desktop window.

### Running Standalone Mode

An individual Markdown file can also be opened directly using
the application entry point.

```powershell
python .\main_webview.py "D:\Notes\Example.md"
```

Use an absolute file path when launching Standalone Mode.

Supported file extensions:

```text
.md
.markdown
```

### Running After Frontend Changes

Whenever frontend source files are modified, rebuild the frontend
before launching the desktop application.

```powershell
cd frontend
npm run build
cd ..
python .\main_webview.py
```

### Running After Backend Changes

For Python-only changes, restart the application:

```powershell
python .\main_webview.py
```

A frontend rebuild is not required unless frontend files have
also been modified.

### Updating Project Dependencies

When Python dependencies change:

```powershell
python -m pip install -r requirements.txt
```

When frontend dependencies change:

```powershell
cd frontend
npm install
cd ..
```

## Building the Executable

Markdown Studio can be packaged as a Windows executable using
PyInstaller.

### Step 1 — Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 2 — Install PyInstaller

If PyInstaller is not already installed:

```powershell
python -m pip install pyinstaller
```

Verify the installation:

```powershell
python -m PyInstaller --version
```

### Step 3 — Build the Frontend

```powershell
cd frontend
npm run build
cd ..
```

Always generate a fresh frontend build before packaging the
desktop application.

### Step 4 — Generate the Executable

Use the project's existing PyInstaller specification file:

```powershell
python -m PyInstaller --clean --noconfirm markdown_studio.spec
```

The specification file defines the application entry point,
required resources, bundled frontend files, and packaging options.

### Step 5 — Locate the Build Output

Open the distribution directory:

```powershell
explorer .\dist
```

The generated executable and its associated files, depending on
the packaging configuration, will be available inside the `dist`
directory.

If the build uses one-directory packaging, keep the executable
and its associated files together.

### Step 6 — Test the Packaged Application

Before distributing the executable, verify:

- Application startup.
- Workspace creation and opening.
- Markdown editing and saving.
- Markdown rendering.
- Search and navigation.
- Image rendering.
- Windows Explorer integration.
- Standalone file opening.
- Single-instance window reuse.
- Unsaved changes protection.
- Console visibility settings.

### Step 7 — Update Windows Integration

If Windows Explorer integration was previously registered using
the development environment:

1. Launch the newly generated executable.
2. Open Settings.
3. Navigate to Windows Integration.
4. Select Repair Registration.

This updates the registered launch command to reference the
packaged application.

### Clean Build

Close all running instances of Markdown Studio before cleaning
previous build outputs.

The following commands remove generated build directories only:

```powershell
if (Test-Path .\build) {
    Remove-Item .\build -Recurse -Force
}

if (Test-Path .\dist) {
    Remove-Item .\dist -Recurse -Force
}
```

Rebuild the application:

```powershell
python -m PyInstaller --clean --noconfirm markdown_studio.spec
```

Do not delete the `dist` directory while running an executable
from that directory.

## Windows Explorer Integration

Markdown Studio supports opening Markdown files directly from
Windows Explorer.

### Enable Integration

1. Launch Markdown Studio.
2. Open Settings.
3. Navigate to Windows Integration.
4. Select Register.
5. Confirm the registration.

Right-click any supported Markdown file and select:

```text
Open with Markdown Studio
```

On Windows 11, the option may appear under "Show more options".

### Disable Integration

1. Open Settings.
2. Navigate to Windows Integration.
3. Select Remove.
4. Confirm the removal.

This removes Markdown Studio's registered context menu entries
without changing the default Markdown file association.

### Repair Integration

Use Repair Registration when:

- The application has been moved.
- A new executable has been generated.
- The registered launch path is outdated.
- The context menu entry is not working correctly.

### Console Visibility

The Hide Console Window setting controls whether the associated
console is automatically hidden during Explorer-based launches.

This setting is specific to Markdown Studio and does not modify
global Python or Windows terminal configuration.

### Single-Instance Behaviour

Standalone Mode automatically reuses an existing standalone window.

If the currently opened file contains unsaved modifications, the
application provides the following options:

- Save & Open
- Don't Save
- Cancel

Workspace Mode remains independent of Standalone Mode.

## Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl + O` | Open project or homepage navigation |
| `Ctrl + N` | Create a new file |
| `Ctrl + Shift + N` | Create a new folder |
| `Ctrl + S` | Save the current file |
| `Ctrl + F` | Find within the current document |
| `Ctrl + Shift + F` | Search across the workspace |
| `Ctrl + C` | Copy |
| `Ctrl + V` | Paste |
| `Ctrl + X` | Cut |
| `Ctrl + A` | Select all |
| `Ctrl + Z` | Undo |
| `Ctrl + Y` | Redo |
| `Alt + Left Arrow` | Navigate backward |
| `Alt + Right Arrow` | Navigate forward |
| `F2` | Rename selected explorer item |
| `Delete` | Delete selected explorer item |
| `Esc` | Close active dialog or search interface |

Shortcut availability depends on the current application mode
and focused interface component.

## Security and Privacy

Markdown Studio is designed as a local-first desktop application.

### Local Data Management

- Documents are stored in local file directories.
- No account is required for local editing.
- Core editing functionality does not require internet access.
- Workspace file operations are restricted to workspace boundaries.

### Windows Integration

- Uses current-user Registry registration.
- Does not require administrator privileges.
- Does not modify default Markdown file associations.
- Provides explicit registration and removal controls.
- Does not modify global Python settings.

### File Protection

- Unsaved changes confirmation.
- File path validation.
- Workspace boundary validation.
- Read-only file handling.
- External file modification detection.
- Safe standalone file switching.

### Inter-Process Communication

- Uses local Windows named pipes.
- Authenticates standalone file-opening requests.
- Does not require an external network server.

Remote images and other external resources may require internet
access and are subject to their respective availability and
security restrictions.

## Troubleshooting

### Python Is Not Recognized

Verify the Python installation:

```powershell
python --version
```

Ensure Python is installed and available through the system PATH.

### Virtual Environment Activation Is Blocked

If PowerShell prevents script execution, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Alternatively, execute Python directly from the virtual environment:

```powershell
.\.venv\Scripts\python.exe .\main_webview.py
```

Changing the system-wide execution policy is not required.

### Python Module Not Found

Ensure the virtual environment is active and install the project
dependencies:

```powershell
python -m pip install -r requirements.txt
```

### npm Is Not Recognized

Verify the Node.js installation:

```powershell
node --version
npm --version
```

Restart the terminal after installing Node.js.

If PowerShell blocks the npm script, use:

```powershell
npm.cmd --version
npm.cmd install
npm.cmd run build
```

### TypeScript Compiler Is Not Recognized

If the following error appears:

```text
'tsc' is not recognized as an internal or external command
```

Install the frontend dependencies:

```powershell
cd frontend
npm install
npm run build
cd ..
```

A global TypeScript installation is generally unnecessary when
TypeScript is declared in the project's dependencies.

### Frontend Module Not Found

Reinstall the frontend dependencies:

```powershell
cd frontend
npm install
npm run build
cd ..
```

### Application Window Is Blank

Ensure the frontend production build exists:

```powershell
cd frontend
npm run build
cd ..
```

Verify that Microsoft Edge WebView2 Runtime is installed.

Restart the application:

```powershell
python .\main_webview.py
```

### Windows Explorer Context Menu Is Missing

Open:

```text
Settings > Windows Integration
```

Select Register or Repair Registration.

On Windows 11, check the extended context menu.

### Console Window Appears During Startup

Enable:

```text
Settings > Windows Integration > Hide Console Window
```

A console window may briefly appear during startup before being
hidden.

### Executable Does Not Reflect Recent Changes

Rebuild the frontend and regenerate the executable:

```powershell
cd frontend
npm run build
cd ..
python -m PyInstaller --clean --noconfirm markdown_studio.spec
```

If Explorer integration points to an older executable, repair
the registration from the newly built application.

## Version History

| Version | Major Changes |
| --- | --- |
| V4.2 | Windows integration, standalone mode, single-instance management, console visibility |
| V4.1 | Rich media rendering, image viewer, clipboard image handling |
| V4.0 | Advanced Markdown rendering, document outline, keyboard shortcuts, navigation, clipboard improvements |
| V3.x | Workspace management, file explorer, search, internal links, UI improvements |

Detailed version documentation is maintained separately to track
feature development, implementation decisions, and testing
requirements.

## Project Status

Markdown Studio is under active development.

The project focuses on:

- Reliable local document management.
- Advanced Markdown editing and rendering.
- Improved desktop integration.
- Workspace organization.
- Application performance.
- Data protection.
- Maintainable application architecture.

New features are introduced incrementally while preserving
existing functionality.

## Author

**Anshika Pathak**

Full-Stack Developer

Passionate about building practical developer tools, desktop
applications, and productivity-focused software.

---

**Markdown Studio — A dedicated workspace for Markdown.**