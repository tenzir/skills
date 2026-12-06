"""Inspect resolved fields from tenzir-ocsf. Expand objects by dotted path."""
import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
import re

ROOT = Path(os.environ.get("TENZIR_OCSF_DIR",
                           Path(__file__).resolve().parents[2] / "tenzir-ocsf"))
VERSION = os.environ.get("OCSF_VERSION", "1.10.0")


def read_yaml(path):
    try:
        import yaml
    except ImportError:
        raise SystemExit("The optional OCSF worksheet and viewer need PyYAML.")
    try:
        # Preserve enum keys and profile flags exactly as written.
        with path.open(encoding="utf-8") as stream:
            return yaml.load(stream, Loader=getattr(yaml, "CBaseLoader", yaml.BaseLoader))
    except OSError as err:
        raise SystemExit(f"Cannot read {path}. Check TENZIR_OCSF_DIR and OCSF_VERSION.") from err


@lru_cache(None)
def index(group):
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?", VERSION):
        raise SystemExit("Set OCSF_VERSION to a version such as 1.10.0.")
    directory = ROOT / ("v" + VERSION)
    if read_yaml(directory / "version.yaml")["version"] != VERSION:
        raise SystemExit("The selected OCSF schema version does not match version.yaml.")
    key = "uid" if group == "classes" else "name"
    entries = read_yaml(directory / (group + ".yaml"))[group]
    return {entry[key]: ROOT / entry["path"] for entry in entries if key in entry}


@lru_cache(None)
def node(group, key):
    return read_yaml(index(group)[key])


def fields(uid, profiles=(), paths=()):
    root = node("classes", str(uid))
    if set(profiles) - set(root.get("profiles", [])):
        raise ValueError("unsupported profile")
    nodes = {}

    def visit(item, path):
        attrs = {k: v for k, v in item["attributes"].items()
                 if not v.get("profile") or v["profile"] in profiles}
        nodes[path] = {"constraints": item.get("constraints", {}), "fields": attrs}

    visit(root, "")
    for path in paths:
        parent = ""
        for part in path.split("."):
            obj = nodes[parent]["fields"][part]["object"]
            parent = (parent + "." + part).lstrip(".")
            visit(node("objects", obj), parent)
    return nodes


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("uid")
    p.add_argument("--profile", action="append", default=[])
    p.add_argument("--expand", action="append", default=[])
    a = p.parse_args()
    try:
        print(json.dumps(fields(a.uid, a.profile, a.expand), indent=2))
    except (KeyError, ValueError) as err:
        p.error(f"invalid class, profile or object path: {err}")
