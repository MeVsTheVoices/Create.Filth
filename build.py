"""Rebuild private CurseForge client and dedicated-server archives from immutable inputs."""

import argparse
import csv
import hashlib
import html
import json
import re
import shutil
import subprocess
import tempfile
from copy import copy
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from art import last_train

ROOT = Path(__file__).resolve().parent
VERSION = "0.1.0-rc4"
TITLE = "Create Filth: Brasswater"
QUESTS = "config/ftbquests/quests/"
BASE = {
    "client": ("10035174", "Create-Evolution-MC-1.21.1-10.0.0.zip",
               "3f7c2e1c62322d2409b6b25e79b4d3036c0c8e10a17da3916171a65c5469118b"),
    "server": ("10035259", "Create-Evolution-Server-Pack-MC-1.21.1-10.0.0.zip",
               "7d7f68e9818ab86a5ba14e75e0aaafdd39951c3f1de01795d16f9fb95c0f4e26"),
}


@dataclass(frozen=True)
class Mod:
    project: str
    file: str
    name: str
    sha256: str


def mods():
    with (ROOT / "pack.lock.csv").open() as f:
        rows = [Mod(**r) for r in csv.DictReader(f)]
    for field in ("project", "file", "name"):
        if len({getattr(m, field) for m in rows}) != len(rows):
            raise ValueError(f"Duplicate {field} in pack lock")
    return rows


def check_hash(path, expected):
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"{path}: expected SHA-256 {expected}, got {actual}")
    return path


def fetch(cache, file_id, name, digest):
    dest = cache / name
    if not dest.exists():
        url = f"https://mediafilez.forgecdn.net/files/{file_id[:-3]}/{int(file_id[-3:])}/{quote(name)}"
        print(f"Downloading {name}", flush=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            part = Path(tmp) / name
            with urlopen(Request(url, headers={"User-Agent": "Brasswater-Pack/0.1"}), timeout=120) as r:
                with part.open("wb") as w:
                    shutil.copyfileobj(r, w)
            check_hash(part, digest).replace(dest)
    else:
        check_hash(dest, digest)
    return dest


def fetch_chris(cache):
    pin = json.loads((ROOT / "chris.lock.json").read_text())
    dest = cache / pin["name"]
    if dest.exists():
        return check_hash(dest, pin["sha256"])
    if not shutil.which("gh"):
        raise SystemExit(f"Install gh with read access to {pin['repo']}, or supply {dest}")
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        subprocess.run(["gh", "release", "download", pin["tag"], "--repo", pin["repo"],
                        "--pattern", pin["name"], "--dir", tmp], check=True)
        check_hash(Path(tmp) / pin["name"], pin["sha256"]).replace(dest)
    return dest


def uid(key):
    # Positive signed longs, independent of title, row order and translated text.
    return "4" + hashlib.sha256(("brasswater:" + key).encode()).hexdigest()[:15].upper()


def quest_overlay(base, prefix):
    with (ROOT / "quests.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    group = uid("group")
    ids = {group}
    existing = set()
    for n in base.namelist():
        if n.startswith(prefix + QUESTS) and n.endswith(".snbt"):
            existing.update(re.findall(rb"\b[0-9A-F]{16}\b", base.read(n)))
    lang = {f"chapter_group.{group}.title": "Brasswater Works"}
    chapters = {}
    seen = set()
    for row in rows:
        chapter, key = row["chapter"], row["key"]
        chapter_id = uid("chapter/" + chapter)
        if chapter not in chapters:
            chapters[chapter] = []
            ids.add(chapter_id)
            lang[f"chapter.{chapter_id}.title"] = chapter
        deps = row["depends"].split(",") if row["depends"] else []
        if key in seen or any(d not in seen for d in deps):
            raise ValueError(f"{key}: duplicate, forward or unknown quest dependency")
        seen.add(key)
        qid, tid, rid = (uid(k + "/" + key) for k in ("quest", "task", "reward"))
        item = row["item"]
        task = {"id": tid, "type": "checkmark"} if item == "-" else {
            "id": tid, "type": "item", "item": {"id": item, "count": 1}}
        reward = ({"type": "gamestage", "stage": row["stage_reward"]} if row["stage_reward"]
                  else {"type": "xp", "xp": 25 if item == "-" else 10})
        chapters[chapter].append({
            "id": qid, "x": float(row["x"]), "y": float(row["y"]),
            "tasks": [task], "dependencies": [uid("quest/" + d) for d in deps],
            "rewards": [{"id": rid, **reward}],
        })
        ids.update((qid, tid, rid))
        lang[f"quest.{qid}.title"] = row["title"]
        lang[f"quest.{qid}.quest_desc"] = [row["brief"]]
    if (len(ids) != 1 + len(chapters) + 3 * len(rows)
            or any(i.encode() in existing for i in ids)):
        raise ValueError("Quest ID collision")

    def insert(path, closing, new):
        body = base.read(prefix + path).decode().rstrip()
        if not body.endswith(closing):
            raise ValueError(f"Unexpected upstream SNBT structure: {path}")
        return (body[:-len(closing)] + new + "\n" + closing + "\n").encode()

    groups_path = QUESTS + "chapter_groups.snbt"
    groups = base.read(prefix + groups_path).decode()
    if groups.count("]") != 1:
        raise ValueError("Unexpected chapter group list")
    result = {
        groups_path: groups.replace("]", '{ id: "' + group + '" }\n\t]').encode(),
        QUESTS + "lang/en_us.snbt": insert(QUESTS + "lang/en_us.snbt", "}",
            "\n".join(f"\t{k}: {json.dumps(v)}" for k, v in lang.items())),
    }
    for i, (name, quests) in enumerate(chapters.items()):
        filename = "brasswater_" + name.replace(" ", "_").lower()
        path = QUESTS + "chapters/" + filename + ".snbt"
        if prefix + path in base.namelist():
            raise ValueError(f"Chapter path collision: {path}")
        result[path] = json.dumps({
            "id": uid("chapter/" + name), "group": group, "filename": filename,
            "order_index": i, "icon": quests[0]["tasks"][0]["item"],
            "autofocus_id": quests[0]["id"], "quests": quests,
        }, indent=2).encode()
    art = "kubejs/data/immersive_paintings/paintings/brasswater_last_train"
    result[art + ".json"] = json.dumps({"name": "Last Train over Brasswater",
        "author": "Brasswater Works", "width": 4, "height": 2, "resolution": 16}).encode()
    result[art + ".png"] = last_train()
    return result


def write_pack(kind, source, output, jars, chris):
    prefix = "overrides/" if kind == "client" else ""
    with ZipFile(source) as base, ZipFile(output, "w") as out:
        extra = {prefix + k: v for k, v in quest_overlay(base, prefix).items()}
        for resource in sorted((ROOT / "kubejs/data").rglob("*.json")):
            path = prefix + resource.relative_to(ROOT).as_posix()
            if path in base.namelist():
                raise ValueError(f"Data path collision: {path}")
            extra[path] = resource.read_bytes()
        extra[prefix + "config/ftbmaterials-startup.snbt"] = (
            b"{ tweaks: { tweak_loot_tables: false, tweak_recipes: false, tweak_worldgen: false } }\n")
        hook = "kubejs/server_scripts/brasswater_backup.js"
        extra[prefix + hook] = (ROOT / hook).read_bytes()
        settings = {
            "config/aeroclaims-server.toml": [
                ('partyProvider = "OPAC"', 'partyProvider = "FTB_TEAMS"'),
                ('claimProvider = "OPAC"', 'claimProvider = "FTB_CHUNKS"')],
            "config/openpartiesandclaims-server.toml": [
                ('claimableDimensionsListType = "ALL_BUT"', 'claimableDimensionsListType = "ONLY"'),
                ('allowExistingForceloadsInUnclaimableDimensions = false',
                 'allowExistingForceloadsInUnclaimableDimensions = true')],
        }
        for path, replacements in settings.items():
            path = prefix + path
            body = base.read(path)
            for old, new in replacements:
                if body.count(old.encode()) != 1:
                    raise ValueError(f"{path}: unexpected upstream setting: {old}")
                body = body.replace(old.encode(), new.encode())
            extra[path] = body
        m = json.loads(base.read("manifest.json"))
        if kind == "client":
            pinned = {f["projectID"] for f in m["files"]}
            if pinned.intersection(int(mod.project) for mod in jars):
                raise ValueError("Overlay duplicates an upstream project")
            m.update(name=TITLE, version=VERSION, author="Brasswater Works; base: Lupin")
            m["files"].extend({"projectID": int(mod.project), "fileID": int(mod.file),
                               "required": True} for mod in jars)
            listing = base.read("modlist.html").decode()
            if listing.count("</ul>") != 1:
                raise ValueError("Unexpected mod list format")
            links = "\n".join(f'<li><a href="https://www.curseforge.com/projects/{mod.project}">'
                              f'{html.escape(mod.name)}</a></li>' for mod in jars)
            extra["modlist.html"] = listing.replace("</ul>", links + "\n</ul>").encode()
        else:
            for jar in [*jars.values(), chris]:
                path = "mods/" + jar.name
                if path in base.namelist():
                    raise ValueError(f"Upstream already provides {path}")
                extra[path] = jar
            extra["config/chriscalling.properties"] = (
                b"# Operator opt-in; supply credentials only on the server host.\n"
                b"enabled=false\nmirrorPlayerChat=false\n")
            m["files"].extend(sorted(set(extra) - set(m["files"])))
        extra["manifest.json"] = json.dumps(m, indent=2).encode()
        for info in base.infolist():
            if info.filename not in extra:
                with base.open(info) as r, out.open(copy(info), "w") as w:
                    shutil.copyfileobj(r, w)
        for n, value in sorted(extra.items()):
            info = ZipInfo(n)
            info.compress_type = ZIP_STORED if isinstance(value, Path) else ZIP_DEFLATED
            with out.open(info, "w") as w:
                if isinstance(value, Path):
                    with value.open("rb") as r:
                        shutil.copyfileobj(r, w)
                else:
                    w.write(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache")
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    jars = {m: fetch(args.cache, m.file, m.name, m.sha256) for m in mods()}
    chris = fetch_chris(args.cache)
    with tempfile.TemporaryDirectory(dir=args.out) as tmp:
        files = []
        for kind, pin in BASE.items():
            out = Path(tmp) / f"Brasswater-{VERSION}-{kind}.zip"
            write_pack(kind, fetch(args.cache, *pin), out, jars, chris)
            files.append(out)
            if kind == "client":
                inventory = Path(tmp) / f"Brasswater-{VERSION}-client-modlist.html"
                with ZipFile(out) as client:
                    inventory.write_bytes(client.read("modlist.html"))
                files.append(inventory)
        for out in files:
            print(out.replace(args.out / out.name))


if __name__ == "__main__":
    main()
