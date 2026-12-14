# 超绘工装施工图 · scad4-fitout

面向 AutoCAD + 超绘 SCAD4 用户的中文 Codex Skill。用一套模型底图组织平面、立面和节点大样，按超绘原生流程生成标注、目录、施工说明和装饰材料表。适合办公室、展厅、门店、餐饮、酒店等室内装修工程，也可以只做某个阶段的校审。

## 安装

在 Codex 对话里发送：

```text
请用 $skill-installer 安装 https://github.com/gugao-bug/scad4-fitout/tree/main/skills/scad4-fitout
```

也可以从 [Releases](https://github.com/gugao-bug/scad4-fitout/releases) 下载 `scad4-fitout.zip`，将解压后的 `scad4-fitout` 文件夹放进个人技能目录。默认路径为 Windows 的 `%USERPROFILE%\.codex\skills\` 或 macOS / Linux 的 `~/.codex/skills/`。确认文件位于 `skills/scad4-fitout/SKILL.md`，然后新开一个 Codex 对话。

## 调用示例

```text
使用 $scad4-fitout，读取当前 CAD 中的店铺平面。另附的 DWG 只作制图样板。
先列出 YY 可选图框，核实标高和机电要求。选一个分区试跑 SDS，
验证源参数修改后能再生成。完成平面给我审核，先不做立面。
```

```text
使用 $scad4-fitout，校审已有图纸。按 TCL 统计材料，
核对 ML 项目数据、施工说明、应用位置、图签和视口。
先列问题，暂不改图。
```

## 包含的流程

|阶段|关键内容|
|---|---|
|[识别项目](skills/scad4-fitout/SKILL.md)|分清底图和样板，确认 YY 图框、图库、图层、项目条件与工作副本|
|[平面、立面与大样](skills/scad4-fitout/references/drawing.md)|SDS 生成与复测，TDA / DDA 标高和铺装，BDD 灯带，LMM / LCH 门窗，THH / TCC 天花节点|
|[编册与发布](skills/scad4-fitout/references/publishing.md)|目录 → 平面 → 立面 → 大样；ML 原生页面，TCL 材料复核，图签与 PDF 对照|
|[只读检查工具](skills/scad4-fitout/references/checks.md)|读取当前配置，检查 DXF 图签、视口锁定、图纸顺序与 ML 材料编号|

## 运行条件

实际绘图需要本机 AutoCAD、已加载的超绘 SCAD4、项目授权使用的图库与图框，以及可操作 CAD 的 MCP 或其他可用接口。仓库仅包含 Skill 和辅助脚本，不含软件、图库、图纸或商业插件。各版本命令、材料枚举、图层映射以本机配置为准。

配置盘点脚本只用 Python 标准库；DXF 检查另需 `ezdxf`，推荐 Python 3.9+。两者均为只读工具，可独立使用。检查结果无法替代原生再生成测试、打印审阅和专业设计复核。

本流程的尺寸偏好（如窗帘盒净宽、净高各 200 mm）是可调整的项目默认值。实际工程以现场条件、项目要求和适用规范为准。
