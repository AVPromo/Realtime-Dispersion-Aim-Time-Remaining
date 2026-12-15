# Realtime Dispersion & Aim Time Remaining

**中文文档:** [README.zh-CN.md](README.zh-CN.md)

**WGMODS Link:** [wgmods.net/7612/](https://wgmods.net/7612/)

## Description

A World of Tanks client mod that shows **realtime gun dispersion** and **aim time remaining** (seconds) near the crosshair. Supports **Aslain Mod Menu** and **ModsSettingsAPI**.

![Dispersion and remaining aim time shown next to the crosshair in battle](assets/cover_v2.png)

---

## Usage

### Install

Copy **`release/caphhh.RealtimeDispersion&AimTimeRemaining-<version>.wotmod`** into your game folder:

`WorldOfTanks/mods/<game_version>/`

If you use a mod pack, check the installed dependencies before copying files from the ZIP. Keep one copy of each dependency and retain any newer version. `poliroid.modslistapi` and `me.poliroid.modslistapi` can be the same mod under different filenames.

### Build from source

Use **Python 2.7** (same major version as the game’s embedded Python). Set **`build.json` → `software.python`** or **`WOT_PYTHON27`**; optionally set **`game.version`** / **`WOT_VERSION`** for `--ingame`.

```powershell
python build.py --distribute
```

Artifacts land in **`release/`** (`.wotmod` and, with `--distribute`, the release **`.zip`**). Use **`python build.py --ingame`** to copy the mod and `resources/out` into a configured game folder.

---

## Configuration

File path: **`mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`**

The HUD starts at the center of the screen. Hold **Ctrl** and drag the text with the left mouse button to save a new position. Turn on **Disable mouse dragging** to lock both arcade and sniper positions.

Settings, tooltips, the mod list description and the seconds suffix follow the game language. The HUD uses `s` for seconds in Chinese. Supported languages are English, Simplified Chinese, Traditional Chinese, Russian, Ukrainian, Czech, French, Polish, German and Spanish. Other languages use English.

If you have [Aslain Mod Menu](https://github.com/Aslain/modmenu/releases), open **Mod Menu** in the garage and select **Realtime Dispersion & Aim Time Remaining**. The mod uses this panel even when ModsSettingsAPI is also installed. Aslain is optional and requires OpenWG Gameface 1.1.6 or later. The ZIP includes Gameface and the original ModsSettingsAPI. If neither menu is available, edit `config.json` while the game is closed.

![The mod's ModSettingsAPI panel with all available options](assets/interface%201.png)

| Key | Type | Description |
|-----|------|-------------|
| `enabled` | bool | The settings panel’s built-in switch shows or hides the HUD. |
| `disable_dragging` | bool | Lock the HUD position without hiding it. Defaults to `false`. |
| `show_dispersion` | bool | Show the line with current dispersion / accuracy value. |
| `show_aim_time` | bool | Show the line with remaining aim time (seconds). |
| `debug_aim_logging` | bool | When `true`, writes throttled **`[AIM_DEBUG]`** lines to **`python.log`** for troubleshooting after game updates. Default `false`. |
| `font_size` | float | Text size (see in-game font presets). |
| `font_name` | string | One of: `default_small.font`, `default_medium.font`, `default_large.font`. |
| `decimal_dispersion` | int | Decimal places for dispersion (0–6). |
| `decimal_aim_time` | int | Decimal places for aim time (0–4). |
| `color` | `[R,G,B,A]` | Text color, each channel 0–255. |

## Changelog

### 1.3.0

- **Fixed remaining aim time calculation for special vehicle mechanics.** Removed the fragile reverse-division ideal dispersion estimate and now calculate stationary ideal dispersion directly from the active vehicle descriptor (`__getDetailedVehicleDescriptor()`), `dispersionInfo[0]`, and `DualAccuracy.getCurrentDualAccuracyFactor()`.
- **Fixed gun-cooling / dual-accuracy vehicles getting stuck above `0.0s`.** Remaining aim time now uses the primary reticle dispersion (`result[0]`) instead of mixing in the outer dual-accuracy angle (`result[2]`), and transitions smoothly between uncooled and cooled states.
- **Improved accuracy for autocannons, siege-mode vehicles, and WG/Lesta clients.** Siege-mode state changes, autocannon burst dispersion, dynamic aiming boosters, and both WG (`dispersionInfo[5]`) and Lesta (`dispersionInfo[4]`) aiming-time layouts are now handled accurately by prioritizing the `updateTargetingInfo` `aimingTime` argument.

### 1.2.2

- **Use `s` for seconds in Chinese.** Simplified and Traditional Chinese clients now display remaining aim time as `0.31s`, keeping the unit aligned with the digits. Other languages retain their own units, such as `сек` in Russian.

### 1.2.1

- **Native Aslain Mod Menu support.** When both menus are installed, use Aslain’s panel to change the HUD settings. It shows the mod author, version and project link. If Aslain is unavailable, the original ModsSettingsAPI and Mods List integration remains available. The HUD still works with `config.json` alone.
- **Updated the bundle for WoT 2.4.2.1.** Includes GUIFlash 0.6.7, ModsSettingsAPI 1.7.1, Mods List 1.8.0 and OpenWG Gameface 1.2.2. Aslain Mod Menu is optional and distributed separately.
- **Upgrading from 1.2.0.** Keep your `config.json`. Switching menus preserves the arcade and sniper HUD positions. Remove the older main `.wotmod` and keep only one copy of each shared dependency.

### 1.2.0

- **Fixed accidental HUD movement when using the minimap.** A slight mouse movement during a **Ctrl + click** on the minimap could shift the HUD. A drag now starts only when you press the left mouse button over the HUD text. Dragging from the minimap across the text leaves it in place.
- **Added a HUD position lock.** Use **Ctrl + left drag** to position the text separately in arcade and sniper modes, then select **Disable mouse dragging** in the mod settings to lock both positions. The values keep updating while locked. The lock is off by default. You can also enable it by setting `disable_dragging` to `true` in the configuration file.
- **The interface now supports 10 languages.** Settings, tooltips, the mod list description and the seconds suffix follow the game client’s language. This release adds Simplified Chinese, Traditional Chinese, Russian, Ukrainian, Czech, French, Polish, German and Spanish. Other languages use English.
- **Simplified the on/off controls.** Use the built-in ModSettingsAPI switch to show or hide the HUD. The duplicate checkbox is gone. Upgrading preserves your previous on/off setting and both HUD positions without a configuration reset.

Thank you to [@AVPromo](https://github.com/AVPromo) for contributing seven translations and proposing the HUD position lock and the single on/off switch in [PR #2](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining/pull/2).

### 1.1.5

- Fix WoT `2.4.0.0` compatibility: the client changed `AvatarInputHandler.handleMouseEvent(dx, dy, dz)` into `handleMouseEvent(event)`, which made the mod's hook raise before forwarding the call and left the mouse unable to steer the vehicle or camera in battle.
- Forward every hooked client call with `*args`/`**kwargs` so a future signature change degrades the HUD instead of breaking the client.
- Update the target game version to WoT `2.4.0.0`.

### 1.1.4

- Hide and tear down the HUD immediately when the player's vehicle is destroyed or crew is deactivated.
- Prevent later dispersion refresh callbacks from recreating the HUD while the player vehicle is dead.
- Update the target game version to WoT `2.2.1.1`.

### 1.1.3

- Fix WoT `2.2.1.0` compatibility by rebuilding the package as Python 2.7 bytecode for the new game version.
- Avoid `SoftException('Operation is not allowed')` from legacy item component wrappers by no longer depending on direct `gun.get(...)` access for `shotDispersionAngle` / aiming time reads.
- Add one-time renderer backend diagnostics to `python.log` to speed up post-update troubleshooting.
- Bundle **`gambiter.guiflash_0.6.3.wotmod`** in the release zip and recommend the GUIFlash backend on WoT `2.2.1.0+`, where the legacy `GUI.Text` fallback can fail to show the in-battle HUD.

### 1.1.2

- Fix HUD position not persisting after battle/game exit when old ModSettings data exists.
- Set the default HUD position for fresh installs to the screen center.
- Remove position options from ModSettings; HUD position is now drag-only.

### 1.1.1

- Skipped.

### 1.1.0

- Rename mod display name to **Realtime Dispersion & Aim Time Remaining**.
- Add HUD drag support during battle with **Ctrl + Left Mouse**.
- Add visual options: text color, alpha, and shadow toggle.
- Fix Gambiter default halo issue by clearing default label shadow filter.
- Improve drag reliability across clients with normalized-cursor handling and fallback start path.
- Fix drag Y-axis direction and drag speed matching (text now follows mouse movement precisely).
- Add independent HUD offsets for **Arcade** and **Sniper** modes.
- Add optional **`debug_drag_logging`** (`[DRAG_DEBUG]`) for troubleshooting in `python.log`.

---

## Dependencies, acknowledgments & reference

Thanks to the authors and maintainers of these projects:

- **[GUIFlash](https://github.com/CH4MPi/GUIFlash)** — renders the HUD text in battle
- **[ModsSettingsAPI](https://github.com/izeberg/modssettingsapi)** — in-game settings framework for WoT mods
- **[Mods List](https://gitlab.com/wot-public-mods/mods-list)** — ModsList API hub for the public mod stack
- **[OpenWG Gameface](https://gitlab.com/openwg/wot.gameface/)** — Gameface UI layer for Mods List
- **[true-server-reticle](https://github.com/Archie-osu/true-server-reticle)** — live dispersion and aim-time behavior
- **[wot-src](https://github.com/izeberg/wot-src)** — decompiled client reference (EU branch)

## License

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License v3.0** as published by the Free Software Foundation. See the [`LICENSE`](LICENSE) file.

**Copyright (C) 2026 Walaxy** \<wlx0414@foxmail.com\>
