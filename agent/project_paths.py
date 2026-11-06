"""Portable project-relative paths for local applications and scripts."""
from pathlib import Path


def project_root(application_file):
    """Resolve the repository root from a root-level application file."""
    return Path(application_file).resolve().parent


def default_collection_directory(application_file):
    """Return the local, Git-ignored manual-collection location."""
    return project_root(application_file) / "outputs" / "manual_collection_v1"
