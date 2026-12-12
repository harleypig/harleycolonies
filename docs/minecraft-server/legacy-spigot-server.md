# Legacy Spigot Server (2016–2017)

What was worth keeping from the retired `minecraft_server` repository. It
held the configuration for an earlier survival server, a plain Spigot
install run from May 2016 to February 2017. That repository is deleted; this
page is the only record of it.

It is kept for one reason: the plugin list is a record of the
quality-of-life features wanted on a server. Each entry is a candidate
feature for the current server, to be met by a NeoForge mod in the pack or
by a plugin under Arclight (see
[Server Architecture](server-architecture.md)). None of the plugin versions
or configs carry over, so none were kept.

## Plugins it ran

Versions are the ones installed when the server was retired.

### Quality of life

| Plugin | What it did | Version |
| --- | --- | --- |
| AutoTool | Switched the held item to the right tool for the block being broken | 1 |
| VeinMiner | Mined a whole ore vein from one block | 1.8.3 |
| TreeAssist | Felled a whole tree from one block and replanted the sapling | 5.9.10 |
| AutoSapling | Replanted saplings | 2 |
| FarmAssist | Replanted crops on harvest | 2.2 |
| AutomaticInventory | Sorted inventories and chests, refilled used-up stacks | 2.5.5 |
| FastCraftPlus | Faster crafting interface | 0.22.2 |
| KeepItems | Kept inventory on death | 1.3 |
| LightLevel | Showed block light levels | 1.0.0 |
| NightVision | Night vision on demand | 1 |
| MobHealth | Showed mob health | not recorded |
| InfiniteLava, UnlimitedLava | Made lava sources renewable | 1.0.0, 1.9.3 |
| RottenFleshToLeather, FurnacerLeather | Smelted rotten flesh into leather | 1 |
| LootChests | Loot chests | 1.82 |
| ArmorStandGUI | Interface for posing armor stands | 1.0.1 |

### Automation

| Plugin | What it did | Version |
| --- | --- | --- |
| Autocrafter | Automatic crafting | not recorded |
| TransportPipes | Item transport pipes | not recorded |
| VirtualFarms | Farms without the physical build | not recorded |
| RoboticCraft | Purpose not recorded | not recorded |

### Administration and map

| Plugin | What it did | Version |
| --- | --- | --- |
| Essentials, EssentialsProtect | Core commands (homes, warps, kits) and grief protection | 2.0.1-b339 |
| bPermissions | Permissions | 2.12 |
| bChatManager | Chat formatting | 3.1.2 |
| WorldEdit | In-game world editing | 6.1 |
| WorldGuard | Region protection | 6.1 |
| dynmap | Live web map | 2.3 |
| Dynmap-Essentials, Dynmap-WorldGuard, dynmap-mobs, dynmap-structures | Map layers for homes and warps, regions, mobs and structures | 0.91, 0.80, 1.3, 1.1.0 |
| ServerListPlus | Customized the server-list entry | 3.4.5 |
| Vault | Shared permissions and economy interface for other plugins | 1.5.6-b49 |
| ProtocolLib, CS-CoreLib | Libraries other plugins needed | 4.0.1, 1.5.4 |

### Purpose not recorded

AutoItem, Bookcase, CompassLocation, CompassModes, FlightEffects,
MorePlayerModels2, PluginDump, SystemDump.

## Rank ladder

Permissions ran on four ranks, each inheriting the one below it. New
players started as Stranger and were promoted along the ladder. The Nether
and the End mirrored the overworld's permissions.

| Rank | Chat prefix | What it added |
| --- | --- | --- |
| Stranger | `[Stranger]` | Help, the message of the day, automatic AFK and light levels. Crafting and farm helpers were explicitly denied. |
| Friend | `[Friend]` | The quality-of-life set: AutoTool, AutoItem, VeinMiner, TreeAssist, FarmAssist, FastCraftPlus, KeepItems, UnlimitedLava, a home and a bed home. |
| InnerCircle | `[InnerCircle]` | Flight, warps and setting them, night vision, kept experience on death, automatic crafters, kick and mute, the VeinMiner block list. |
| Owner | `[Owner]` | Permissions administration, `sudo`, `give`, unlimited homes, loot chest creation, RoboticCraft robots, exemption from kick and mute. |

The same ladder is a starting point for LuckPerms groups on the current
server.

## AutoTool design note

The repository carried a design note for an AutoTool plugin written to the
operator's own rules, which the published plugin did not follow. It was
never built. The rules:

- If the player is holding an enchanted item, change nothing.
- Put the cheapest suitable tool in the player's hand: a wood axe before a
  stone axe, a stone pickaxe before a diamond one on iron ore.
- If no suitable tool is in the inventory, cancel the break where possible,
  or else leave the hand empty.
- When a tool breaks, put the next cheapest one in the player's hand.

```text
when beginning to mine/break a block
  skip unless this is a block we handle
  skip if held item is enchanted
  get tooltypes based on block type

  loop through tooltypes
    loop through player inventory
      if current tooltype exists
        swap current tool with tool in inventory

  if correct tooltype not found
    either cancel mine/break attempt or leave hands empty

when tool breaks
  skip unless this is a tool we handle
  get broken tool type

  loop through player inventory
    if current tooltype exists
      swap current tool with tool in inventory

  if correct tooltype not found
    either cancel mine/break attempt or leave hands empty
```

## What was not kept

- **Plugin and server configuration** for Spigot as it was in 2016. None of
  it applies to a current server.
- **`mc_manage`**, a Perl tool that collected plugin metadata from BukGet
  and Spiget and was meant to download plugin updates. BukGet no longer
  exists, and the server image now downloads Spiget resources itself (see
  [itzg Docker Image](itzg-docker-image.md)).
- **`mc_spigot_server`**, a tmux wrapper with a systemd unit that started,
  stopped and rebuilt the server from BuildTools each night. Docker Compose
  replaces it.
- **`explore_by_tp`**, which pregenerated the world by teleporting a player
  across a grid. A chunk pregenerator replaces it.
- **Plugin triage scripts** (`test_mod`, `using_mod`, `notusing`,
  `notworking`) that moved a plugin jar between testing, in-use and
  rejected directories.
