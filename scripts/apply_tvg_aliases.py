#!/usr/bin/env python3
"""Add playlist TVG-ID aliases to the XMLTV guide without changing source IDs.

Aliases let IPTV clients match playlist tvg-id values to the intended EPG
channel. Programme entries are copied only when the source channel has data.
"""
import copy
import xml.etree.ElementTree as ET
from pathlib import Path

GUIDE = Path("guide.xml")

# Playlist tvg-id -> canonical XMLTV channel id already defined in guide.xml.
ALIASES = {
    "KABBALA": "CH32",  # Makan
    "GTV": "YESU",      # yes TV Drama
}

tree = ET.parse(GUIDE)
root = tree.getroot()
channels = {c.get("id"): c for c in root.findall("channel")}

for alias_id, source_id in ALIASES.items():
    source = channels.get(source_id)
    if source is None:
        raise SystemExit(f"Missing source channel {source_id} for alias {alias_id}")

    # Replace any stale/misleading channel definition for this playlist ID.
    existing = channels.get(alias_id)
    if existing is not None:
        root.remove(existing)

    alias = copy.deepcopy(source)
    alias.set("id", alias_id)
    # XMLTV channel ids must be unique; insert alias beside the source.
    source_index = list(root).index(source)
    root.insert(source_index + 1, alias)
    channels[alias_id] = alias

    # Mirror programme records only when the canonical channel has real data.
    # Existing records and all unrelated channels remain untouched.
    for programme in list(root.findall("programme")):
        if programme.get("channel") == alias_id:
            root.remove(programme)
    source_programmes = [
        p for p in root.findall("programme")
        if p.get("channel") == source_id
    ]
    for programme in source_programmes:
        mirrored = copy.deepcopy(programme)
        mirrored.set("channel", alias_id)
        root.append(mirrored)

ET.indent(tree, space="  ")
tree.write(GUIDE, encoding="UTF-8", xml_declaration=True)

print("Applied playlist TVG-ID aliases:")
for alias_id, source_id in ALIASES.items():
    count = sum(1 for p in root.findall("programme") if p.get("channel") == alias_id)
    print(f"  {alias_id} -> {source_id}: {count} programme(s) mirrored")
