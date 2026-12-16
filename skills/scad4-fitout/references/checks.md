# 只读核查工具

从本技能根目录运行，替换示例路径。推荐 Python 3.9+，第二个工具需 `ezdxf`，优先用已有 CAD MCP Python 环境。两者向标准输出写 UTF-8 JSON，不启动 CAD、不保存图纸。Windows PowerShell 读中文输出时可先设 `[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)`。若需归档，使用 UTF-8 存入本项目工作目录，勿覆盖源配置。

## 盘点实际配置

```powershell
python -X utf8 -B scripts/inspect_scad.py '.\项目配置\超绘配置11' --match 'SD_(YY|SDS|TDA|DDA|T3D|BDD|ML|TCL|CLB)$|墙体|空间|开关|窗'
```

路径取当前 YY 所选目录，不要单凭同名目录推断。`--match` 只筛选快捷键结果，省略则列全部；读 `function_count`、`matches`、`frames`、`dwg_files`、图层 ID 和属性、各图种层设置、填充库及说明占位符。`frames` 是清单，目录中额外 DWG 不一定在 YY 可选。若 `issues` 有值，检查缺件或版本差异；匹配为空不代表插件无此功能。配置存在也不证明当前实例已加载。

## 图签、视口和材料

用 AutoCAD 从工作副本导出一份完整含布局和属性的 DXF。审定清单为独立 UTF-8 JSON 数组，以字符串保存前导零，例如 `[{"id":"000","title":"封面"},{"id":"P-01","title":"一层布置图"}]`。按真实图纸增删，勿用程序刚提取的结果反证自身。ML 数据用界面保存的项目 JSON。

```powershell
python -X utf8 -B scripts/audit_set.py '项目副本.dxf' --sequence '审定清单.json' --ml '项目ML.json' --vp-layer '7-视口'
```

- 各选项可省。默认以纸空间直接插入块的 `Scad4_TK` 属性识别图签；其他框用 `--frame '块名' --id-tag '图号' --title-tag '图名'`。多种图框名或视口层重复传相应选项。布局按 TabOrder、同排图框按插入点 X 升序，Y 容差 `--tolerance 0.5`；竖排、多排、嵌套、不同插入基点需另核。
- 默认排除 ID 为 1 的布局总视口；有些导出把总视口和所有分图视口 ID 都写成 0。此时按核实后的专用视口层过滤，并逐一辨别 `review` 列出的其余对象，不能把 0 层全部认定为总视口。锁定检查不含实际比例、冻结层和画面。
- `mark_count` 是模型内直接插入且可识别的材料引出次数，未自动去除图例和重复区域。`marks_by_code` 需与 TCL 和样板原块对照。匿名、嵌套、外参、非标准属性另核；程序不判断材料名称等义、位置适用性、等级合规性或净量。
- 返回码 0 表示所检查项无硬错误，仍要逐项处理 `review`；1 表示 `errors` 或配置 `issues` 非空；2 表示参数、依赖或输入不符。仍需校核实际目录文字、原生块状态、打印成图及再生成结果，不能据返回码判定可施工。
