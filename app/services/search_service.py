"""Search service for searching file names and file content across workspace or folders."""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
from app.utils.logger import get_logger
from app.utils.validators import is_markdown_file

logger = get_logger(__name__)


@dataclass
class SearchResult:
    """Represents a search match in a file name or file content."""
    path: Path
    match_type: str  # 'filename' or 'content'
    line_number: Optional[int] = None
    line_text: Optional[str] = None
    score: float = 0.0

    @property
    def display_title(self) -> str:
        return self.path.stem

    @property
    def relative_location(self) -> str:
        return str(self.path.parent.name)


class SearchService:
    """Provides file name and full-text search across Markdown documents."""

    def search_workspace(self, workspace_path: Path, query: str) -> List[SearchResult]:
        """Search both filenames and file content across the entire workspace."""
        if not workspace_path or not workspace_path.exists() or not query.strip():
            return []

        q = query.strip().lower()
        results: List[SearchResult] = []

        try:
            for item in workspace_path.rglob("*"):
                # Skip hidden directories / files
                if any(part.startswith(".") for part in item.parts):
                    continue

                if not item.resolve().is_relative_to(workspace_path.resolve()):
                    continue
                if item.is_dir() and q in item.name.lower():
                    results.append(SearchResult(path=item, match_type="folder", score=1.5))
                if item.is_file() and is_markdown_file(item):
                    # Check filename match
                    if q in item.name.lower():
                        score = 2.0 if q == item.stem.lower() else 1.0
                        results.append(SearchResult(
                            path=item,
                            match_type="filename",
                            score=score
                        ))

                    # Check content match
                    try:
                        with open(item, "r", encoding="utf-8", errors="ignore") as f:
                            for idx, line in enumerate(f, 1):
                                if q in line.lower():
                                    snippet = line.strip()
                                    if len(snippet) > 120:
                                        start = max(0, snippet.lower().find(q) - 40)
                                        snippet = snippet[start:start + 120]
                                    results.append(SearchResult(
                                        path=item,
                                        match_type="content",
                                        line_number=idx,
                                        line_text=snippet,
                                        score=0.5
                                    ))

                    except Exception as e:
                        logger.debug(f"Could not read {item} for search: {e}")

        except Exception as e:
            logger.error(f"Search failed for workspace {workspace_path}: {e}")

        # Sort by score descending, then path
        results.sort(key=lambda r: (-r.score, str(r.path)))
        return results

    def search_folder(self, folder_path: Path, query: str) -> List[SearchResult]:
        """Search within a specific folder."""
        return self.search_workspace(folder_path, query)
