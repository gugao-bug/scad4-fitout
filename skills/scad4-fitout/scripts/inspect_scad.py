"""Read a SCAD4 configuration directory without opening or changing AutoCAD."""
import argparse
import json
import re
import sys
from pathlib import Path


def read_text(path):
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16"), "utf-16"
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            pass
    raise ValueError(f"无法识别编码: {path.name}")


def inspect(root, pattern):
    report = {"directory": str(root.resolve()), "issues": []}
    issues = report["issues"]

    def load(filename, kind=list):
        try:
            data = json.loads(read_text(root / filename)[0])
            if not isinstance(data, kind) or not data:
                raise ValueError("内容为空或格式不符")
            return data
        except (ValueError, OSError) as exc:
            issues.append(f"{filename}: {exc}")
            return kind()

    commands = []
    for group in load("Shortcut.sck"):
        for cmd in group.get("Functions", []):
            commands.append({"group": group.get("Name"), **{
                k: cmd.get(k) for k in ("Name", "Shortcut", "SystemShortcutKey")}})
    report["function_count"] = len(commands)
    if not commands:
        issues.append("未读到任何功能")
    report["matches"] = [c for c in commands if pattern.search(
        " ".join(str(v or "") for v in c.values()))]
    layers = load("Layers.txt")
    report["layers"] = [{k: layer.get(k) for k in (
        "ID", "Name", "Color", "LineType", "Print")} for layer in layers]
    report["papers"] = [{k: p.get(k) for k in (
        "PaperName", "Algorithm", "IsSelected", "InLayers", "ExLayers")}
        for p in load("Paper.ScadConfig")]
    hatch = load("Hatch.ScadConfig", dict)
    report["hatches"] = [{"group": g.get("Name"), "patterns": [
        i.get("HatchName") for i in g.get("Hatchs", [])]}
        for g in hatch.get("Groups", [])]
    try:
        names = read_text(root / "frameList.txt")[0].splitlines()
        report["frames"] = [n.strip() for n in names if n.strip()]
        report["dwg_files"] = [f.name for f in sorted(root.glob("*.dwg"))]
        if not report["frames"]:
            issues.append("图框清单为空")
    except (OSError, ValueError) as exc:
        issues.append(str(exc))
    try:
        text, encoding = read_text(root / "施工设计说明.txt")
        report["notes"] = {"encoding": encoding, "lines": len(text.splitlines()),
                           "fields": sorted(set(re.findall(r"#[^#\r\n]+#", text)))}
    except (OSError, ValueError) as exc:
        issues.append(str(exc))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--match", default=".", help="按功能组、名称或命令筛选（正则）")
    args = parser.parse_args()
    if not args.config.is_dir():
        parser.error("请选择 YY 当前配置目录")
    try:
        result = inspect(args.config, re.compile(args.match, re.I))
    except (AttributeError, TypeError, re.error) as exc:
        parser.error(f"配置格式或筛选条件异常: {exc}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
