# 实时散布与剩余缩圈时间（Realtime Dispersion & Aim Time Remaining）

**英文文档:** [README.md](README.md)

**GitHub 链接:** [github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining)

**WGMODS 链接:** [wgmods.net/7612/](https://wgmods.net/7612/)

## 简介

《坦克世界》客户端模组，在准星附近显示**实时火炮散布**与**剩余缩圈时间（秒）**。可通过 **Aslain Mod Menu** 或 **ModsSettingsAPI** 可选地提供游戏内设置；两者都不安装时 HUD 仍可独立工作。

![实时散布与剩余缩圈时间 2.0：薄荷绿色 Minimal 样式](assets/covers-2.0/04-minimal-mint.png)

---

## 使用方法

### 安装

将 **`release/caphhh.RealtimeDispersion&AimTimeRemaining-<版本>.wotmod`** 复制到游戏目录：

`WorldOfTanks/mods/<游戏版本号>/`

仅本模组的 `.wotmod` 为必需文件。发布 ZIP 另含 3 个由第三方独立维护的可选 `.wotmod` 文件：**GUIFlash**、**OpenWG Gameface** 和 **Aslain Mod Menu**。它们均为可选、需单独安装的组件，并非本模组的必需部分：只安装需要的文件即可，或从各自官方页面获取最新版。如果已安装整合包，请在解压前检查已有依赖——每个依赖只保留一份，已有较新版本时请保留新版，并移除同名旧版文件（例如旧版 `aslain.modmenu_*.wotmod`）。

### 从源码构建

使用与客户端一致的 **Python 2.7**。在 **`build.json` → `software.python`** 或环境变量 **`WOT_PYTHON27`** 中指定解释器；可选设置 **`game.version`** / **`WOT_VERSION`** 以配合 `--ingame`。

```powershell
python build.py --distribute
```

产物输出到 **`release/`**（`.wotmod`，以及 `--distribute` 时的发布 **`.zip`**）。使用 **`python build.py --ingame`** 可将模组与 `resources/out` 复制到已配置的游戏目录。

---

## 配置说明

Aslain 菜单中的五个外观预设按钮可同时更改样式、字号和文字颜色，并保留标签开关状态。Bracket 使用 26 号浅青色文字，不显示进度条。Ribbon 使用 24 号奶油白文字。五种样式的 DISP 和 AIM 标签都不加阴影和描边，数字仍按设置显示。

主 `.wotmod` 已内置适用于 WoT 2.4.2.2 的原生 Gameface HUD。安装前请移除本模组旧版本。战斗 HUD 无需单独安装 OpenWG 加载器。首帧加载期间或视图失败时，优先使用已安装的 GUIFlash，否则使用 `GUI.Text`，两者仅显示数字。客户端日志出现 `Renderer backend=Gameface` 表示新视图已完成首帧绘制。

下载源码后，用浏览器打开 [preview/index.html](preview/index.html) 可离线预览同一套 Canvas 绘制效果。预览使用示例数据，不修改游戏设置。指示条按 `1 / (1 + 剩余秒数)` 填充，秒数归零时填满，不代表已用时间百分比。

配置文件路径：**`mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`**

HUD 默认位于屏幕正中。战斗中按住 **Ctrl**，用鼠标左键拖动文字即可调整并保存位置。勾选 **锁定文字位置** 可同时锁定街机和狙击模式下各自的位置。

设置项、提示文字、模组列表描述和秒数单位跟随游戏语言，中文环境下秒数单位保持 `s`。支持简体中文、繁体中文、英语、俄语、乌克兰语、捷克语、法语、波兰语、德语和西班牙语，其他语言回退到英语。

如需在游戏内调整设置，请单独安装 [Aslain Mod Menu](https://github.com/Aslain/modmenu/releases) 与 OpenWG Gameface（均为可选组件；Aslain Mod Menu 是独立的第三方模组，不属于本模组），在车库打开 **Mod Menu**，选择 **Realtime Dispersion & Aim Time Remaining** 即可。发布 ZIP 不含旧版 **ModsSettingsAPI** 和 **Mods List**；如果你仅安装主 `.wotmod` 并配合整合包原有的旧菜单使用，模组仍会自动兼容回退。没有可用菜单时，可在退出游戏后编辑 `config.json`。

### 预览与预设

![五种 HUD 样式对比：上排为 Minimal、Classic、Bracket，下排为 Arc、Ribbon](assets/covers-2.0/hud-styles.png)

在 Aslain Mod Menu 2.1.22 中选择本模组，左侧可在深灰背景上预览主题、字号和颜色。关闭循环演示后可比较静态效果。右侧的文字、配色和布局设置会同步预览。状态配色开启时，归零与倒计时颜色优先于单独文字配色。关闭平滑过渡不会降低数字刷新频率。

在「预设与视角」页：

- 选中 1–3 号槽位，保存当前草稿或读取已保存外观。文件为配置目录下的 `profile-1.json` 至 `profile-3.json`。
- 导出会覆盖同目录的 `appearance.json`。分享这个文件，接收方将它放入自己的配置目录后点导入。只交换外观，不包含位置、锁定、调试和刷新频率。
- 设置独立狙击外观：先调好狙击外观，点「设为狙击」，再调街机外观并应用。点「读取」可把已保存的狙击外观放入编辑区；点「跟随街机」取消独立外观。两种视角的拖动位置始终独立。
- 「重置位置」将两种视角同时移回中心。**保存槽位、导出、设置或解除狙击外观、重置位置立即生效**。读取、导入、快捷预设和常规调色只更新草稿，点应用后保存，取消则放弃。

### 配置键

| 键 | 类型 | 说明 |
|----|------|------|
| `enabled` | bool | 通过设置面板内置总开关显示或隐藏 HUD。 |
| `disable_dragging` | bool | 锁定 HUD 位置，文字仍正常显示。默认为 `false`。 |
| `hud_style` | string | `Minimal`（默认）、`Classic`、`Arc`、`Bracket`、`Ribbon`。 |
| `minimal_labels` / `label_size` | bool / int | 五种样式共用「显示 DISP / AIM 标签」开关（默认 `true`）并独立设置标签字号（8–36 px，默认 `14`）。关闭后保留数值。 |
| `hud_layout` / `reverse_order` / `label_gap` | string / bool / number | `Auto`、`Vertical`、`Horizontal`；时间优先；标签间距（0–32 像素）。 |
| `font_family` / `font_weight` | string / int | `Sans`、`Condensed`、`Mono`；400、500、600 或 700。 |
| `split_time` | bool | 为时间文字独立使用 `time_size`、`time_color`、`time_weight`、`time_alpha`。 |
| `show_meters` / `show_seconds` | bool | 分别显示米、秒的单位。 |
| `outline_color` / `outline_width` / `outline_alpha` | string / number / number | 六位 RGB、描边宽度（0–8）、不透明度（0–1）。 |
| `animations` / `state_colors` | bool | 平滑过渡、按状态配色。`ready_color`、`moving_color`、`accent_color` 分别控制归零、倒计时和常规指示条颜色。 |
| `preview_demo` | bool | 在菜单中循环演示示例数值。 |
| `sniper_profile` / `slot` | object 或 null / int | 狙击外观快照或跟随街机；个人预设槽位（1–3）。 |
| `line_spacing` | float | 上下排列时的行间距，以屏幕高度的比例表示。 |
| `text_color_hex` | string | 六位 RGB 十六进制颜色，优先于 `color` 的 RGB 通道。 |
| `text_alpha` | float | HUD 不透明度，范围 0–1。 |
| `text_shadow` / `text_shadow_alpha` | bool / float | 阴影开关和不透明度，范围 0–1。 |
| `show_dispersion` | bool | 是否显示「当前散布/精度」一行。 |
| `show_aim_time` | bool | 是否显示「剩余缩圈时间」一行。 |
| `debug_aim_logging` | bool | 为 `true` 时在 **`python.log`** 中输出限频的 **`[AIM_DEBUG]`** 日志，用于版本更新后排查；默认关闭。 |
| `font_size` | float | 字号（与游戏内字体档位对应）。 |
| `font_name` | string | 仅 `GUI.Text` 回退使用，可选 `default_small.font`、`default_medium.font`、`default_large.font`。 |
| `decimal_dispersion` | int | 散布数值小数位数（0–6）。 |
| `decimal_aim_time` | int | 缩圈时间小数位数（0–4）。 |
| `color` | `[R,G,B,A]` | 文字颜色，RGBA 各 0–255。 |

## 更新记录

### 2.0.0

- 五种 Gameface HUD 主题，支持分视角外观、独立文字设置、描边、横纵排版、状态配色和可关闭的平滑过渡。拖动或更换分辨率时限制 HUD 显示范围。
- Aslain 菜单和离线预览共用战斗画布，支持循环演示。新增个人预设槽位、JSON 分享和重置位置。主模组仍可独立安装。

<details>
<summary>查看历史版本更新记录</summary>

### 2.0.0-alpha.2

- 在 Aslain Mod Menu 2.1.22 中切换样式、选定文字颜色或拖动字号滑杆时，预览图会同步变化。示例固定为 `0.327` 和 `1.24s`，只预览这三项外观设置。
- 点击外观预设可同时选择样式、字号和文字颜色。Minimal 为 24 号冰白，Classic 为 30 号暖黄，Arc 为 26 号薄荷绿。可继续微调，点击“应用”保存或取消并放弃更改。已有位置和精度不变。

### 2.0.0-alpha.1

- 新增可独立运行的 Gameface HUD、三种显示样式、游戏内样式选择及离线预览。保留已有位置和数字精度设置，隐藏战斗界面时同步隐藏 HUD。

### 1.3.0

- **发布 ZIP 提供可选的 Aslain Mod Menu 支持。** 发布 ZIP 包含 4 个独立的 `.wotmod` 文件：本模组，以及由第三方维护的可选组件 GUIFlash 0.6.7、OpenWG Gameface 1.2.2 与 **Aslain Mod Menu 2.1.22**。Aslain Mod Menu 是可选的独立安装项，并非必需——HUD 只需本模组的 `.wotmod` 即可运行。发布 ZIP 不含旧版 `izeberg.modssettingsapi` 和 `me.poliroid.modslistapi` 以避免重复菜单冗余，源码仍保留对旧菜单的自动回退兼容。
- **修复特殊机制车辆的剩余缩圈时间计算。** 移除容易失真的除法反推静止理想散布逻辑，改为直接按引擎公式从当前模式车辆描述符（`__getDetailedVehicleDescriptor()`）、`dispersionInfo[0]` 与 `DualAccuracy.getCurrentDualAccuracyFactor()` 计算静止最小散布。
- **修复双精度/火炮冷却车辆无法归零的问题。** 剩余缩圈时间仅使用主圈散布（`result[0]`），不再混入双精度第二圈散布（`result[2]`），在未冷却与冷却完成状态之间平滑过渡。
- **改进机炮、攻城模式及 WG/Lesta 客户端兼容性。** 正确处理攻城模式切换、机炮连射扩圈与动态瞄准加成，并优先使用 `updateTargetingInfo` 传入的 `aimingTime` 参数及自动识别 WG（`dispersionInfo[5]`）/ Lesta（`dispersionInfo[4]`）槽位布局。

### 1.2.2

- **中文环境下的秒数单位改用 `s`。** 简体中文和繁体中文客户端的剩余缩圈时间统一显示为 `0.31s`，与数字采用相同的字体比例，避免“秒”字宽度不同造成的视觉错位。其他语言继续使用各自的单位，例如俄语的 `сек`。

### 1.2.1

- **原生支持 Aslain Mod Menu。** 两套菜单同时安装时，请在 Aslain 面板调整 HUD 设置。面板提供作者、版本和项目链接。Aslain 不可用时，仍可使用原版 ModsSettingsAPI 和 Mods List。没有设置菜单也可以通过 `config.json` 使用 HUD。
- **为 WoT 2.4.2.1 更新可选依赖。** 发布 ZIP 包含独立第三方文件 GUIFlash 0.6.7、ModsSettingsAPI 1.7.1、Mods List 1.8.0 和 OpenWG Gameface 1.2.2。Aslain Mod Menu 为可选组件，需单独安装。
- **从 1.2.0 升级。** 请保留 `config.json`，切换菜单后街机和狙击模式下的 HUD 位置会继续沿用。移除主插件的旧版 `.wotmod`，各共享依赖只保留一份。

### 1.2.0

- **修复小地图操作误拖文字的问题。** 按住 **Ctrl** 点击小地图时，鼠标轻微移动曾可能改变 HUD 位置。现在只有从 HUD 文字区域按下左键才能开始拖动。从小地图拖过文字时，HUD 会留在原位。
- **新增「锁定文字位置」。** 用 **Ctrl + 鼠标左键** 分别调整街机和狙击模式下的文字位置，再在模组设置中勾选此项，即可同时锁定两套位置。锁定后数值照常刷新。此选项默认关闭，也可在配置文件中将 `disable_dragging` 设为 `true`。
- **界面支持 10 种语言。** 设置项、提示文字、模组列表描述和剩余时间的单位会跟随客户端语言。新增简体中文、繁体中文、俄语、乌克兰语、捷克语、法语、波兰语和西班牙语。其他语言使用英语。
- **简化模组开关。** 移除设置面板中重复的启用选项，统一使用 ModSettingsAPI 内置总开关。升级会保留原有的启用状态和两套 HUD 位置，无需重置配置。

感谢 [@AVPromo](https://github.com/AVPromo) 在 [PR #2](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining/pull/2) 中贡献七种语言的译文，并提出锁定 HUD 位置和精简模组开关的改进。

### 1.1.5

- 修复 WoT `2.4.0.0` 兼容性：客户端把 `AvatarInputHandler.handleMouseEvent(dx, dy, dz)` 改成了 `handleMouseEvent(event)`，导致本 mod 的钩子在转发调用前就抛出异常，进入战斗后鼠标无法控制车辆和镜头。
- 所有钩子改用 `*args`/`**kwargs` 转发客户端调用，今后签名再变只会影响 HUD，不会让客户端功能失效。
- 将目标游戏版本更新为 WoT `2.4.0.0`。

### 1.1.4

- 玩家坦克被摧毁或乘员失效时，立即隐藏并清理 HUD。
- 防止坦克已被击毁后，后续散布刷新回调再次重建 HUD。
- 将目标游戏版本更新为 WoT `2.2.1.1`。

### 1.1.3

- 面向 WoT `2.2.1.0` 重新用 Python 2.7 字节码构建，修复更新后客户端不再正确加载的问题。
- 不再依赖旧式物品组件包装器上的直接 `gun.get(...)` 读取 `shotDispersionAngle` / 缩圈时间，规避 `SoftException('Operation is not allowed')`。
- 在 `python.log` 中增加一次性渲染后端诊断日志，便于后续版本更新后快速排查。
- 将 **`gambiter.guiflash_0.6.3.wotmod`** 作为可选独立组件放入发布 zip，并在 WoT `2.2.1.0+` 上推荐 GUIFlash 渲染后端，以规避旧 `GUI.Text` 回退路径下战斗 HUD 不显示的问题。

### 1.1.2

- 修复在存在旧 ModSettings 数据时，战斗结束或退出游戏后 HUD 位置不保存的问题。
- 全新安装默认 HUD 位置为屏幕正中。
- 从 ModSettings 中移除位置相关选项；位置仅通过拖动调整。

### 1.1.1

- 已跳过。

### 1.1.0

- 模组显示名称改为 **Realtime Dispersion & Aim Time Remaining**。
- 战斗中支持 **Ctrl + 鼠标左键** 拖动 HUD。
- 增加文字颜色、透明度、阴影等显示选项。
- 通过清除默认标签阴影滤镜，修复 Gambiter 默认光晕问题。
- 归一化光标与备用起始路径，提升多客户端下拖动稳定性。
- 修正拖动 Y 轴方向与速度，使文字更精确跟随鼠标。
- 为 **街机**与**狙击**模式分别保存 HUD 偏移。
- 可选 **`debug_drag_logging`**（`[DRAG_DEBUG]`）便于在 `python.log` 中排查拖动问题。

</details>

---

## 依赖、致谢与参考

感谢以下项目的作者与维护者。

### 可选依赖

HUD 可独立运行。以下组件按需安装即可。

- **[GUIFlash](https://github.com/CH4MPi/GUIFlash)** — 原生 Gameface HUD 不可用时，回退到 GUIFlash 渲染文字。
- **[Aslain Mod Menu](https://github.com/Aslain/modmenu)** — 提供游戏内设置、HUD 实时预览和模组列表。
- **[OpenWG Gameface](https://gitlab.com/openwg/wot.gameface/)** — Aslain Mod Menu 所需的界面加载器。
- **[ModsSettingsAPI](https://github.com/izeberg/modssettingsapi)** — 旧版游戏内设置框架。
- **[Mods List](https://gitlab.com/wot-public-mods/mods-list)** — 通过旧版模组列表访问设置。

### 灵感与致谢

- **[NextGen Reticle](https://github.com/VagueDustin/wot-nextgen-reticle)**（作者：[VagueDustin](https://github.com/VagueDustin)）为本模组的 Gameface HUD 渲染方案和 Aslain Mod Menu 实时预览功能提供了灵感。
- **[true-server-reticle](https://github.com/Archie-osu/true-server-reticle)** — 实时散布与剩余缩圈时间的显示方式参考。

### 技术参考

- **[wot-src](https://github.com/izeberg/wot-src)** — 客户端反编译参考（EU 分支）。

## 许可证

本程序为自由软件：您可以在遵循 **GNU 通用公共许可证第 3 版（GPL-3.0）** 的前提下再发布和/或修改。完整条款见仓库根目录的 [`LICENSE`](LICENSE)。

**Copyright (C) 2026 Caphhh** <[caph42@gmail.com](mailto:caph42@gmail.com)>
