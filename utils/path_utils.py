import os
import re


def slug_from_title(title: str) -> str:
    """Normalize title to a filesystem-safe slug: lowercase, non-alphanumeric replaced by '_'.

    Collapses multiple underscores and strips leading/trailing underscores.
    """
    if not title or not isinstance(title, str):
        return ""

    slug = title.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "_", slug)
    slug = re.sub(r"_+", "_", slug).strip("_")

    return slug


def get_project_dir(title: str) -> str:
    """Return the project directory for a title: scripts/<slug>.

    Does not create directories; callers should create them as needed.
    """
    slug = slug_from_title(title)

    if not slug:
        return os.path.join("scripts", "untitled")

    return os.path.join("scripts", slug)
