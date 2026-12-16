# 超绘室内施工图 · scad4-fitout

面向 AutoCAD + 超绘 SCAD4 用户的中文 Codex Skill。用一套模型底图组织平面、立面和节点大样，按超绘原生流程生成标注。目录布局中，施工设计说明、图例说明、装饰材料表由超绘 ML 自动生成，构造做法表单独自制，封面、图纸目录、标注符号说明等其他前置页可自行编制。适合住宅、办公室、展厅、门店、餐饮、酒店等室内装修工程，也可以只做某个阶段的校审。

## 安装

在 Codex 对话里发送：

```text
请用 $skill-installer 安装 https://github.com/gugao-bug/scad4-fitout/tree/main/skills/scad4-fitout
```

也可以从 [Releases](https://github.com/gugao-bug/scad4-fitout/releases) 下载 `scad4-fitout.zip`，将解压后的 `scad4-fitout` 文件夹放进个人技能目录。默认路径为 Windows 的 `%USERPROFILE%\.codex\skills\` 或 macOS / Linux 的 `~/.codex/skills/`。确认文件位于 `skills/scad4-fitout/SKILL.md`，然后新开一个 Codex 对话。

## 调用示例

```text
使用 $scad4-fitout，深化当前 CAD 中的住宅平面。另附的 DWG 只作制图样板。
开图先问我选哪个 YY 图框。向导只取制图顺序，图层沿用本项目标准。
先核原始底图、方案和拆建，再查固定家具和活动家具，定天花、布灯、逐室铺地。
地铺完成后先问我用 SU 建模还是用超绘 T3D 快捷键同步模型。
按选定路线建框架、试墙面材料，联网核实工艺，回 CAD 画完成面图。
再做灯具控制和委托范围内的水电点位。平面完成后给我审核，先不做立面。
```

```text
使用 $scad4-fitout，校审已有图纸。按 TCL 统计材料，
核对 ML 项目数据、施工说明、应用位置、图签和视口。
先列问题，暂不改图。
```

## 包含的流程

|阶段|关键内容|
|---|---|
|[开图](skills/scad4-fitout/SKILL.md)|第一问确认本项目 YY 图框。核对底图、样板、图库、图层与工作副本|
|[制图向导 01–10](skills/scad4-fitout/references/drawing.md)|原始墙体结构 → 原始门、窗、栏杆 → 其他原始构件 → 原始图成图 → 平面方案结构 → 固定家具布置 → 活动家具布置 → 天花造型 → 灯具布置 → 地面铺装。只取步骤顺序，使用项目自己的图层|
|[建模与完成面](skills/scad4-fitout/references/wall-finishes.md)|先询问选用 SU（SketchUp MCP）还是超绘 T3D（同步模型）。按选定路线建模、逐墙选材，联网核实工艺和厚度，回 CAD 绘制并标注完成面|
|[制图向导 11–12](skills/scad4-fitout/references/drawing.md)|灯具控制 → 水电点位。按委托范围落实，核对回路、安装高度及完成面定位|
|[平面生成与排版](skills/scad4-fitout/references/drawing.md)|按实际拆建和委托范围选图，完成全部布置后用 SDS 生成，逐张校核机电拉线、尺寸和统计，再用 PB 排版|
|[立面与大样](skills/scad4-fitout/references/elevation-depth.md)|LL 起底架，每画一面就用 TCC、THH 等完成该面的天花、梁位与收口，核准后再换面。全部通过后 LPB 排版，最后画独立大样并用 DPB 排版|
|[编册与发布](skills/scad4-fitout/references/publishing.md)|目录 → 平面 → 立面 → 大样；按页整合 ML 原生内容和自制内容，TCL 材料复核，逐页核对图签|
|[只读检查工具](skills/scad4-fitout/references/checks.md)|读取当前配置，检查 DXF 图签、视口锁定、图纸顺序与 ML 材料编号|

## 运行条件

实际绘图需要本机 AutoCAD、已加载的超绘 SCAD4、项目授权使用的图库与图框，以及可操作 CAD 的 MCP 或其他可用接口。仓库仅包含 Skill 和辅助脚本，不含软件、图库、图纸或商业插件。各版本命令、材料枚举、图层映射以本机配置为准。

选 SU 时需要可连接的 SketchUp MCP；选 T3D 时使用当前超绘的「同步模型」命令和对应三维方案，无需连接 SU。核实墙面施工工艺需要联网查阅技术资料。

配置盘点脚本只用 Python 标准库；DXF 检查另需 `ezdxf`，推荐 Python 3.9+。两者均为只读工具，可独立使用。检查结果无法替代原生再生成测试、打印审阅和专业设计复核。

窗帘盒默认完成面净宽、净高各 200 mm，板厚另计。灯具和天花的设计定位尺寸按 10 mm 的整数倍控制，现场实测尺寸保留原值。实际工程以现场条件、项目要求和适用规范为准。
