# Create Filth: Brasswater

A private multiplayer expansion of Lupin's **Create Evolution 10.0.0 for Minecraft 1.21.1**. One town ties the additions together: a river port below a passenger railway, an airfield on the hill, and a glass-fronted machine hall open late.

**Release candidate: 0.1.0-rc4.** Adds the FTB multiplayer suite and a fourth Brasswater chapter, **Land Office**. New crews can share quests, claim the freight yard and set a station home. **Existing town? Read the claims upgrade procedure below before loading the world.**

## Play

1. **Client:** Import [the client ZIP](dist/Brasswater-0.1.0-rc4-client.zip) as a **new profile** in the CurseForge app. Do not unpack it into `mods`. The launcher resolves the manifest; the small ZIP is intentional. Use Java 21.
2. **Server:** Extract [the dedicated-server ZIP](dist/Brasswater-0.1.0-rc4-server.zip) into a new, empty directory. Use the included Evolution `HOW-TO-RUN.md` and the startup script for your OS. If you have read and agree to the [Minecraft EULA](https://aka.ms/MinecraftEULA), run `printf '%s\n' 'eula=true' > eula.txt` **inside that extracted server directory** (PowerShell: `Set-Content -Encoding ascii eula.txt 'eula=true'`). No acceptance, player data, or test world is packaged.
3. Use **the same RC on both sides**. Start a throwaway world, open the FTB quest book, and select **Brasswater Works → Harbor Line**. Build the first docking station. If you have friends with different interests, the flight and power chapters can be started independently.
4. To trial an existing **1.21.1** Evolution world, stop the old server and back up the entire instance. Prove you can restore it, then load a **copy** in staging. Some added resources need newly generated terrain. Do not open a 1.20.1 save with this pack or downgrade a world after saving it with the expansion.

If you already accepted the EULA in the project directory on Linux, this uses **your** acceptance and refuses to overwrite an existing server directory:

```sh
grep -qx 'eula=true' eula.txt &&
mkdir brasswater-rc4 &&
unzip -q dist/Brasswater-0.1.0-rc4-server.zip -d brasswater-rc4 &&
cp eula.txt brasswater-rc4/ &&
(cd brasswater-rc4 && bash start.sh)
```

These are local-use builds of a third-party pack. Do not rehost them or assume the upstream art, mods and quests can be redistributed. The source builder references publisher-hosted files rather than vendoring them.

## What's inside

Both downloads use the author's matching [client file 10035174](https://www.curseforge.com/minecraft/modpacks/create-evolution-renewed/files/10035174) and [server file 10035259](https://www.curseforge.com/minecraft/modpacks/create-evolution-renewed/files/10035259). The base is **NeoForge 21.1.267, Create 6.0.10, Sable 2.0.6, Aeronautics bundle 1.3.3**. The client keeps all 359 original manifest entries and all 24 original quest chapters. The server keeps the author's server selection, not the client-only mods.

The [complete client inventory](dist/Brasswater-0.1.0-rc4-client-modlist.html) lists 378 mod projects, 13 texture packs and 3 shaders. There are no other whole modpacks nested inside. Highlights inherited from Evolution include Aeronautics, Coasters Simulated, Steam 'n' Rails, Big Cannons, Central Kitchen, Immersive Engineering, Mekanism, Powah, The Bumblezone and The Undergarden. The shader choices are Complementary Reimagined, Complementary Unbound and MakeUp Ultra Fast; the client also carries Euphoria-patched Complementary variants.

| Branch | Included |
|---|---|
| Harbor Line | **Little Logistics**, Create Factory Logistics, Create Railways Navigator, Immersive Paintings, Create: Dreams n' Desires (2.3a beta), and the base pack's existing **Loconautics 0.1.4 beta** |
| Flight Works | Create: Upgraded Portable Engines, Create Simulated Additions, Create: Simulated Jet Engines, Create: Flight Control, Create Missiles |
| Light and Power | Integrated Dynamics, **Create Optical**, Create: Wizardry, Create Nuclear, Thaumaturge 1.1.1 |
| Required additions | Cyclops Core, Common Capabilities, DragonLib, Iron's Spells 'n Spellbooks, Iron's Lib, Lithostitched 1.8.1 (bundles Apollib) |

In addition to the FTB suite below, that's **15 new shared gameplay mods + 6 shared dependencies**, plus the private server-only mod. Loconautics and Curios were already present. Factory Logistics bundles Factory Abstractions; Create already provides Ponder for Little Logistics. Railways Navigator, Little Logistics, Factory Logistics, Dreams n' Desires and upstream Loconautics include beta builds. No base dependency was downgraded. [Create: Interactive](https://modrinth.com/mod/interactive) is **not included**: its official Forge/Fabric releases stop at 1.20.1. Keep the existing Sable/Aeronautics physics stack. Thaumaturge itself brings back golems; the separate Create: Thaumaturgy bridge is not required or included. CC: Tweaked, Exposure and The Factory Must Grow remain suggestions.

The quest book now has **28 chapters: 24 upstream + 4 Brasswater**. The latter contain **30 inventory objectives and five crew sign-offs**; no old quest ID or prerequisite changed. A checkmark means the crew actually did the field trip; the pack does not pretend an inventory item proves a barge docked or a plane flew. There's an original four-block-wide Immersive Paintings panorama, *Last Train over Brasswater*, for the station wall.

## FTB at the Land Office

| What the crew gets | Pinned FTB releases |
|---|---|
| Quest book, shared progress, foundations (unchanged) | Quests 2101.1.39, Teams 2101.1.12, Library 2101.1.40 |
| Land, homes, permissions, backup and integrations | Chunks 2101.1.24, Essentials 2101.1.10, Ranks 2101.1.5, Backups 3 21.1.5, XMod Compat 21.1.14 |
| Mining, sorting and building | Ultimine 2101.1.16, Filter System 21.1.5, Ez Crystals 21.1.1, Materials 21.1.4, Stuff & Things 21.1.19 |
| Station content and pack tools | Echoes 21.1.12, Unearthed 21.1.10, Pack Companion 21.1.23, Obsidian 21.1.1 |

**First evening, on a fresh world:** Form or join your crew in FTB Teams **before** claiming shared property. Stand in the yard and run `/ftbchunks claim`. Ask a non-op outside the team to try breaking a test block. Check containers separately before trusting valuables to it. Stand by the station door, `/sethome station`, then walk away and `/home station`; `/listhomes` lists your homes. Essentials defaults to one home per player. Use the FTB Chunks map for land ownership; if its key overlaps JourneyMap, rebind either in Controls. Operators can run `/ftbbackups3 start` and `/ftbbackups3 status`. Keep a separate offline, off-host copy of the whole server; an automatic world backup is not a substitute for one.

**Backups:** Evolution writes some saved data asynchronously. Even just after `save-all flush`, Backups 3 could encounter a temporary file as it was being renamed. The [backup hook](kubejs/server_scripts/brasswater_backup.js) waits up to 60 seconds for pending writes after Backups 3 pauses new saves. It does not exclude ship tickets, raid data or other world files. Check the backup completion message and restore a copy before relying on an archive.

**Land Office** has six optional quests. A water sluice turns gravel into clay for the brickworks. The River Archive has survival recipes for the Unearther, Echo Encoder and a mason's mud survey; the encoder **consumes the villager** to make its worker token. Platform Zero has an original dispatcher echo: craft the projector, collect the quest's stage reward, then visit the dispatcher for a station bell. Materials is installed, but its global **recipe, loot and worldgen replacement switches are off** to preserve Evolution's resources.

**Upgrading an existing OPAC/AeroClaims world:** There is **no claim or party conversion**. Do not extract RC4 over a live instance or give players access while deciding who owns land.

1. Stop the old instance; copy the **whole** instance including world, configs and backups. Restore that copy to private staging first. Copy your old `config/aeroclaims-server.toml` and `config/openpartiesandclaims-server.toml` along with the save **before booting it**. Keep the old AeroClaims providers for the transition so ship permissions and slot accounting do not change under existing owners.
2. RC4's **fresh-instance** AeroClaims defaults use `FTB_TEAMS` / `FTB_CHUNKS`. OPAC remains installed and enabled; the empty `ONLY` claimable-dimensions list blocks new normal OPAC claims, with existing claims **and existing forceloads** allowed to remain active. This does not reserve those plots on FTB's map. Two independent owners can otherwise claim the same coordinates.
3. Keep staging closed. If you need a legacy OPAC-only period, copy the generated `config/ftbchunks-world.snbt` to `<world>/serverconfig/ftbchunks-world.snbt` while stopped (edit instead of overwriting if already present). Under `claiming`, set `claim_dimension_whitelist: ["brasswater:migration_hold"]`. This is intentionally a nonexistent dimension: a nonempty allowlist admits only listed dimensions. An **empty** FTB allowlist does the opposite. Remove this hold only on closed staging when ready to reclaim.
4. Inventory existing plots, teams, ships and loaders. Working with each owner, claim the matching coordinates with the intended FTB team **before** releasing any OPAC plot. Verify edit and container access as owner, teammate and unrelated non-op; test moving contraptions and ship access separately. Change AeroClaims providers only after testing slot budgets and ships. If any of those checks fail, keep using the old instance; roll back the entire snapshot, not individual JARs.

**Why not every [official FTB catalog entry](https://www.feed-the-beast.com/mods)?** Newer Chunks 2101.1.25 and XMod Compat 21.1.15 require Library 2101.1.41; the chosen files keep the upstream .40 pin. Backups 2 would duplicate Backups 3. Team Bases takes over team creation and needs a lobby/base lifecycle, not just land protection. Ocean Mobs + Rift Helper and Mighty Ender Chicken Rehatched are **deferred, not declared incompatible**: the former has no default survival spawning or mob loot, and the latter is a StoneBlock boss encounter without a Brasswater arena. JEI Extras has no ExtendedAE/AdvancedAE here. Pause Menu API alone supplies no menu content; Promoter is server advertising. Bespoke companions for other modpacks (including **FTB Evolution**, which is not *Create Evolution*) are not general-purpose fixes. Fabric variants, legacy Utilities, Industrial Contraptions, Guides, Rickety Water Wheel, Power Pots, Banners, Little Helper and Ragnarok have no matching release for this stack.

## Chris Calling (server only)

The dedicated build bundles the [private v1.0.0 release](https://github.com/MeVsTheVoices/chris-calling/releases/tag/v1.0.0) in the server's `mods` directory. This is the parody chat mod, **not** the ATM10: To the Sky modpack. Players need no extra download. The server ships with `enabled=false` and `mirrorPlayerChat=false`; no keys or webhook URLs are included.

To opt in, explain the integration and obtain your players' agreement first: recent public chat can be sent to Google Gemini, and Chris's replies go to the configured Discord thread. Keep `mirrorPlayerChat=false` unless everyone agrees to mirror public player lines there too. Stop the server, supply `GEMINI_API_KEY`, `DISCORD_WEBHOOK_URL` and `DISCORD_THREAD_ID` **only in the server process environment**, set `enabled=true` in the extracted server's `config/chriscalling.properties`, and restart. Expect `Chris Calling enabled` in the console. To switch it off, set `enabled=false` and restart. Never post credentials or a configured server directory.

## Rebuild or expand

Python **3.11+**, Internet access on the first build, and a few GB of free disk. For Chris, use GitHub CLI (`gh`) authenticated with read access to its private release, or place the exact JAR from [the private release lock](chris.lock.json) in `.cache/`. The builder verifies its SHA-256 either way and fails rather than silently omitting it.

```sh
python3 build.py
python3 -m unittest -v
```

The builder checks SHA-256 on both base archives and **every added JAR**, including cached downloads. It writes both finished ZIPs and the full client project list to `dist/`. Two local RC4 builds produced byte-identical outputs. If a CDN download is unavailable, obtain the exact named file from the publisher and place it in `.cache/`; do not rename a newer version to match. `--cache` and `--out` change the directories; set `PACK_CACHE` and `PACK_DIST` to the same locations for the tests.

For the next addition: pick a 1.21.1 NeoForge file, inspect its actual dependency ranges and nested libraries, check the base manifest for duplicates, then add its CurseForge project ID, file ID, filename and SHA-256 to [the lock](pack.lock.csv). Add a real recipe output or a clearly labeled crew sign-off in [the quest sheet](quests.tsv). Keep existing quest keys and chapter names stable to preserve player progress. Increase the release version, rebuild both sides, and do the release gate below.

## Testing and promotion

- **Archive tests** ([Python unittest](https://docs.python.org/3/library/unittest.html)): `python3 -m unittest -v` checks the two real release archives, not toy manifests. It reads every ZIP member, compares upstream files and pins, checks the exact claim config changes on both sides, verifies shared JAR hashes and private-JAR isolation, checks quest graph edges, matches the dispatcher stage and looks up every item objective in shipped recipe outputs. **RC4: 5/5 passed.**
- **Parser and loader tests**: RC4 was unpacked into an isolated install of NeoForge 21.1.267. The pack's actual FTB Library parsed **44 quest SNBT files**; the installed Maven version matcher satisfied **140 declared addon dependency ranges** against the discovery log. To repeat after installing NeoForge and running discovery, use a JDK 21:

  ```sh
  python3 tests/validate_install.py /path/to/test-server /path/to/test-server/logs/debug.log --java /path/to/jdk-21/bin/java
  ```

  Discovery alone is **not** a server-start pass. Loader diagnostics include a missing access-transformer message for `pride` and attempts by mixins to inspect client-only classes, including Simulated Additions inventory screens.
- **RC4 claim, home and backup restore:** On a loopback dedicated server, the owner could edit a claimed yard; an unrelated non-op could neither edit nor unclaim it. `/home station` returned the owner after they moved away. We ran `save-all flush` immediately followed by `ftbbackups3 start protected-yard`. The ZIP passed CRC checks and included both teams, the claim, the home and nine final Sable ticket files, with no temporary saved-data files. With the old test world moved aside, the server booted from that ZIP alone. **Without re-claiming or setting a new home**, the owner/outsider checks and home trip passed again. The restored server also found all six Land Office recipes, the dispatcher echo and vanilla nine-ingot copper-block unpacking, then stopped cleanly.
- **Repeat that test:** In an isolated test instance only, set `level-name=brasswater-smoke` and copy [the test-only probe](tests/claim_probe.js) into `kubejs/server_scripts/` before starting. Run `brasswater_probe_create` in the console and wait for `BRASSWATER CREATE PASS`. Make the named backup as above, wait for the backup completion message, then `stop`. Move the test world aside, extract the backup into the test instance and restart. Run **only** `brasswater_probe_restore` and look for `BRASSWATER RESTORE PASS`. Both actors are headless server players on separate personal teams; this tests server policy and storage, not real client joins, container access, ship permissions or a legacy-town migration. RC4 still logged eight inherited recipe parse failures.
- **Dedicated-world smoke test:** Using an operator-accepted EULA on localhost, RC3 generated a world and logged that Chris was disabled. A plain `/summon` makes an uncommissioned golem that the mod deliberately discards; its normal placer commissions it. With that state set, the test confirmed a Greatwood Golem (`thaumaturge:golem`) and Dreams n' Desires black asphalt, flushed the save, stopped, restarted and found **both still present**. No client joined, no survival crafting or seal AI was tested, and no Gemini or Discord integration was enabled. Eight recipes from inherited mod namespaces (`create_things_and_misc`, `createdeco`, `create_mf`) were rejected at load; none belonged to Chris, Thaumaturge or Dreams n' Desires.
- **Framework research:** [NeoForge 1.21.1 GameTests](https://docs.neoforged.net/docs/1.21.1/misc/gametest/) are suited to tick-based block and contraption regressions. Use a structure fixture, `GameTestHelper.succeedWhen` with an observable end state and a bounded timeout. In a mod development workspace `runGameTestServer` returns the number of failed *required* tests. This is a distribution pack, not a Gradle mod workspace: **there is no GameTest pass being claimed here**. A GameTest also does not exercise a real client's Navigator UI, network handshake, or painting renderer.

**Before promoting this RC to the shared world:**

1. Start a clean dedicated world and wait for `Done`. Check the crash report, KubeJS logs and datapack load output for actual load failures. Run `list`. **Use a controlled restart for content changes**, not a live `/reload`: on the four-core test host a full reload reached the default 60-second tick watchdog while inherited NTGL scanned resources. The watchdog was not disabled to claim a pass.
2. Join with the matching client. Open an original Evolution chapter and all four Brasswater chapters. Complete the docking-station task, earn XP, and verify the next objectives unlock. Hang the 4×2 panorama and verify a second client sees it. Check the FTB claim border as owner and visitor, party quest sharing, station home, mason's output, and Platform Zero's stage reward and bell.
3. Run a loaded barge between two docks; send a test jar through a frogport. Check that the Navigator finds a journey between two scheduled train stations. Check an optical source and receptor across the aisle, then test a short flight on a disposable aircraft. Use the quest branches as the playtest itinerary, not just a list of JARs.
4. `save-all flush`, `stop`, restart, and rejoin. Verify quest progress, gallery art, schedules and the docked barge persisted. Profile the busiest area with the base pack's Spark before increasing chunk loading, view distance or simulation distance.
5. Only then repeat on a backup **copy** of the real world. Roll back by restoring the entire previous instance, not by removing mods from a world that already contains their blocks.
