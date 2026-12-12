#!/usr/bin/env python3
"""
Wiki page generation for mods.
"""

from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def get_repo_root():
    """Get repository root directory."""
    return Path(__file__).parent.parent.parent


def get_mod_dir(mod_slug):
    """Get mod custom directory."""
    return get_repo_root() / "moddata" / mod_slug


def get_wiki_page_path(mod_slug):
    """Get path to wiki page for mod."""
    return get_repo_root() / "pages" / "mods" / f"{mod_slug}.md"


def has_custom_wiki(mod_slug):
    """Check if mod has custom wiki.md file."""
    mod_dir = get_mod_dir(mod_slug)
    wiki_file = mod_dir / "wiki.md"
    return wiki_file.exists()


def _get_template():
    """Get Jinja2 template for wiki pages."""
    script_dir = Path(__file__).parent.parent
    template_dir = script_dir / "resources"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    return env.get_template("mod-page.template.j2")


def _get_index_template():
    """Get Jinja2 template for mods index page."""
    script_dir = Path(__file__).parent.parent
    template_dir = script_dir / "resources"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    return env.get_template("mods-index-template.j2")


def _read_custom_wiki_content(mod_slug: str) -> str:
    """Read custom wiki.md content for a mod, stripping YAML frontmatter if present."""
    mod_dir = get_mod_dir(mod_slug)
    wiki_file = mod_dir / "wiki.md"
    if not wiki_file.exists():
        return ""
    raw = wiki_file.read_text()
    # Strip leading YAML frontmatter block if present
    # Frontmatter format:
    # ---
    # key: value
    # ---
    if raw.startswith("---"):
        # Find the closing '---' after the opening line
        parts = raw.split("\n")
        # Skip first line ('---') and search for the next line that is exactly '---'
        end_idx = None
        for i in range(1, len(parts)):
            if parts[i].strip() == "---":
                end_idx = i
                break
        if end_idx is not None:
            # Content after frontmatter block
            content = "\n".join(parts[end_idx + 1 :]).lstrip("\n")
            return content
    return raw


def generate_simple_wiki_page(mod_slug, mod_data):
    """Generate simple wiki page for mod."""
    name = mod_data.get("name", mod_slug)
    description = mod_data.get("description", "")
    # Derive side from metadata.tags
    side = "unknown"
    metadata = mod_data.get("metadata", {})
    tags = metadata.get("tags", [])
    if isinstance(tags, list):
        for s in ("client", "server", "both"):
            if s in tags:
                side = s
                break
    
    metadata = mod_data.get("metadata", {})
    categories = metadata.get("categories", [])

    # Compute installed_in from per-modpack state
    from mpmanager import data as data_mod
    installed_in = data_mod.list_modpacks_with_mod(mod_slug)

    template = _get_template()
    content = template.render(
        name=name,
        description=description,
        side=side,
        categories=categories,
        metadata=metadata,
        installed_in=installed_in,
        custom_content="",
    )

    return content


def generate_custom_wiki_page(mod_slug, mod_data):
    """Generate custom wiki page using mod's wiki.md file."""
    mod_dir = get_mod_dir(mod_slug)
    wiki_file = mod_dir / "wiki.md"

    if not wiki_file.exists():
        return generate_simple_wiki_page(mod_slug, mod_data)

    # Read custom wiki content
    with open(wiki_file, "r") as f:
        custom_content = f.read()

    # Add modpack list if not already present
    from mpmanager import data as data_mod
    installed_in = data_mod.list_modpacks_with_mod(mod_slug)

    if installed_in and "### Modpacks" not in custom_content:
        custom_content += "\n\n### Modpacks\n\n"
        custom_content += "This mod is installed in the following modpacks:\n\n"
        for modpack in installed_in:
            custom_content += f"- {modpack}\n"

    return custom_content


def generate_wiki_page(mod_slug, mod_data):
    """Generate wiki page for mod using template, embedding custom wiki content if present."""
    name = mod_data.get("name", mod_slug)
    description = mod_data.get("description", "")
    side = "unknown"
    tags = mod_data.get("metadata", {}).get("tags", [])
    if isinstance(tags, list):
        for s in ("client", "server", "both"):
            if s in tags:
                side = s
                break

    metadata = mod_data.get("metadata", {})
    categories = metadata.get("categories", [])

    from mpmanager import data as data_mod
    installed_in = data_mod.list_modpacks_with_mod(mod_slug)

    # Read custom wiki.md content (without frontmatter) if present
    custom_content = _read_custom_wiki_content(mod_slug)

    # Render via the common template
    template = _get_template()
    content = template.render(
        name=name,
        description=description,
        side=side,
        categories=categories,
        metadata=metadata,
        installed_in=installed_in,
        custom_content=custom_content,
    )

    # Write to pages/mods/
    wiki_path = get_wiki_page_path(mod_slug)
    wiki_path.parent.mkdir(parents=True, exist_ok=True)

    with open(wiki_path, "w") as f:
        f.write(content)

    return wiki_path


def generate_all_wiki_pages():
    """Generate wiki pages for all mods."""
    from mpmanager import data

    mods_data = data.load_mods()
    mods = mods_data.get("mods", {})

    generated = []
    for mod_slug, mod_info in mods.items():
        wiki_path = generate_wiki_page(mod_slug, mod_info)
        generated.append(wiki_path)

    return generated


def get_mods_index_path():
    """Get path to mods index page."""
    return get_repo_root() / "pages" / "mods.md"


def get_mods_wiki_dir():
    """Get path to mods wiki directory."""
    return get_repo_root() / "pages" / "mods"


def clear_wiki_pages():
    """Clear all wiki pages (destructive operation).
    
    Removes all files in pages/mods/ and removes pages/mods.md.
    """
    import shutil
    
    repo_root = get_repo_root()
    mods_wiki_dir = get_mods_wiki_dir()
    mods_index = get_mods_index_path()
    
    # Remove pages/mods directory if it exists
    if mods_wiki_dir.exists():
        print(f"Removing {mods_wiki_dir}")
        shutil.rmtree(mods_wiki_dir)
    
    # Remove pages/mods.md if it exists
    if mods_index.exists():
        print(f"Removing {mods_index}")
        mods_index.unlink()


def _clean_display_name(name):
    """Clean display name by removing non-alphanumeric characters and bracketed explanations.
    
    This helps prevent markdown link issues with special characters in display names.
    """
    import re
    
    # Remove bracketed content (e.g., [Forge], (Fabric/Forge), etc.)
    # This handles explanatory information like [Forge], [Fabric], etc.
    name = re.sub(r'\[[^\]]*\]', '', name)
    name = re.sub(r'\([^\)]*\)', '', name)
    
    # Strip leading/trailing whitespace and clean up multiple spaces
    name = re.sub(r'\s+', ' ', name).strip()
    
    return name


def generate_mods_index():
    """Generate pages/mods.md index page with all mods grouped by category."""
    from mpmanager import data

    mods_data = data.load_mods()
    mods = mods_data.get("mods", {})

    # Build structure: {category: [(mod_slug, mod_name, display_name)]}
    categorized_mods = {}
    uncategorized_mods = []

    for mod_slug, mod_info in mods.items():
        name = mod_info.get("name", mod_slug)
        display_name = _clean_display_name(name)
        metadata = mod_info.get("metadata", {})
        categories = metadata.get("categories", [])

        if categories:
            for category in categories:
                if category not in categorized_mods:
                    categorized_mods[category] = []
                categorized_mods[category].append((mod_slug, display_name))
        else:
            uncategorized_mods.append((mod_slug, display_name))

    # Sort categories alphabetically
    sorted_categories = sorted(categorized_mods.keys())

    # Sort mods within each category by name
    for category in categorized_mods:
        categorized_mods[category].sort(key=lambda x: x[1].lower())

    # Sort uncategorized mods by name
    uncategorized_mods.sort(key=lambda x: x[1].lower())

    # Generate markdown content using Jinja2 template
    template = _get_index_template()
    content = template.render(
        sorted_categories=sorted_categories,
        categorized_mods=categorized_mods,
        uncategorized_mods=uncategorized_mods,
    )

    # Write to pages/mods.md
    index_path = get_mods_index_path()
    index_path.parent.mkdir(parents=True, exist_ok=True)

    with open(index_path, "w") as f:
        f.write(content)

    return index_path



# ---------------------------------------------------------------------------
# Client-side-only catalogue (#9)
#
# The page is generated from a packwiz pack that is only a tracking store:
# packwiz keeps the *.pw.toml files, and catalogue.yaml plus header.md and
# footer.md beside them are kept by hand.

CLIENT_SIDE_UNGROUPED = "Not yet grouped"


def get_client_side_pack_dir():
    """Get path to the client-side-only tracking pack."""
    return get_repo_root() / "client-side-only" / "tracking-pack"


def get_client_side_page_path():
    """Get path to the generated client-side-only catalogue page."""
    return get_repo_root() / "pages" / "client-side-mods.md"


def _project_url(meta):
    """Best link for a .pw.toml: its recorded website, else one derived from
    the update source. None when the file carries neither."""
    for source in (meta.get("metadata") or {}).values():
        if isinstance(source, dict) and source.get("website"):
            return source["website"]

    update = meta.get("update") or {}

    modrinth = update.get("modrinth") or {}
    if modrinth.get("mod-id"):
        return f"https://modrinth.com/project/{modrinth['mod-id']}"

    curseforge = update.get("curseforge") or {}
    if curseforge.get("project-id"):
        return f"https://www.curseforge.com/projects/{curseforge['project-id']}"

    return None


def load_tracked_entries(pack_dir):
    """Read every *.pw.toml under pack_dir.

    Returns {folder: {id: {"name", "url"}}}, where folder is the file's
    directory relative to the pack and id its file name less ".pw.toml".
    Raises ValueError for a file packwiz could not have written (no name).
    """
    import tomllib

    entries = {}
    for path in sorted(Path(pack_dir).rglob("*.pw.toml")):
        with open(path, "rb") as f:
            meta = tomllib.load(f)

        name = meta.get("name")
        if not name:
            raise ValueError(f"{path}: no 'name' field")

        folder = path.parent.relative_to(pack_dir).as_posix()
        entry_id = path.name[: -len(".pw.toml")]
        entries.setdefault(folder, {})[entry_id] = {
            "name": name,
            "url": _project_url(meta),
        }

    return entries


def build_client_side_catalogue(pack_dir):
    """Combine the tracked entries with catalogue.yaml into render context.

    Every tracked entry appears exactly once: in the group catalogue.yaml
    puts it in, or else under a trailing "Not yet grouped" section. Raises
    ValueError when catalogue.yaml names an entry that is not tracked, or
    names one twice.
    """
    import yaml

    pack_dir = Path(pack_dir)
    catalogue_file = pack_dir / "catalogue.yaml"
    if not catalogue_file.exists():
        raise ValueError(f"{catalogue_file} not found")

    with open(catalogue_file) as f:
        catalogue = yaml.safe_load(f) or {}

    tracked = load_tracked_entries(pack_dir)
    placed = set()
    sections = []

    for section in catalogue.get("sections") or []:
        folder = section.get("folder", "")
        groups = []
        for group in section.get("groups") or []:
            items = []
            for entry in group.get("entries") or []:
                if isinstance(entry, dict):
                    entry_id, note = entry.get("id"), entry.get("note")
                else:
                    entry_id, note = entry, None

                if entry_id not in tracked.get(folder, {}):
                    raise ValueError(
                        f"catalogue.yaml: '{entry_id}' is not a tracked entry "
                        f"in {folder or 'the pack root'}/"
                    )
                if (folder, entry_id) in placed:
                    raise ValueError(f"catalogue.yaml: '{entry_id}' is listed twice")

                placed.add((folder, entry_id))
                items.append({**tracked[folder][entry_id], "note": note})

            groups.append({"heading": group.get("heading"), "items": items})

        sections.append({"heading": section.get("heading", folder), "groups": groups})

    leftovers = [
        {**data, "note": None}
        for folder, folder_entries in sorted(tracked.items())
        for entry_id, data in sorted(folder_entries.items())
        if (folder, entry_id) not in placed
    ]
    if leftovers:
        leftovers.sort(key=lambda item: item["name"].lower())
        sections.append(
            {"heading": CLIENT_SIDE_UNGROUPED, "groups": [{"heading": None, "items": leftovers}]}
        )

    def read_optional(name):
        path = pack_dir / name
        return path.read_text().strip() if path.exists() else ""

    return {
        "title": catalogue.get("title", "Client-Side-Only Mods"),
        "header": read_optional("header.md"),
        "footer": read_optional("footer.md"),
        "sections": sections,
        "unresolved": catalogue.get("unresolved") or [],
    }


def generate_client_side_page():
    """Generate pages/client-side-mods.md from the tracking pack.

    Writes that one file and touches nothing else. Returns its path.
    """
    context = build_client_side_catalogue(get_client_side_pack_dir())

    script_dir = Path(__file__).parent.parent
    env = Environment(
        loader=FileSystemLoader(str(script_dir / "resources")),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    content = env.get_template("client-side-mods-template.j2").render(**context)

    page_path = get_client_side_page_path()
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(content)

    return page_path
