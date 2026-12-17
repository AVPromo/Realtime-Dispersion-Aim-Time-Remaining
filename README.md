# Realtime Dispersion & Aim Time Remaining

**中文文档:** [README.zh-CN.md](README.zh-CN.md)

**WGMODS Link:** [wgmods.net/7612/](https://wgmods.net/7612/)

## Description

A World of Tanks client mod that shows **realtime gun dispersion** and **aim time remaining** (seconds) near the crosshair. Optional in-game settings are supported through **Aslain Mod Menu** or **ModsSettingsAPI**; the HUD works standalone without either.

![Realtime Dispersion & Aim Time Remaining 2.0 — Minimal HUD with mint accents](assets/covers-2.0/04-minimal-mint.png)

---

## Usage

### Install

Copy **`release/caphhh.RealtimeDispersion&AimTimeRemaining-<version>.wotmod`** into your game folder:

`WorldOfTanks/mods/<game_version>/`

Only this mod's `.wotmod` is required. The release ZIP also contains optional, separately maintained third-party `.wotmod` files: **GUIFlash**, **OpenWG Gameface**, and **Aslain Mod Menu**. These are optional separate installs, not required parts of this mod: install only the ones you need, or get their latest versions from their official pages. If you use a mod pack, check the installed dependencies before copying files from the ZIP—keep one copy of each dependency, retain any newer version, and remove older copies of the same `.wotmod` (such as older `aslain.modmenu_*.wotmod` files).

### Build from source

Use **Python 2.7** (same major version as the game’s embedded Python). Set **`build.json` → `software.python`** or **`WOT_PYTHON27`**; optionally set **`game.version`** / **`WOT_VERSION`** for `--ingame`.

```powershell
python build.py --distribute
```

Artifacts land in **`release/`** (`.wotmod` and, with `--distribute`, the release **`.zip`**). Use **`python build.py --ingame`** to copy the mod and `resources/out` into a configured game folder.

---

## Configuration

Aslain’s five preset buttons change style, size and color together while preserving label visibility. Bracket uses pale cyan at 26 with no progress bar. Ribbon uses cream at 24. In all five styles, shadows and outlines apply only to the numbers. DISP and AIM remain plain.

The main `.wotmod` includes a native Gameface HUD for WoT 2.4.2.2. Remove older copies of this mod before installing. The HUD requires no OpenWG loader. While the first frame loads or if the view fails, it uses GUIFlash when installed, otherwise `GUI.Text`. The legacy renderers show plain numbers. Check `Renderer backend=Gameface` in the client log to confirm the new view has drawn a frame.

Open [preview/index.html](preview/index.html) from a local checkout to try the same Canvas drawing code offline. Preview controls use sample data and never change game settings. The indicator fills as the displayed seconds approach zero (`1 / (1 + seconds)`), so it is a visual cue, not a percentage of elapsed time.

File path: **`mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`**

The HUD starts at the center of the screen. Hold **Ctrl** and drag the text with the left mouse button to save a new position. Turn on **Disable mouse dragging** to lock both arcade and sniper positions.

Settings, tooltips, the mod list description and the seconds suffix follow the game language. The HUD uses `s` for seconds in Chinese. Supported languages are English, Simplified Chinese, Traditional Chinese, Russian, Ukrainian, Czech, French, Polish, German and Spanish. Other languages use English.

To change settings in-game, install [Aslain Mod Menu](https://github.com/Aslain/modmenu/releases) and OpenWG Gameface separately (both optional; Aslain Mod Menu is a separate third-party mod, not part of this mod), open **Mod Menu** in the garage, and select **Realtime Dispersion & Aim Time Remaining**. Legacy **ModsSettingsAPI** and **Mods List** are not included in the release ZIP, but the mod still falls back to them automatically if you only install the main `.wotmod` alongside an existing mod pack. If no settings menu is available, edit `config.json` while the game is closed.

### Preview and profiles

![Five HUD styles: Minimal, Classic and Bracket above; Arc and Ribbon below](assets/covers-2.0/hud-styles.png)

In Aslain Mod Menu 2.1.22, preview the style, size and color on a dark gray background on the left. Disable the sample loop for a static comparison. Typography, colors and layout update the preview. State colors override individual text colors. Disabling smooth transitions does not slow down the numeric updates.

Under **Profiles**:

- Select slot 1–3 to store the current draft or recall a saved look. Files are `profile-1.json` through `profile-3.json` beside your configuration.
- Export overwrites `appearance.json` in the same folder. Share that file, place it in the recipient’s configuration folder and choose Import. Positions, dragging lock, diagnostics and refresh rate are not shared.
- Set up a separate sniper look by editing it first, clicking Capture, then editing the arcade look and applying it. Recall loads the sniper snapshot into the editor; Link makes sniper follow arcade again. Positions remain independent.
- Center both views to reset positions. **Store, Export, Capture, Link and Center act immediately.** Recall, Import, quick presets and ordinary edits change the draft until you Apply or Cancel.

### Configuration keys

| Key | Type | Description |
|-----|------|-------------|
| `enabled` | bool | The settings panel’s built-in switch shows or hides the HUD. |
| `disable_dragging` | bool | Lock the HUD position without hiding it. Defaults to `false`. |
| `hud_style` | string | `Minimal` (default), `Classic`, `Arc`, `Bracket`, `Ribbon`. |
| `minimal_labels` / `label_size` | bool / int | Show DISP and AIM in all five styles (default `true`) and set their font size (8–36 px, default `14`). Hiding labels keeps the values visible. |
| `hud_layout` / `reverse_order` / `label_gap` | string / bool / number | `Auto`, `Vertical` or `Horizontal`; time first; label gap (0–32 pixels). |
| `font_family` / `font_weight` | string / int | `Sans`, `Condensed` or `Mono`; 400, 500, 600 or 700. |
| `split_time` | bool | Use `time_size`, `time_color`, `time_weight` and `time_alpha` independently for the timer. |
| `show_meters` / `show_seconds` | bool | Show the respective units. |
| `outline_color` / `outline_width` / `outline_alpha` | string / number / number | Six RGB digits, width (0–8) and opacity (0–1). |
| `animations` / `state_colors` | bool | Smooth transitions and state coloring. `ready_color`, `moving_color` and `accent_color` control zero, countdown and normal indicator colors. |
| `preview_demo` | bool | Loop sample values in the menu preview. |
| `sniper_profile` / `slot` | object or null / int | A sniper snapshot or follow arcade; personal preset slot (1–3). |
| `line_spacing` | float | Vertical spacing as a fraction of screen height for stacked numbers. |
| `text_color_hex` | string | Six RGB hex digits, overrides the RGB channels in `color`. |
| `text_alpha` | float | HUD opacity from 0 to 1. |
| `text_shadow` / `text_shadow_alpha` | bool / float | Enable shadow and adjust its opacity from 0 to 1. |
| `show_dispersion` | bool | Show the line with current dispersion / accuracy value. |
| `show_aim_time` | bool | Show the line with remaining aim time (seconds). |
| `debug_aim_logging` | bool | When `true`, writes throttled **`[AIM_DEBUG]`** lines to **`python.log`** for troubleshooting after game updates. Default `false`. |
| `font_size` | float | Text size (see in-game font presets). |
| `font_name` | string | `GUI.Text` fallback only: `default_small.font`, `default_medium.font`, `default_large.font`. |
| `decimal_dispersion` | int | Decimal places for dispersion (0–6). |
| `decimal_aim_time` | int | Decimal places for aim time (0–4). |
| `color` | `[R,G,B,A]` | Text color, each channel 0–255. |

## Changelog

### 2.0.0

- Five Gameface HUD themes with separate camera looks, independent readouts, outlines, layout, state colors and optional transitions. The HUD stays on screen when dragged or resized.
- The Aslain panel and offline preview use the battle Canvas with a sample loop. Store profiles, share JSON and reset positions. The main mod still runs standalone.

<details>
<summary>Previous releases</summary>

### 2.0.0-alpha.2

- In Aslain Mod Menu 2.1.22, the preview updates when you change the style, pick a text color or move the font size slider. It shows those three settings using fixed samples `0.327` and `1.24s`.
- Pick a preset for style, size and color together. Minimal uses ice white at 24, Classic uses amber at 30 and Arc uses mint at 26. Fine-tune the result, then Apply to save or Cancel to discard. Positions and decimal precision are preserved.

### 2.0.0-alpha.1

- Added a standalone Gameface HUD with three styles, in-game style selection and an offline preview. Existing positions and numeric precision are preserved. Hiding the battle interface also hides the HUD.

### 1.3.0

- **Optional Aslain Mod Menu support in the release ZIP.** The distribution ZIP includes four separate `.wotmod` files: this mod and the optional third-party GUIFlash 0.6.7, OpenWG Gameface 1.2.2, and **Aslain Mod Menu 2.1.22**. Aslain Mod Menu is an optional separate install and is not required—only this mod's `.wotmod` is needed for the HUD. Legacy `izeberg.modssettingsapi` and `me.poliroid.modslistapi` are not included in the ZIP to avoid duplicate menus, while runtime fallback support remains intact for mod packs that still use them.
- **Fixed remaining aim time calculation for special vehicle mechanics.** Removed the fragile reverse-division ideal dispersion estimate and now calculate stationary ideal dispersion directly from the active vehicle descriptor (`__getDetailedVehicleDescriptor()`), `dispersionInfo[0]`, and `DualAccuracy.getCurrentDualAccuracyFactor()`.
- **Fixed gun-cooling / dual-accuracy vehicles getting stuck above `0.0s`.** Remaining aim time now uses the primary reticle dispersion (`result[0]`) instead of mixing in the outer dual-accuracy angle (`result[2]`), and transitions smoothly between uncooled and cooled states.
- **Improved accuracy for autocannons, siege-mode vehicles, and WG/Lesta clients.** Siege-mode state changes, autocannon burst dispersion, dynamic aiming boosters, and both WG (`dispersionInfo[5]`) and Lesta (`dispersionInfo[4]`) aiming-time layouts are now handled accurately by prioritizing the `updateTargetingInfo` `aimingTime` argument.

### 1.2.2

- **Use `s` for seconds in Chinese.** Simplified and Traditional Chinese clients now display remaining aim time as `0.31s`, keeping the unit aligned with the digits. Other languages retain their own units, such as `сек` in Russian.

### 1.2.1

- **Native Aslain Mod Menu support.** When both menus are installed, use Aslain’s panel to change the HUD settings. It shows the mod author, version and project link. If Aslain is unavailable, the original ModsSettingsAPI and Mods List integration remains available. The HUD still works with `config.json` alone.
- **Updated optional dependencies for WoT 2.4.2.1.** The release ZIP includes separate third-party files GUIFlash 0.6.7, ModsSettingsAPI 1.7.1, Mods List 1.8.0 and OpenWG Gameface 1.2.2. Aslain Mod Menu is optional and installed separately.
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
- Include **`gambiter.guiflash_0.6.3.wotmod`** in the release zip as an optional separate install and recommend the GUIFlash backend on WoT `2.2.1.0+`, where the legacy `GUI.Text` fallback can fail to show the in-battle HUD.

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

</details>

---

## Dependencies, acknowledgments & references

Thanks to the authors and maintainers of the following projects.

### Optional Dependencies

The HUD runs standalone. Install these components only if you need their features.

- **[GUIFlash](https://github.com/CH4MPi/GUIFlash)** — fallback text renderer if the native Gameface HUD is unavailable.
- **[Aslain Mod Menu](https://github.com/Aslain/modmenu)** — in-game settings, live HUD preview and mod list.
- **[OpenWG Gameface](https://gitlab.com/openwg/wot.gameface/)** — UI loader required by Aslain Mod Menu.
- **[ModsSettingsAPI](https://github.com/izeberg/modssettingsapi)** — legacy in-game settings framework.
- **[Mods List](https://gitlab.com/wot-public-mods/mods-list)** — access to settings through the legacy mod list.

### Inspiration & Acknowledgments

- **[NextGen Reticle](https://github.com/VagueDustin/wot-nextgen-reticle)** by [VagueDustin](https://github.com/VagueDustin) inspired our Gameface HUD rendering and live preview in Aslain Mod Menu.
- **[true-server-reticle](https://github.com/Archie-osu/true-server-reticle)** — a reference for how to display live dispersion and remaining aim time.

### Technical References

- **[wot-src](https://github.com/izeberg/wot-src)** — decompiled client reference (EU branch).

## License

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License v3.0** as published by the Free Software Foundation. See the [`LICENSE`](LICENSE) file.

**Copyright (C) 2026 Caphhh** <[caph42@gmail.com](mailto:caph42@gmail.com)>
