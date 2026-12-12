"""
Tests for the client-side-only catalogue page generated from a packwiz
tracking pack (`wiki client-side`).
"""

import sys
from unittest.mock import patch

import pytest
import yaml

from mpmanager import cli, wiki


MODRINTH_ONLY = """\
name = "Better Lanterns"
filename = "Better-Lanterns.zip"
side = "both"

[download]
url = "https://cdn.modrinth.com/data/PGGrfcvL/versions/x/Better-Lanterns.zip"
hash-format = "sha512"
hash = "00"

[update]
[update.modrinth]
mod-id = "PGGrfcvL"
version = "x"
"""

CURSEFORGE_WITH_WEBSITE = """\
name = "Catalogue"
filename = "catalogue.jar"
side = "both"

[download]
hash-format = "sha1"
hash = "00"
mode = "metadata:curseforge"

[update]
[update.curseforge]
file-id = 1
project-id = 459701

[metadata]
[metadata.curseforge]
website = "https://www.curseforge.com/minecraft/mc-mods/catalogue"
"""

CURSEFORGE_NO_METADATA = """\
name = "Ding (Forge)"
filename = "ding.jar"

[update]
[update.curseforge]
file-id = 1
project-id = 12345
"""

URL_ONLY = """\
name = "Hand Added"
filename = "hand.jar"

[download]
url = "https://example.invalid/hand.jar"
"""


@pytest.fixture
def pack_dir(temp_repo):
    """An empty tracking pack under the temporary repo."""
    pack = temp_repo / "client-side-only" / "tracking-pack"
    (pack / "mods").mkdir(parents=True)
    (pack / "resourcepacks").mkdir()
    return pack


def _write_entry(pack, folder, entry_id, text):
    (pack / folder / f"{entry_id}.pw.toml").write_text(text)


def _write_catalogue(pack, catalogue):
    (pack / "catalogue.yaml").write_text(yaml.safe_dump(catalogue))


# ---------------------------------------------------------------------------
# Reading .pw.toml files


def test_link_prefers_recorded_website(pack_dir):
    _write_entry(pack_dir, "mods", "catalogue", CURSEFORGE_WITH_WEBSITE)

    entries = wiki.load_tracked_entries(pack_dir)

    assert entries["mods"]["catalogue"] == {
        "name": "Catalogue",
        "url": "https://www.curseforge.com/minecraft/mc-mods/catalogue",
    }


def test_link_derived_from_modrinth_id(pack_dir):
    _write_entry(pack_dir, "resourcepacks", "better-lanterns", MODRINTH_ONLY)

    entries = wiki.load_tracked_entries(pack_dir)

    assert entries["resourcepacks"]["better-lanterns"]["url"] == (
        "https://modrinth.com/project/PGGrfcvL"
    )


def test_link_derived_from_curseforge_project_id(pack_dir):
    _write_entry(pack_dir, "mods", "ding", CURSEFORGE_NO_METADATA)

    entries = wiki.load_tracked_entries(pack_dir)

    assert entries["mods"]["ding"]["url"] == "https://www.curseforge.com/projects/12345"


def test_no_link_without_update_or_metadata(pack_dir):
    _write_entry(pack_dir, "mods", "hand", URL_ONLY)

    entries = wiki.load_tracked_entries(pack_dir)

    assert entries["mods"]["hand"] == {"name": "Hand Added", "url": None}


def test_entry_without_name_is_an_error(pack_dir):
    _write_entry(pack_dir, "mods", "broken", 'filename = "broken.jar"\n')

    with pytest.raises(ValueError, match="no 'name' field"):
        wiki.load_tracked_entries(pack_dir)


def test_empty_pack_has_no_entries(pack_dir):
    assert wiki.load_tracked_entries(pack_dir) == {}


# ---------------------------------------------------------------------------
# Combining with catalogue.yaml


def test_entries_land_in_their_groups_with_notes(pack_dir):
    _write_entry(pack_dir, "mods", "catalogue", CURSEFORGE_WITH_WEBSITE)
    _write_entry(pack_dir, "mods", "ding", CURSEFORGE_NO_METADATA)
    _write_catalogue(pack_dir, {
        "sections": [{
            "heading": "Mods",
            "folder": "mods",
            "groups": [{
                "heading": "Other",
                "entries": ["catalogue", {"id": "ding", "note": "plays a sound"}],
            }],
        }],
    })

    context = wiki.build_client_side_catalogue(pack_dir)

    items = context["sections"][0]["groups"][0]["items"]
    assert [i["name"] for i in items] == ["Catalogue", "Ding (Forge)"]
    assert items[0]["note"] is None
    assert items[1]["note"] == "plays a sound"
    assert len(context["sections"]) == 1


def test_ungrouped_entry_is_listed_not_dropped(pack_dir):
    _write_entry(pack_dir, "mods", "catalogue", CURSEFORGE_WITH_WEBSITE)
    _write_entry(pack_dir, "resourcepacks", "better-lanterns", MODRINTH_ONLY)
    _write_catalogue(pack_dir, {
        "sections": [{"heading": "Mods", "folder": "mods",
                      "groups": [{"entries": ["catalogue"]}]}],
    })

    context = wiki.build_client_side_catalogue(pack_dir)

    last = context["sections"][-1]
    assert last["heading"] == wiki.CLIENT_SIDE_UNGROUPED
    assert [i["name"] for i in last["groups"][0]["items"]] == ["Better Lanterns"]


def test_catalogue_naming_an_untracked_entry_is_an_error(pack_dir):
    _write_catalogue(pack_dir, {
        "sections": [{"heading": "Mods", "folder": "mods",
                      "groups": [{"entries": ["missing"]}]}],
    })

    with pytest.raises(ValueError, match="'missing' is not a tracked entry"):
        wiki.build_client_side_catalogue(pack_dir)


def test_entry_in_the_wrong_section_folder_is_an_error(pack_dir):
    _write_entry(pack_dir, "resourcepacks", "better-lanterns", MODRINTH_ONLY)
    _write_catalogue(pack_dir, {
        "sections": [{"heading": "Mods", "folder": "mods",
                      "groups": [{"entries": ["better-lanterns"]}]}],
    })

    with pytest.raises(ValueError, match="not a tracked entry in mods/"):
        wiki.build_client_side_catalogue(pack_dir)


def test_catalogue_naming_an_entry_twice_is_an_error(pack_dir):
    _write_entry(pack_dir, "mods", "ding", CURSEFORGE_NO_METADATA)
    _write_catalogue(pack_dir, {
        "sections": [{"heading": "Mods", "folder": "mods",
                      "groups": [{"entries": ["ding"]}, {"entries": ["ding"]}]}],
    })

    with pytest.raises(ValueError, match="listed twice"):
        wiki.build_client_side_catalogue(pack_dir)


def test_missing_catalogue_is_an_error(pack_dir):
    with pytest.raises(ValueError, match="catalogue.yaml not found"):
        wiki.build_client_side_catalogue(pack_dir)


# ---------------------------------------------------------------------------
# Rendering and writing the page


def test_page_renders_links_unresolved_and_prose(pack_dir, temp_repo):
    _write_entry(pack_dir, "mods", "ding", CURSEFORGE_NO_METADATA)
    _write_entry(pack_dir, "mods", "hand", URL_ONLY)
    _write_catalogue(pack_dir, {
        "title": "Client Mods",
        "sections": [{"heading": "Mods", "folder": "mods", "groups": [
            {"heading": "Other", "entries": [{"id": "ding", "note": "beeps"}, "hand"]},
        ]}],
        "unresolved": [{"name": "Low On Fire", "group": "Resource Packs",
                        "reason": "ambiguous"}],
    })
    (pack_dir / "header.md").write_text("## Launcher setup\n\nSet RAM.\n")
    (pack_dir / "footer.md").write_text("## Known issues\n\nNone.\n")

    page = wiki.generate_client_side_page()
    text = page.read_text()

    assert page == temp_repo / "pages" / "client-side-mods.md"
    assert text.startswith("---\ntitle: Client Mods\n---\n")
    assert "- [Ding (Forge)](https://www.curseforge.com/projects/12345) — beeps\n" in text
    assert "\n- Hand Added\n" in text
    assert "## Not tracked by packwiz" in text
    assert "- **Low On Fire** (Resource Packs) — ambiguous\n" in text
    assert text.index("## Launcher setup") < text.index("### Other")
    assert text.index("## Not tracked by packwiz") < text.index("## Known issues")
    assert "\n\n\n" not in text
    assert text.endswith("None.\n")


def test_empty_pack_renders_a_page(pack_dir):
    _write_catalogue(pack_dir, {
        "sections": [{"heading": "Mods", "folder": "mods", "groups": [{"entries": []}]}],
    })

    text = wiki.generate_client_side_page().read_text()

    assert "## Mods\n\n_None tracked yet._\n" in text
    assert "Not tracked by packwiz" not in text
    assert wiki.CLIENT_SIDE_UNGROUPED not in text


def test_generation_writes_only_its_own_page(pack_dir, temp_repo):
    _write_catalogue(pack_dir, {"sections": []})
    mod_page = temp_repo / "pages" / "mods" / "keep.md"
    mod_page.write_text("keep me\n")
    index_page = temp_repo / "pages" / "mods.md"
    index_page.write_text("index\n")

    wiki.generate_client_side_page()

    assert mod_page.read_text() == "keep me\n"
    assert index_page.read_text() == "index\n"
    assert sorted(p.name for p in (temp_repo / "pages").iterdir()) == [
        "client-side-mods.md", "mods", "mods.md",
    ]


# ---------------------------------------------------------------------------
# Command line


def test_cli_client_side_generates_the_page(pack_dir, temp_repo, capsys):
    _write_catalogue(pack_dir, {"sections": []})

    with patch.object(sys, "argv", ["modpack-manager", "wiki", "client-side"]):
        assert cli.main() == 0

    assert (temp_repo / "pages" / "client-side-mods.md").exists()
    assert "Generated" in capsys.readouterr().out


def test_cli_client_side_reports_a_bad_catalogue(pack_dir, temp_repo, capsys):
    with patch.object(sys, "argv", ["modpack-manager", "wiki", "client-side"]):
        assert cli.main() == 1

    assert "catalogue.yaml not found" in capsys.readouterr().err
    assert not (temp_repo / "pages" / "client-side-mods.md").exists()
