"""
Pytest configuration and fixtures for mod-manager tests.
"""

import os
import shutil
import tempfile
from pathlib import Path

import pytest
import yaml


@pytest.fixture(autouse=True)
def temp_repo(tmp_path, monkeypatch):
    """Create a temporary repository structure for testing.
    
    This fixture runs automatically for all tests to ensure they don't
    modify real repository files.
    """
    repo = tmp_path / "test_repo"
    repo.mkdir()

    # Create directory structure
    (repo / "moddata").mkdir()
    (repo / "pages" / "mods").mkdir(parents=True)
    # No template files here: wiki.py loads its Jinja templates from the real
    # bin/resources/, relative to its own file, not from the repo root.

    # Create empty mods.yaml
    mods_yaml = repo / "moddata" / "mods.yaml"
    with open(mods_yaml, "w") as f:
        yaml.dump({"mods": {}}, f)

    # Add mpmanager to path
    import sys
    # When running from bin/, mpmanager is in bin/mpmanager
    # When running from repo root, mpmanager is in bin/mpmanager
    source_modpack_manager = Path(__file__).parent.parent / "mpmanager"
    if not source_modpack_manager.exists():
        # Try from repo root
        source_modpack_manager = Path(__file__).parent.parent.parent / "bin" / "mpmanager"
    if str(source_modpack_manager) not in sys.path:
        sys.path.insert(0, str(source_modpack_manager))

    # Monkey patch get_repo_root functions
    # The patch must be applied before modules are imported to prevent
    # any module-level code from using the real get_repo_root
    def mock_get_repo_root():
        return repo

    # Import modules and patch immediately
    import mpmanager.data
    import mpmanager.packwiz
    import mpmanager.wiki

    # Patch the functions - this will override any calls to get_repo_root
    # The monkeypatch will ensure all calls to get_repo_root() use the mock
    monkeypatch.setattr(mpmanager.data, "get_repo_root", mock_get_repo_root)
    monkeypatch.setattr(mpmanager.packwiz, "get_repo_root", mock_get_repo_root)
    monkeypatch.setattr(mpmanager.wiki, "get_repo_root", mock_get_repo_root)

    yield repo


@pytest.fixture
def sample_mod_data():
    """Sample mod entry in the current moddata/mods.yaml schema.

    Side is a metadata tag; modpack membership lives in per-modpack state
    files, not in the entry.
    """
    return {
        "name": "Test Mod",
        "description": "A test mod",
        "curseforge_id": 12345,
        "metadata": {"tags": ["both"]},
    }


@pytest.fixture
def sample_modpack_dir(temp_repo):
    """Create a sample modpack directory."""
    modpack_dir = temp_repo / "test-modpack-1.20.1"
    modpack_dir.mkdir()
    (modpack_dir / "mods").mkdir()

    # Create pack.toml
    pack_toml = modpack_dir / "pack.toml"
    pack_toml.write_text("""name = "Test Modpack"
author = "Test"
version = "1.0.0"
pack-format = "packwiz:1.1.0"

[versions]
minecraft = "1.20.1"
forge = "47.2.0"
""")

    return modpack_dir


@pytest.fixture
def sample_mod_toml(temp_repo, sample_modpack_dir):
    """Create a sample mod .pw.toml file."""
    mod_toml = sample_modpack_dir / "mods" / "test-mod.pw.toml"
    mod_toml.write_text("""name = "Test Mod"
filename = "test-mod-1.20.1.jar"
side = "both"

[download]
hash-format = "sha1"
hash = "testhash"
mode = "metadata:curseforge"

[update]
[update.curseforge]
file-id = 12345
project-id = 12345

[metadata]
[metadata.curseforge]
website = "https://www.curseforge.com/minecraft/mc-mods/test-mod"
""")
    return mod_toml

