# <img src="assets/icon.svg" width="36" alt=""> Isaac Coop Patcher

**English** · [한국어](README.ko.md)

I built this patcher because a friend and I kept getting disconnected whenever we entered the **Silver Room in Greed Mode** with mods enabled. We wanted to keep playing together without turning off our mods.

Isaac Coop Patcher lets you use mods in online co-op on the Steam version of **The Binding of Isaac: Repentance+**. If you have Co-op Enhanced installed, it also changes how the mod identifies the Silver Room.

**Windows 10/11 x64** · [Releases](https://github.com/KUMAVINI/Isaac-Coop-Patcher/releases) · [Report an issue](https://github.com/KUMAVINI/Isaac-Coop-Patcher/issues)

<img src="assets/preview.png" width="650" alt="Isaac Coop showing the detected game path, patch status, and restore and patch buttons">

> [!IMPORTANT]
> Use this patcher in friends-only lobbies. Patching and restoring have been tested on temporary copies. We have yet to confirm whether the Silver Room change prevents disconnects in a live two-PC session.

## Getting started

Follow these steps on **both PCs**. The app uses Korean labels.

1. Back up your saves and close the game. Match your game builds, enabled mods, mod versions, and settings. In Co-op Enhanced, check the Silver Room and Treasure Room assignments. For the first test, set Silver Room to **Disabled** on both PCs.
2. Download **IsaacCoop-win64.exe** from [Releases](https://github.com/KUMAVINI/Isaac-Coop-Patcher/releases) and run it. The app searches your Steam libraries automatically. Use **찾아보기** (Browse) to select `isaac-ng.exe` if needed.
3. Click **전체 패치** (Apply patch). The patcher preserves an existing online mod patch and applies the Silver Room change if it finds Co-op Enhanced. It does not install or enable mods.
4. When both PCs show **적용 완료** (Applied), start a new run in a friends-only lobby. This status covers installed components only. Co-op Enhanced is optional.

## Why the Silver Room matters

At the moment of the disconnect, the log showed two extra items and two extra enemies on just one PC. That pointed to a possible difference in how the two PCs classified the room.

Co-op Enhanced uses the same room type for ordinary Treasure Rooms and Greed Mode’s Silver Room. Depending on Lua’s `pairs` iteration order, the generic Treasure Room rule can match first. The patch checks the mod’s own `SilverRoom` condition first. It keeps your item settings intact and also affects offline play.

### If you still get disconnected

- Compare the items on both PCs when you enter the Silver Room. Pick one up, leave, and re-enter.
- Try the next floor, Greedier Mode, and a regular Treasure Room in a normal run. If possible, swap hosts and repeat.
- Before restarting the game, save a copy of `Documents/My Games/Binding of Isaac Repentance+/log.txt` on each PC. In a public issue, share the relevant `Room`, `Desync detected`, and `Desyncd Entities` lines and your mod settings. Remove names, personal paths, and Steam IDs first.

## Compatibility and recovery

The unsigned Windows preview bundles Python, Qt, the icon, and the patching tool in one executable. It extracts components to a temporary folder at launch and uses Windows .NET Framework 4.x.

The patcher checks the file size, parts of the PE header, and the code around the patch site for the supported 9,581,064-byte game build. It only modifies a recognized version of `mods/coop_enhanced_3711103859/CoopEnhanced/CoopTreasure/main.lua`. Game or mod updates may require a new patcher build.

Click **백업 복원** (Restore backup) to restore files from the patcher's `.isaaccoop.orig` backups. Earlier changes made by other tools remain in place. The patcher writes files individually, so check the status and restore after a write error.

Restore before updating when possible. If a backup no longer matches the current installation, the patcher stops. Keep the old backup outside the game folder, verify the game files in Steam, and reinstall the affected Workshop mod if needed.

## Build and test

Use Python 3.13 and .NET Framework 4.x on Windows. The test requires a supported copy of Co-op Enhanced or a backup created by this patcher. Replace the example path with your game directory.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.\build.cmd
.venv\Scripts\python test.py "D:\SteamLibrary\steamapps\common\The Binding of Isaac Rebirth"
```

The release artifact is `release/IsaacCoop-win64.exe`. Tests use temporary copies of an already patched game and a fixture with the original online checks restored. A clean Steam installation and live multiplayer on separate PCs still need testing.

## Reference

[xADDBx/Isaac-Online-Modded](https://github.com/xADDBx/Isaac-Online-Modded) informed the online mod check. This unofficial project does not distribute game files, Workshop mods, or backups.

## License

[MIT License](LICENSE)
