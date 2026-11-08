"""Portable project-relative paths for local applications and scripts."""
from pathlib import Path


def project_root(application_file):
    """Resolve the LLM-testing root from an app or root-level application file."""
    application_path = Path(application_file).resolve()
    return application_path.parent.parent if application_path.parent.name == "app" else application_path.parent


def default_collection_directory(application_file, collection_id="pilot"):
    """Return the local, Git-ignored manual-collection location."""
    if collection_id == "main_collection_v2":
        return project_root(application_file) / "outputs" / "main_collection_v2"
    return project_root(application_file) / "outputs" / "manual_collection"
