"""Integration tests against the built release and the two real upstream archives."""

import csv
import hashlib
import io
import json
import os
import re
import struct
import tomllib
import unittest
from pathlib import Path
from zipfile import ZipFile

import build


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cache = Path(os.environ.get("PACK_CACHE", build.ROOT / ".cache"))
        out = Path(os.environ.get("PACK_DIST", build.ROOT / "dist"))
        cls.base = {}
        cls.pack = {}
        for side, (_, name, sha) in build.BASE.items():
            cls.base[side] = cls.enterClassContext(ZipFile(build.check_hash(cache / name, sha)))
            cls.pack[side] = cls.enterClassContext(ZipFile(out / f"Brasswater-{build.VERSION}-{side}.zip"))

    def test_upstream_content_preserved_and_no_duplicate_paths(self):
        for side, z in self.pack.items():
            with self.subTest(side=side):
                prefix = "overrides/" if side == "client" else ""
                changed = {"manifest.json", prefix + build.QUESTS + "lang/en_us.snbt",
                           prefix + build.QUESTS + "chapter_groups.snbt",
                           prefix + "config/aeroclaims-server.toml",
                           prefix + "config/openpartiesandclaims-server.toml"}
                if side == "client":
                    changed.add("modlist.html")
                self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                self.assertIsNone(z.testzip())
                for info in self.base[side].infolist():
                    actual = z.getinfo(info.filename)
                    if info.filename not in changed:
                        self.assertEqual((actual.CRC, actual.file_size), (info.CRC, info.file_size), info.filename)
                self.assertNotIn("eula.txt", z.namelist())
                self.assertNotIn("world/level.dat", z.namelist())

    def test_new_claims_use_ftb_without_disabling_existing_opac_claims(self):
        for side, z in self.pack.items():
            prefix = "overrides/" if side == "client" else ""
            for cfg in ("aeroclaims", "openpartiesandclaims"):
                name = f"{prefix}config/{cfg}-server.toml"
                before = tomllib.loads(self.base[side].read(name).decode())
                actual = tomllib.loads(z.read(name).decode())
                if cfg == "aeroclaims":
                    before["general"].update(partyProvider="FTB_TEAMS", claimProvider="FTB_CHUNKS")
                else:
                    before["serverConfig"]["claims"].update(
                        claimableDimensionsListType="ONLY", allowExistingForceloadsInUnclaimableDimensions=True)
                    claims = actual["serverConfig"]["claims"]
                    self.assertTrue(claims["enabled"] and claims["allowExistingClaimsInUnclaimableDimensions"])
                    self.assertEqual(claims["claimableDimensionsList"], [])
                self.assertEqual(actual, before)

    def test_pins_and_server_client_parity(self):
        before = json.loads(self.base["client"].read("manifest.json"))
        after = json.loads(self.pack["client"].read("manifest.json"))
        self.assertEqual(after["minecraft"], before["minecraft"])
        self.assertEqual(after["files"][:len(before["files"])], before["files"])
        pins = {f["projectID"]: f["fileID"] for f in after["files"]}
        self.assertEqual(len(pins), len(after["files"]))
        self.assertEqual(pins[1793084], 9821427)  # Keep the existing Loconautics beta.
        self.assertEqual(after["files"][len(before["files"]):], [
            {"projectID": int(m.project), "fileID": int(m.file), "required": True} for m in build.mods()])
        server = self.pack["server"]
        server_manifest = json.loads(server.read("manifest.json"))
        for m in build.mods():
            name = "mods/" + m.name
            self.assertIn(name, server_manifest["files"])
            with server.open(name) as f:
                self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), m.sha256)
        chris = json.loads((build.ROOT / "chris.lock.json").read_text())
        self.assertEqual({n for n in server.namelist() if n.startswith("mods/")}
                         - set(self.base["server"].namelist()),
                         {"mods/" + m.name for m in build.mods()} | {"mods/" + chris["name"]})

    def test_chris_is_private_server_only_and_opt_in(self):
        pin = json.loads((build.ROOT / "chris.lock.json").read_text())
        jar = "mods/" + pin["name"]
        cfg = "config/chriscalling.properties"
        client, server = self.pack["client"], self.pack["server"]
        server_files = json.loads(server.read("manifest.json"))["files"]
        for path in (jar, cfg):
            self.assertIn(path, server_files)
            self.assertNotIn("overrides/" + path, client.namelist())
        self.assertNotIn(b"chris-calling", client.read("modlist.html"))
        self.assertEqual(hashlib.sha256(server.read(jar)).hexdigest(), pin["sha256"])
        settings = {line for line in server.read(cfg).decode().splitlines() if not line.startswith("#")}
        self.assertEqual(settings, {"enabled=false", "mirrorPlayerChat=false"})

    def test_playable_quest_graph_and_art_on_both_sides(self):
        client, server = self.pack["client"], self.pack["server"]
        with (build.ROOT / "quests.tsv").open() as f:
            expected = list(csv.DictReader(f, delimiter="\t"))
        found, item_tasks, all_ids = {}, set(), set()
        for path in server.namelist():
            if "brasswater" not in path:
                continue
            self.assertEqual(server.read(path), client.read("overrides/" + path))
            if path.endswith(".snbt"):
                ch = json.loads(server.read(path))
                for q in ch["quests"]:
                    for uid in (q["id"], q["tasks"][0]["id"], q["rewards"][0]["id"]):
                        self.assertNotIn(uid, all_ids)
                        all_ids.add(uid)
                    found[q["id"]] = q["dependencies"]
                    task = q["tasks"][0]
                    if task["type"] == "item":
                        item_tasks.add(task["item"]["id"])
                    else:
                        self.assertEqual(task["type"], "checkmark")
        self.assertEqual(len(found), len(expected))
        for row in expected:
            self.assertEqual(found[build.uid("quest/" + row["key"])], [
                build.uid("quest/" + key) for key in row["depends"].split(",") if key])
        for rel in ("lang/en_us.snbt", "chapter_groups.snbt"):
            path = build.QUESTS + rel
            doc = server.read(path)
            self.assertEqual(doc, client.read("overrides/" + path))
            old = self.base["server"].read(path)
            for line in old.splitlines():
                if re.search(rb"[A-F0-9]{16}", line):
                    self.assertIn(line, doc)
            if rel.startswith("lang"):
                for row in expected:
                    self.assertIn(f'quest.{build.uid("quest/" + row["key"])}.title: {json.dumps(row["title"])}'.encode(), doc)

        outputs = set()
        for path in server.namelist():
            if path.startswith("kubejs/data/brasswater/recipe/") and path.endswith(".json"):
                result = json.loads(server.read(path)).get("result", {})
                if "id" in result:
                    outputs.add(result["id"])
        for name in [m.name for m in build.mods()] + ["loconautics-0.1.4BETA.jar"]:
            with ZipFile(io.BytesIO(server.read("mods/" + name))) as jar:
                for path in jar.namelist():
                    if path.startswith("data/") and "/recipe/" in path and path.endswith(".json"):
                        recipe = json.loads(jar.read(path))
                        for item in [recipe.get("result"), *recipe.get("results", [])]:
                            if isinstance(item, dict) and "id" in item:
                                outputs.add(item["id"])
        self.assertFalse(item_tasks - outputs, f"Targets without crafting output: {item_tasks - outputs}")
        echo = json.loads(server.read("kubejs/data/brasswater/echo_definitions/dispatcher.json"))
        chapter = json.loads(server.read(build.QUESTS + "chapters/brasswater_land_office.snbt"))
        stage_rewards = {r["stage"] for q in chapter["quests"] for r in q["rewards"] if r["type"] == "gamestage"}
        self.assertEqual(stage_rewards, {s["required_stage"] for s in echo["stages"]})
        for recipe in ("dispatch_projector", "retune_projector"):
            result = json.loads(server.read(f"kubejs/data/brasswater/recipe/{recipe}.json"))["result"]
            self.assertEqual(result["components"]["minecraft:block_entity_data"]["echo_id"], echo["id"])
        art = "kubejs/data/immersive_paintings/paintings/brasswater_last_train"
        meta = json.loads(server.read(art + ".json"))
        self.assertEqual(struct.unpack(">II", server.read(art + ".png")[16:24]),
                         (meta["resolution"] * meta["width"], meta["resolution"] * meta["height"]))


if __name__ == "__main__":
    unittest.main()
