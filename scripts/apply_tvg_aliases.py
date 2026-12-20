#!/usr/bin/env python3
"""Add the user's playlist TVG-ID aliases to the downloaded Israeli XMLTV guide.

The source guide is fetched from amitu20/il-epg. Its native channel IDs are
kept intact; only the two provider-specific playlist aliases are added.
"""
import copy
import xml.etree.ElementTree as ET
from pathlib import Path

GUIDE = Path("guide.xml")

# Playlist tvg-id -> channel ID in amitu20/il-epg/epg.xml.
# These mappings preserve the user's explicit provider-specific meanings.
ALIASES = {
    "KABBALA": "tm225",  # מכאן / Makan
    "GTV": "tm81",       # yes TV Drama (provider-specific playlist ID)
}

tree = ET.parse(GUIDE)
root = tree.getroot()
channels = {c.get("id"): c for c in root.findall("channel")}
programmes = root.findall("programme")

for alias_id, source_id in ALIASES.items():
    source = channels.get(source_id)
    if source is None:
        raise SystemExit(f"Missing source channel {source_id} for alias {alias_id}")

    source_programmes = [p for p in programmes if p.get("channel") == source_id]
    if not source_programmes:
        raise SystemExit(
            f"Source channel {source_id} has no programmes; refusing empty alias {alias_id}"
        )

    # Remove an old definition and its programme records before rebuilding it.
    existing = channels.get(alias_id)
    if existing is not None:
        root.remove(existing)
    for p in list(root.findall("programme")):
        if p.get("channel") == alias_id:
            root.remove(p)

    alias = copy.deepcopy(source)
    alias.set("id", alias_id)
    alias.tail = "\n  "
    source_index = list(root).index(source)
    root.insert(source_index + 1, alias)
    channels[alias_id] = alias

    for programme in source_programmes:
        mirrored = copy.deepcopy(programme)
        mirrored.set("channel", alias_id)
        root.append(mirrored)

ET.indent(tree, space="  ")
tree.write(GUIDE, encoding="UTF-8", xml_declaration=True)

print("Applied playlist TVG-ID aliases:")
for alias_id, source_id in ALIASES.items():
    count = sum(1 for p in root.findall("programme") if p.get("channel") == alias_id)
    print(f"  {alias_id} -> {source_id}: {count} programme(s)")
