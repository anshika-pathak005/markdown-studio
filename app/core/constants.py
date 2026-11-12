"""Application-wide constants for Markdown Studio."""

# Application Identity
APP_NAME = "Markdown Studio"
APP_TAGLINE = "Your Markdown Workspace"
APP_VERSION = "1.0.0"
APP_ORGANIZATION = "MarkdownStudio"

# Window defaults
DEFAULT_WINDOW_WIDTH = 1200
DEFAULT_WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 800
MIN_WINDOW_HEIGHT = 600

# Sidebar
DEFAULT_SIDEBAR_WIDTH = 220
MIN_SIDEBAR_WIDTH = 160
MAX_SIDEBAR_WIDTH = 400

# File extensions
MARKDOWN_EXTENSIONS = [".md", ".markdown", ".mdown", ".mkd", ".mkdn"]

# Default workspace subdirectories (for new workspaces)
DEFAULT_CATEGORIES = ["Project Notes", "Development", "Learning", "Personal"]

# Sorting options
SORT_RECENTLY_MODIFIED = "recently_modified"
SORT_RECENTLY_CREATED = "recently_created"
SORT_OLDEST_FIRST = "oldest_first"
SORT_NEWEST_FIRST = "newest_first"
SORT_ALPHA_AZ = "alpha_az"
SORT_ALPHA_ZA = "alpha_za"
DEFAULT_SORT = SORT_RECENTLY_MODIFIED

SORT_OPTIONS = {
    SORT_RECENTLY_MODIFIED: "Recently Modified",
    SORT_RECENTLY_CREATED: "Recently Created",
    SORT_OLDEST_FIRST: "Oldest First",
    SORT_NEWEST_FIRST: "Newest First",
    SORT_ALPHA_AZ: "Name A-Z",
    SORT_ALPHA_ZA: "Name Z-A",
}

# Recent items
MAX_RECENT_WORKSPACES = 10
MAX_RECENT_FILES = 20

# Auto-save interval in seconds (0 = disabled)
DEFAULT_AUTOSAVE_INTERVAL = 0

# Templates
TEMPLATE_BLANK = "Blank Document"
TEMPLATE_PROJECT_DOC = "Project Documentation"
TEMPLATE_MEETING_NOTES = "Meeting Notes"
TEMPLATE_LEARNING_NOTES = "Learning Notes"
TEMPLATE_API_DOC = "API Documentation"
TEMPLATE_TECH_DOC = "Technical Documentation"
TEMPLATE_DAILY_NOTES = "Daily Notes"

TEMPLATES = [
    TEMPLATE_BLANK,
    TEMPLATE_PROJECT_DOC,
    TEMPLATE_MEETING_NOTES,
    TEMPLATE_LEARNING_NOTES,
    TEMPLATE_API_DOC,
    TEMPLATE_TECH_DOC,
    TEMPLATE_DAILY_NOTES,
]

# Colors (GitHub Dark theme)
COLOR_BG_MAIN = "#0D1117"
COLOR_BG_SIDEBAR = "#010409"
COLOR_BG_CARD = "#161B22"
COLOR_BG_SECONDARY = "#21262D"
COLOR_BORDER = "#30363D"
COLOR_TEXT_PRIMARY = "#E6EDF3"
COLOR_TEXT_SECONDARY = "#8B949E"
COLOR_ACCENT_BLUE = "#4493F8"
COLOR_ACCENT_GREEN = "#238636"
COLOR_ACCENT_GREEN_HOVER = "#2EA043"
COLOR_TEXT_MUTED = "#6E7681"
COLOR_DANGER = "#DA3633"
COLOR_WARNING = "#D29922"
COLOR_EDITING = "#E3A44C"
