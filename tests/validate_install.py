"""Verify an installed RC using its NeoForge discovery log, FTB parser and Maven ranges."""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("server", type=Path, help="Extracted pack with NeoForge installed")
p.add_argument("log", type=Path, help="NeoForge logs/debug.log from that installation")
p.add_argument("--java", default="java", help="Java executable from a JDK 21")
args = p.parse_args()
server = args.server.resolve()
log = args.log.read_text(encoding="utf-8")
versions = {k: v for v, k in re.findall(r"(?m)^[ \t]*[^\n]*? (\S+) \(([a-z0-9_]+)\) *$", log)}
# The overview lists only the first mod in a multi-mod JAR.
for ids, values in re.findall(r"with \{([^}]+)\} mods - versions \{([^}]+)\}", log):
    versions.update(zip(ids.split(","), values.split(","), strict=True))
if versions.get("neoforge") != "21.1.267" or versions.get("minecraft") != "1.21.1":
    p.error("Expected a complete NeoForge 21.1.267 / Minecraft 1.21.1 mod discovery log")
constraints = []
with (ROOT / "pack.lock.csv").open() as f:
    for row in [*csv.DictReader(f), json.loads((ROOT / "chris.lock.json").read_text())]:
        with ZipFile(server / "mods" / row["name"]) as jar:
            data = tomllib.loads(jar.read("META-INF/neoforge.mods.toml").decode())
        for mod in data["mods"]:
            if mod["modId"] not in versions:
                raise ValueError(f"{row['name']} not discovered: {mod['modId']}")
        for owner, deps in data.get("dependencies", {}).items():
            for dep in deps:
                target = dep["modId"]
                kind = dep.get("type", "required" if dep.get("mandatory", True) else "optional")
                if target not in versions:
                    if kind == "required":
                        raise ValueError(f"{owner}: missing {target}")
                elif kind in ("required", "optional") and "versionRange" in dep:
                    constraints.append("\t".join((owner, target, dep["versionRange"], versions[target])))
cp = [*server.glob("mods/ftb-library*.jar"),
      *server.glob("libraries/net/neoforged/neoforge/*/*-server.jar"),
      *sorted((server / "libraries").rglob("*.jar"))]
subprocess.run([args.java, "--class-path", os.pathsep.join(map(str, cp)),
                ROOT / "tests/ReadQuests.java", server / "config/ftbquests/quests"],
               cwd=server, input="\n".join(constraints), text=True, check=True)
