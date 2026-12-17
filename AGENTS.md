# Repository Guidelines

## Project Overview

World of Tanks 客户端 mod（GPL-3.0），在准星附近实时显示**当前火炮散布**与**剩余缩圈时间（秒）**，支持 Ctrl+左键拖动 HUD、街机/狙击独立偏移、外观配置，集成 ModSettingsAPI 与 ModsListAPI。

- 发布或部署前读取目标客户端 `version.xml`，将 `build.json` → `game.version` 及安装说明自动同步到实际客户端版本。客户端更新不改变插件版本。
- 运行时为游戏内嵌 **Python 2.7**；源码同时兼容 Python 3 以便离线测试。
- 全部逻辑在单个文件，无内部模块拆分。

## Architecture & Data Flow

```text
python/gui/mods/mod_caphhh_current_acc_and_aim_time.py   # 唯一源码，约 2050 行
├─ 可选 WoT API 导入（ImportError 降级）
├─ 数学辅助 _caphhh_*：散布 / 缩圈时间推导 + AIMING_RUNTIME 缓存
├─ 设置层：DEFAULT_SETTINGS / sanitize_settings / load_config / save_config
├─ 渲染层：CrosshairTextRenderer（GUIFlash 优先，GUI.Text 回退）+ RENDERER
├─ 交互层：_HudDragController（键盘/鼠标钩子驱动拖动）+ _HUD_DRAG
├─ 钩子层：hook_* + detour / install_hook / install_hooks
├─ 集成层：ModSettingsAPI 模板回调、ModsListAPI 注册
└─ 生命周期：init() / fini()，模块底部自动调用 init()
```

数据流：`getOwnVehicleShotDispersionAngle` 钩子先转发原调用，取 `result[0]*100` 为当前散布，结合 `result[1]/result[2]` 与 `AIMING_RUNTIME` 计算剩余时间（`aimingTime * ln(current/ideal)`，`current<=ideal` 为 0）；`updateTargetingInfo` 钩子缓存 `ideal_dispersion` 与 `aiming_time`；`update_display()` 按 `display_update_interval`（默认 0.033s）节流后调用渲染器。车辆死亡/乘员失效时立即清 HUD 并禁止重建。拖动由 `InputHandler.onKeyDown/onKeyUp`（Ctrl+左键命中判定）与 `AvatarInputHandler.handleMouseEvent` 钩子共同驱动，`end_drag()` 写回配置。

## Key Directories

| 路径 | 用途 |
|---|---|
| `python/gui/mods/` | 唯一源码文件 `mod_caphhh_current_acc_and_aim_time.py` |
| `tests/` | stdlib `unittest` 测试（2 文件，15 用例） |
| `resources/out/mods/configs/RealtimeDispersion&AimTimeRemaining/config.json` | 默认配置；`--ingame` 复制到游戏目录 |
| `resources/in/` | 可选内嵌资源（GUIFlash SWF），仅 `packaging.bundle_guiflash=true` 时打入 |
|`release/`|仅保留最新版本的 zip 与其中 4 个 `.wotmod`（本体 + 3 个第三方依赖，Git 跟踪）；旧版本 zip 与 `.wotmod` 归入 `release/archive/`|
| `scripts/` | PowerShell 发布脚本 |
| `tools/` | 本地工具（便携 Python 2.7、vendor 源码），被 `.gitignore` 忽略，不保证存在 |
| `build/`、`temp/` | 构建输出/临时目录，已忽略 |

## Development Commands

`build.py` 必须在仓库根目录运行。

```powershell
python build.py                 # 字节码构建（需 Python 2.7），产物在 release/
python build.py --distribute    # 额外生成发布 zip（4 个 wotmod）
python build.py --source        # 无 Python 2.7 时仅打包 .py
python build.py --ingame        # 部署到游戏目录（WOT_FOLDER / build.json game.folder）
python -m unittest discover -s tests -v   # 测试（Python 3）
.\scripts\publish-github-release.ps1      # 发布 GitHub Release（需 gh auth login）
```

- 产物命名：`.wotmod` = `release/<package_name 去 .wotmod>-<info.version>.wotmod`；zip = `release/<archive_name 去 .zip>-<info.version>.zip`。
- Python 2.7 解析顺序：`build.json → software.python` → `WOT_PYTHON27` → `C:\Python27\python.exe` → `tools/python27/python.exe`，并校验 `(2, 7)`。
- 发布脚本只上传 zip，并删除 Release 中残留的独立 `.wotmod` 资产。

## Code Conventions & Common Patterns

**Python 2.7 兼容（硬约束）**：源码禁用 f-string、类型注解、`pathlib`、`enum`；保留 `# -*- coding: utf-8 -*-`；`basestring`/`long` 用兼容层（`:405-412`）。`build.py` 与 `tests/` 面向 Python 3；`.pyc` 必须由 Python 2.7 编译，版本不匹配会导致客户端无法加载。

**钩子模式**：
- 包装器签名为 `hook(original, self, *args, **kwargs)`，**先用 `*args/**kwargs` 调用原函数**，mod 逻辑置于 `try/except Exception` 中并调用 `LOG_CURRENT_EXCEPTION()`，最后返回原结果。
- 用 `detour(original, hook)` + `install_hook()` 安装，标记 `_caphhh_wrapped` / `_caphhh_original` 防重复；`HOOKS_INSTALLED` 防重复安装。
- 兼容客户端签名差异：`handleMouseEvent`（<=2.3.1 `(dx,dy,dz)` vs >=2.4.0 `(event)`）由 `_caphhh_mouse_deltas` 处理；参数读取统一用 `_caphhh_positional(args, kwargs, index, name, default)`。
- 私有属性用 `getattr(avatar, '_PlayerAvatar__dispersionInfo', None)` 防御式读取；反编译元组先检查类型与长度再索引。

**错误处理与降级**：顶层 WoT 导入全部用 `try/except ImportError` 包裹并回退 `None`/空类；渲染器 GUIFlash 不可用时回退 `GUI.Text`，GUIFlash 标签须显式传 `shadow=None`（自定义阴影用 `<alias>_shadow` 标签）；配置读写失败只记日志不抛出；数值统一经 `sanitize_settings()` 转换、裁剪、迁移。

**日志**：统一 `log()` → `LOG_WARNING('[Realtime Dispersion & Aim Time Remaining] ...')`；调试日志 `_aiming_debug_log`（`[AIM_DEBUG]`，限频 1s）与 `_drag_debug_log`（`[DRAG_DEBUG]`，0.25s）。无 i18n，UI 文本硬编码英文。

**状态与可测试性**：全局状态为 `SETTINGS`、`SETTINGS_TEMPLATE`、`RENDERER`、`_HUD_DRAG`、`AIMING_RUNTIME`、`MOD_INITIALIZED`；测试直接替换模块属性注入依赖，新逻辑需保持可替换性，避免函数内硬编码单例。

**位置持久化**：`POSITION_SETTING_KEYS` 在 ModSettings 回调/加载路径经 `_without_position_settings()` 剔除，位置仅能由拖动修改；`end_drag()` 不调用 `apply_runtime_settings()`（会删标签且受节流影响），应重置节流并直接刷新渲染。街机/狙击偏移独立，由 `avatar.inputHandler.ctrlModeName` 判断，旧 `offset_x/offset_y` 保持为街机偏移镜像。

**配置约定**：路径 `mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`（相对客户端工作目录），JSON `indent=4, sort_keys=True`；旧路径 `currentAccAndAimTime`、`caphhh.current_acc_and_aim_time` 自动迁移。新增配置键需同步 `DEFAULT_SETTINGS`、`sanitize_settings()`、ModSettings 模板与 `resources/out/.../config.json`。

**版本同步点**（发版时人工同步）：`build.json → info.version`（唯一版本源）↔ 源码 `MOD_VERSION`；`info.id/name` ↔ `MOD_ID/MOD_NAME`；`README.md` / `README.zh-CN.md` Changelog；重新构建并提交 `release/` 产物。

## Important Files

| 文件 | 作用 |
|---|---|
| `python/gui/mods/mod_caphhh_current_acc_and_aim_time.py` | 全部逻辑：配置、数学、渲染、拖动、钩子、设置集成、`init/fini` |
| `build.py` | 构建：`.pyc` 编译、`meta.xml`、`.wotmod`/zip 打包、`--ingame` 部署 |
| `build.json` | 元数据、目标游戏版本、Python 路径、打包选项 |
| `tests/test_mods_list_registration.py` | ModsListAPI 注册参数、缺失 API 忽略、`init/fini` 幂等 |
| `tests/test_mod_position_persistence.py` | 偏移持久化、位置过滤、死亡清 HUD、鼠标/目标信息钩子签名转发 |
| `resources/out/.../config.json` | 默认配置模板 |
| `scripts/publish-github-release.ps1` | GitHub Release 创建/更新与资产清理 |
| `README.md` / `README.zh-CN.md` | 功能、安装、配置键、Changelog（双语同步） |
| `.cursor/skills/wot-mod-version-update/SKILL.md` | 本地升级/排障笔记（被忽略，部分路径已过时，勿照抄） |

关键符号（源码行号）：`AIMING_RUNTIME`（`:253`）、`MOD_ID/MOD_NAME/MOD_VERSION`（`:315-317`）、`DEFAULT_SETTINGS`（`:333`）、`sanitize_settings`（`:488`）、`detour`（`:655`）、`CrosshairTextRenderer`（`:675`）、`_HudDragController`（`:1098`）、`calculate_aim_time_remaining`（`:1432`）、`update_display`（`:1483`）、`hook_*`（`:1516-1693`）、`install_hooks`（`:2003`）、`init/fini`（`:2019-2048`）。

## Runtime/Tooling Preferences

- 构建机 Python 3 运行 `build.py`；**Python 2.7** 用于字节码编译。Windows，发布用 PowerShell + GitHub CLI `gh`。
- 无包管理器：`build.py` 与测试仅用 Python 标准库，不要引入第三方依赖。
- 游戏更新后：对照 `izeberg/wot-src` 确认被 hook 方法签名与私有字段索引；用 `debug_aim_logging=true` 的 `[AIM_DEBUG]` 日志排查 `python.log`，完成后关闭；更新 `build.json → game.version`、`meta.xml` 与源码常量一致。
- `.gitignore` 忽略 `tools/`、`build/`、`temp/`、`*.pyc`、`__pycache__/`、本地 SKILL 文件；`release/` 产物需提交。

## Testing & QA

- 框架：标准库 `unittest`，无 pytest/mock 依赖；运行 `python -m unittest discover -s tests -v`（Python 3，当前 15 用例）。单文件可 `python tests/test_mod_position_persistence.py`。
- 加载模式：`load_mod_module()` 用 `importlib.util.spec_from_file_location` 加载源码，并在**临时目录 chdir**（必要时重写 `CONFIG_RELATIVE_PATH`/`LEGACY_CONFIG_RELATIVE_PATHS`）后 `exec_module`，避免模块底部 `init()` 写真实配置；用 `addCleanup` 恢复 `sys.modules` 与目录。
- Mock：向 `sys.modules` 注入伪造 `gui`/`gui.modsListApi`（`ModuleType` + `__path__=[]`）；替换模块属性注入 `_FakeRenderer`、`_FakeBigWorld`、`_FakeAvatar`、`_FakeGun`、`_FakeModsSettingsApi`。
- 命名：`tests/test_<主题>.py`、类 `*Tests(unittest.TestCase)`、方法 `test_<行为>_<预期>`；断言具体结果，无跳过用例；文件末尾保留 `unittest.main()`。
- 改动钩子转发、配置清洗/持久化、死亡清理、设置集成或后端降级时，在对应测试文件补充行为级用例；UI 修改需在游戏内实测，不能只依赖单元测试。
