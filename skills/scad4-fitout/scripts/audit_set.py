"""Read a DXF export; never save the source drawing or modify ML data."""
import argparse
from collections import Counter
from itertools import zip_longest
import json
from pathlib import Path
import sys
import unicodedata


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def mat_key(code, number):
    code = unicodedata.normalize("NFKC", str(code or "")).strip().upper().rstrip("-")
    num = unicodedata.normalize("NFKC", str(number if number is not None else "")).strip()
    if not code or not num:
        return None
    return f"{code}-{int(num):02d}" if num.isdecimal() else f"{code}-{num.upper()}"


def check_ml(data, marks, errors, review):
    units = {}
    for group in data["materials"]:
        for row in group["materialUnits"]:
            key = mat_key(group.get("materialCode"), row.get("num"))
            if not key or not str(row.get("name") or "").strip():
                errors.append(f"ML 缺材料编号或名称: {key}")
                continue
            if key in units:
                errors.append(f"ML 重码: {key} ({units[key]} / {row['name']})")
            units[key] = row["name"]
            for field in ("position", "fireRating"):
                if str(row.get(field) or "").strip() in ("", "0"):
                    review.append(f"{key} {field} 未设或为 0，核对本机枚举与成图回填")
    if not units:
        errors.append("ML 中没有可识别的材料条目")
    for key in sorted(set(marks) - set(units)):
        errors.append(f"有标无表: {key}")
    for key in sorted(set(units) - set(marks)):
        review.append(f"表中材料未找到可识别的引出块: {key}")
    return units


def audit(doc, args):
    errors, review, sheets, tabs = [], [], [], []
    layouts = sorted((l for l in doc.layouts if not l.is_modelspace),
                     key=lambda l: l.dxf.taborder)
    for layout in layouts:
        frames, vps, ignored = [], [], []
        for obj in layout.query("INSERT"):
            if args.frame:
                if obj.dxf.name.casefold() not in args.frame:
                    continue
            elif not obj.has_attrib("Scad4_TK"):
                continue
            attrs = {a.dxf.tag.casefold(): a.dxf.text.strip() for a in obj.attribs}
            number = attrs.get(args.id_tag.casefold(), "")
            title = attrs.get(args.title_tag.casefold(), "")
            if not number or not title:
                errors.append(f"{layout.name} 图签缺图号或图名 @{obj.dxf.handle}")
            if not attrs.get("scad4_tk"):
                review.append(f"{layout.name} {number} 缺 Scad4_TK 数据")
            pt = obj.dxf.insert
            frames.append((pt.x, pt.y, {"id": number, "title": title}))
        frames.sort(key=lambda x: x[0])
        if not frames:
            review.append(f"{layout.name} 无可识别图框，核对空布局/块名与属性")
        elif max(y for x, y, s in frames) - min(y for x, y, s in frames) > args.tolerance:
            errors.append(f"{layout.name} 图框基点不在同一行，横排顺序不能确认")
        for a, b in zip(frames, frames[1:]):
            if abs(a[0] - b[0]) <= args.tolerance:
                errors.append(f"{layout.name} 图框基点 X 重叠: {a[2]} / {b[2]}")
        sheets.extend(s for x, y, s in frames)
        for vp in layout.query("VIEWPORT"):
            if vp.dxf.id == 1:  # paper-space overall viewport
                continue
            if args.vp_layer and vp.dxf.layer.casefold() not in args.vp_layer:
                ignored.append((vp.dxf.layer, vp.dxf.handle))
                continue
            vps.append(vp)
            if not vp.dxf.flags & 16384:
                errors.append(f"{layout.name} 视口未锁定 @{vp.dxf.handle}")
        if ignored:
            review.append(f"{layout.name} 需辨别总视口和过滤范围外视口: {ignored}")
        tabs.append({"layout": layout.name, "frames": len(frames), "viewports": len(vps),
                     "locked": sum(bool(v.dxf.flags & 16384) for v in vps)})

    if not sheets:
        errors.append("未读到图签，请核实图框属性或指定 --frame")
    if not any(t["viewports"] for t in tabs):
        review.append("未识别分图视口，核对视口图层")
    for number, n in Counter(s["id"].casefold() for s in sheets).items():
        if number and n > 1:
            errors.append(f"重复图号: {number} × {n}")
    if args.sequence:
        expected = read_json(args.sequence)
        if not isinstance(expected, list) or not expected:
            raise ValueError("审定清单应为非空数组")
        rows = [{"id": r["id"], "title": r["title"]} for r in expected]
        for i, (a, b) in enumerate(zip_longest(sheets, rows), 1):
            if a != b:
                errors.append(f"第 {i} 张图签与清单不符: 实际 {a} / 预期 {b}")
    else:
        review.append("未提供审定清单，未校验缺页、图名、顺序")

    marks = Counter()
    for obj in doc.modelspace().query("INSERT"):
        if not obj.dxf.name.upper().startswith(("SD_SINREC-", "SD_DOUREC-")):
            continue
        key = mat_key(obj.get_attrib_text("代码"), obj.get_attrib_text("编号"))
        if not key:
            review.append(f"引出块无完整材料编号 @{obj.dxf.handle}")
        else:
            marks[key] += 1
    units = None
    if args.ml:
        units = check_ml(read_json(args.ml), marks, errors, review)
    else:
        review.append("未提供 ML 文件，未比对材料表")
    return {"layouts": tabs, "sheet_count": len(sheets), "sheets": sheets,
            "mark_count": sum(marks.values()), "marks_by_code": dict(sorted(marks.items())),
            "ml_materials": units, "errors": errors, "review": review}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dxf", type=Path)
    p.add_argument("--sequence", type=Path, help="UTF-8 JSON, [{id, title}, ...]")
    p.add_argument("--ml", type=Path, help="UTF-8 JSON, ML 保存数据")
    p.add_argument("--frame", action="append", type=str.casefold, help="图框块名，可重复")
    p.add_argument("--vp-layer", action="append", type=str.casefold, help="视口层，可重复")
    p.add_argument("--id-tag", default="图号")
    p.add_argument("--title-tag", default="图名")
    p.add_argument("--tolerance", type=float, default=0.5, help="同排基点容差（纸空间单位）")
    args = p.parse_args()
    if args.tolerance < 0:
        p.error("容差不能为负数")
    try:
        import ezdxf
    except ImportError:
        p.error("请改用装有 ezdxf 的 Python 环境")
    try:
        report = audit(ezdxf.readfile(args.dxf), args)
    except (OSError, ValueError, AttributeError, KeyError, TypeError, ezdxf.DXFError) as exc:
        p.error(f"检查未完成，核对文件与版本: {exc}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
