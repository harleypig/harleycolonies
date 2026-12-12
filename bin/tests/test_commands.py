"""
Tests for commands.py module.
"""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from mpmanager import commands, data, packwiz


def test_add_mod(temp_repo):
    """Test adding a mod."""
    result = commands.add_mod("test-mod", curseforge_id=12345, side="both")
    assert result == 0
    mod = data.get_mod("test-mod")
    assert mod is not None
    assert mod["curseforge_id"] == 12345
    assert mod["metadata"]["tags"] == ["both"]


def test_add_mod_duplicate(temp_repo):
    """Test adding a duplicate mod."""
    commands.add_mod("test-mod")
    result = commands.add_mod("test-mod")
    assert result == 1


def test_update_mod(temp_repo):
    """Test updating a mod."""
    commands.add_mod("test-mod")
    result = commands.update_mod("test-mod", side="client")
    assert result == 0
    mod = data.get_mod("test-mod")
    assert mod["metadata"]["tags"] == ["client"]


def test_update_mod_not_found(temp_repo):
    """Test updating a mod that doesn't exist."""
    result = commands.update_mod("nonexistent", side="client")
    assert result == 1


def test_remove_mod(temp_repo):
    """Test removing a mod."""
    commands.add_mod("test-mod")
    result = commands.remove_mod("test-mod")
    assert result == 0
    assert data.get_mod("test-mod") is None


def test_remove_mod_not_found(temp_repo):
    """Test removing a mod that doesn't exist."""
    result = commands.remove_mod("nonexistent")
    assert result == 1


@patch("mpmanager.commands.validation")
@patch("mpmanager.commands.packwiz")
def test_modpack_add(mock_packwiz, mock_validation, temp_repo, sample_modpack_dir):
    """Test adding mod to modpack."""
    mock_packwiz.get_modpack_path = lambda d: temp_repo / d
    mock_packwiz.find_mod_file = lambda d, s: "test-mod.pw.toml"
    mock_packwiz.get_mod_side_from_packwiz = lambda d, f: "both"

    mock_validation.check_packwiz_available.return_value = (True, None)
    mock_validation.validate_mod_data.return_value = (True, None)
    mock_validation.validate_mod_id.return_value = (True, None)
    mock_packwiz.install_mod.return_value = MagicMock(returncode=0)

    commands.add_mod("test-mod", curseforge_id=12345)
    result = commands.modpack_add("test-modpack-1.20.1", "test-mod")
    assert result == 0
    assert data.get_modpack_list("test-mod", "test-modpack-1.20.1") == "installed_in"
    assert data.get_mod("test-mod")["metadata"]["tags"] == ["both"]


@patch("mpmanager.commands.packwiz")
def test_modpack_remove_mod(mock_packwiz, temp_repo, sample_modpack_dir):
    """Test removing mod from modpack (the CLI's `modpack remove-mod`)."""
    mock_packwiz.find_mod_file = lambda d, s: "test-mod.pw.toml"
    mock_packwiz.remove_mod.return_value = MagicMock(returncode=0)

    commands.add_mod("test-mod")
    data.add_to_modpack("test-mod", "test-modpack-1.20.1", "installed_in")
    result = commands.modpack_remove_mod("test-modpack-1.20.1", "test-mod")
    assert result == 0
    assert data.get_modpack_list("test-mod", "test-modpack-1.20.1") is None


def test_modpack_reject(temp_repo):
    """Test rejecting mod from modpack."""
    commands.add_mod("test-mod")
    result = commands.modpack_reject("test-modpack-1.20.1", "test-mod", "Test reason")
    assert result == 0
    state = data.load_modpack_state("test-modpack-1.20.1")
    assert state["mods"]["test-mod"] == {"status": "rejected", "reason": "Test reason"}


def test_list_mods_empty(temp_repo):
    """Test listing mods when none exist."""
    result = commands.list_mods()
    assert result == 0


def test_list_mods(temp_repo):
    """Test listing mods."""
    commands.add_mod("test-mod", side="both")
    result = commands.list_mods()
    assert result == 0


def test_list_mods_with_modpack(temp_repo):
    """Test listing mods in a modpack."""
    commands.add_mod("test-mod")
    data.add_to_modpack("test-mod", "test-modpack-1.20.1", "installed_in")
    result = commands.list_mods(modpack="test-modpack-1.20.1")
    assert result == 0


def test_list_mods_specific_mod(temp_repo):
    """Test listing specific mod information."""
    commands.add_mod("test-mod", side="both")
    result = commands.list_mods(mod_slug="test-mod")
    assert result == 0


def test_list_mods_not_found(temp_repo):
    """Test listing a mod that doesn't exist."""
    result = commands.list_mods(mod_slug="nonexistent")
    assert result == 1


def test_list_category_names(temp_repo):
    """Test listing category names."""
    # Add mods with categories
    commands.add_mod("test-mod-1", curseforge_id=12345)
    commands.add_mod("test-mod-2", curseforge_id=12346)
    
    # Set metadata with categories
    mods_data = data.load_mods()
    mods_data["mods"]["test-mod-1"]["metadata"] = {
        "categories": ["adventure-rpg", "library-api"]
    }
    mods_data["mods"]["test-mod-2"]["metadata"] = {
        "categories": ["library-api", "technology"]
    }
    data.save_mods(mods_data)
    
    result = commands.list_mods(category_names=True)
    assert result == 0


def test_list_categories_all(temp_repo):
    """Test listing all categories."""
    # Add mods with categories
    commands.add_mod("test-mod-1", curseforge_id=12345)
    commands.add_mod("test-mod-2", curseforge_id=12346)
    
    # Set metadata with categories and website
    mods_data = data.load_mods()
    mods_data["mods"]["test-mod-1"]["name"] = "Test Mod 1"
    mods_data["mods"]["test-mod-1"]["metadata"] = {
        "categories": ["adventure-rpg"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-1"
    }
    mods_data["mods"]["test-mod-2"]["name"] = "Test Mod 2"
    mods_data["mods"]["test-mod-2"]["metadata"] = {
        "categories": ["library-api"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-2"
    }
    data.save_mods(mods_data)
    
    result = commands.list_mods(categories=[])
    assert result == 0


def test_list_categories_filtered(temp_repo):
    """Test listing filtered categories."""
    # Add mods with categories
    commands.add_mod("test-mod-1", curseforge_id=12345)
    commands.add_mod("test-mod-2", curseforge_id=12346)
    
    # Set metadata with categories and website
    mods_data = data.load_mods()
    mods_data["mods"]["test-mod-1"]["name"] = "Test Mod 1"
    mods_data["mods"]["test-mod-1"]["metadata"] = {
        "categories": ["adventure-rpg", "library-api"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-1"
    }
    mods_data["mods"]["test-mod-2"]["name"] = "Test Mod 2"
    mods_data["mods"]["test-mod-2"]["metadata"] = {
        "categories": ["library-api"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-2"
    }
    data.save_mods(mods_data)
    
    result = commands.list_mods(categories=["library-api"])
    assert result == 0


def test_list_categories_multiple(temp_repo):
    """Test listing multiple categories."""
    # Add mods with categories
    commands.add_mod("test-mod-1", curseforge_id=12345)
    commands.add_mod("test-mod-2", curseforge_id=12346)
    
    # Set metadata with categories and website
    mods_data = data.load_mods()
    mods_data["mods"]["test-mod-1"]["name"] = "Test Mod 1"
    mods_data["mods"]["test-mod-1"]["metadata"] = {
        "categories": ["adventure-rpg"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-1"
    }
    mods_data["mods"]["test-mod-2"]["name"] = "Test Mod 2"
    mods_data["mods"]["test-mod-2"]["metadata"] = {
        "categories": ["library-api"],
        "website": "https://www.curseforge.com/minecraft/mc-mods/test-mod-2"
    }
    data.save_mods(mods_data)
    
    result = commands.list_mods(categories=["adventure-rpg", "library-api"])
    assert result == 0


def test_generate_wiki_index(temp_repo):
    """Test generating wiki index page."""
    # Add mods with categories
    commands.add_mod("test-mod-1", curseforge_id=12345)
    commands.add_mod("test-mod-2", curseforge_id=12346)
    
    # Set names and categories
    mods_data = data.load_mods()
    mods_data["mods"]["test-mod-1"]["name"] = "Test Mod 1"
    mods_data["mods"]["test-mod-1"]["metadata"] = {
        "categories": ["adventure-rpg"]
    }
    mods_data["mods"]["test-mod-2"]["name"] = "Test Mod 2"
    mods_data["mods"]["test-mod-2"]["metadata"] = {
        "categories": ["library-api"]
    }
    data.save_mods(mods_data)
    
    result = commands.generate_wiki(index=True)
    assert result == 0
    
    # Check that index file was created
    from mpmanager import wiki
    index_path = wiki.get_mods_index_path()
    assert index_path.exists()


# Tests for new command structure

def test_mod_update(temp_repo):
    """Test mod update command."""
    commands.add_mod("test-mod")
    result = commands.mod_update("test-mod", side="client")
    assert result == 0
    mod = data.get_mod("test-mod")
    assert mod["metadata"]["tags"] == ["client"]


def test_mod_update_curseforge_id(temp_repo):
    """Test mod update with curseforge_id."""
    commands.add_mod("test-mod")
    result = commands.mod_update("test-mod", curseforge_id=12345)
    assert result == 0
    mod = data.get_mod("test-mod")
    assert mod["curseforge_id"] == 12345


def test_mod_remove_from_modpack(temp_repo, sample_modpack_dir, monkeypatch):
    """Test mod remove from modpack."""
    # monkeypatch, not plain assignment: these stubs replace attributes on the
    # real packwiz module and must be undone when the test ends.
    monkeypatch.setattr(packwiz, "get_modpack_path", lambda d: temp_repo / d)
    monkeypatch.setattr(packwiz, "find_mod_file", lambda d, s: "test-mod.pw.toml")
    monkeypatch.setattr(
        packwiz, "remove_mod", MagicMock(return_value=MagicMock(returncode=0))
    )

    commands.add_mod("test-mod")
    data.add_to_modpack("test-mod", "test-modpack-1.20.1", "installed_in")
    result = commands.mod_remove("test-mod", from_modpack="test-modpack-1.20.1")
    assert result == 0


def test_mod_remove_from_modpacks_dir(temp_repo):
    """Test mod remove from modpacks directory."""
    commands.add_mod("test-mod")
    result = commands.mod_remove("test-mod")
    assert result == 0
    assert data.get_mod("test-mod") is None


def test_wiki_generate_all(temp_repo):
    """Test wiki generate --all command."""
    commands.add_mod("test-mod")
    result = commands.wiki_generate(all_pages=True)
    assert result == 0


def test_wiki_generate_mod(temp_repo):
    """Test wiki generate --mod command."""
    commands.add_mod("test-mod")
    result = commands.wiki_generate(mod_slug="test-mod")
    assert result == 0


def test_wiki_generate_index(temp_repo):
    """Test wiki generate --index command."""
    commands.add_mod("test-mod")
    result = commands.wiki_generate(index=True)
    assert result == 0

