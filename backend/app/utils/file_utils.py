from __future__ import annotations

import re
import uuid
from pathlib import Path

from fastapi import HTTPException, status

SAFE_NAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def sanitize_filename(original_name: str) -> str:
    """Return a filesystem-safe basename without path traversal characters."""
    base = Path(original_name).name
    cleaned = SAFE_NAME_RE.sub("_", base).strip("._")
    if not cleaned:
        cleaned = "video.mp4"
    return cleaned[:120]


def generate_stored_filename(original_name: str) -> str:
    """Generate a unique safe filename preserving validated lowercase extension."""
    sanitized = sanitize_filename(original_name)
    ext = Path(sanitized).suffix.lower() or ".mp4"
    stem = Path(sanitized).stem[:60] or "video"
    return f"{uuid.uuid4().hex[:12]}_{stem}{ext}"


def validate_video_extension(filename: str, allowed_extensions: set[str]) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in allowed_extensions:
        allowed_str = ", ".join(sorted(allowed_extensions))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported video format '{ext or 'unknown'}'. Allowed formats: {allowed_str}.",
        )
    return ext


def safe_resolve_child(base_dir: Path, filename: str) -> Path:
    """Resolve a filename strictly inside base_dir, rejecting traversal attempts."""
    if not filename or Path(filename).name != filename or ".." in filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file reference.",
        )
    base_resolved = base_dir.resolve()
    target = (base_resolved / filename).resolve()
    if target.parent != base_resolved:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Access denied outside storage directory.",
        )
    return target
