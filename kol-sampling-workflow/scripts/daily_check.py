# -*- coding: utf-8 -*-
"""达人寄样 Excel 跟踪表每日检查。

读取标准模板「寄样跟踪表」页，输出物流待查、评论待查、DDL 违约提醒与 Markdown 小结。
默认只读，不修改原文件；传入 --write-status 时另存为新版本文件，不覆盖。

用法：
    python daily_check.py "寄样跟踪表_v1.xlsx"
    python daily_check.py "寄样跟踪表_v1.xlsx" --market "示例市场" --ddl-days 7
    python daily_check.py "寄样跟踪表_v1.xlsx" --write-status
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("需要安装 openpyxl：pip install openpyxl")

SHEET = "寄样跟踪表"
COL = {
    "达人昵称": "达人昵称",
    "国家/市场": "国家/市场",
    "邀请时间": "邀请时间",
    "寄样时间": "寄样时间",
    "寄样编号": "寄样编号",
    "到货时间": "到货时间",
    "物流状态": "物流状态",
    "是否评论": "是否评论",
    "拍摄/挂车时间": "拍摄/挂车时间",
    "DDL状态": "DDL状态",
    "备注": "备注",
}


def parse_date(value):
    """兼容 datetime、date 与 YYYY-MM-DD 字符串；无法解析返回 None。"""
    if value is None or value == "":
        return None
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    m = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", str(value).strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def load_rows(path, sheet=SHEET):
    wb = openpyxl.load_workbook(path, data_only=True)
    if sheet not in wb.sheetnames:
        sys.exit(f"未找到工作表「{sheet}」，请确认使用标准模板")
    ws = wb[sheet]
    headers = [str(c.value).strip() if c.value is not None else "" for c in ws[1]]
    idx = {h: i for i, h in enumerate(headers) if h}
    missing = [h for h in COL.values() if h not in idx]
    if missing:
        sys.exit(f"模板缺少必要列：{', '.join(missing)}")
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not any(v is not None and str(v).strip() for v in r):
            continue
        rows.append({h: r[idx[h]] if idx[h] < len(r) else None for h in idx})
    return wb, headers, idx, rows


def field(row, key):
    return row.get(COL[key])


def next_version(path):
    stem, suffix = path.stem, path.suffix
    m = re.search(r"_v(\d+)$", stem)
    if m:
        base, ver = stem[: m.start()], int(m.group(1)) + 1
    else:
        base, ver = stem, 2
    return path.with_name(f"{base}_v{ver}{suffix}")


def main():
    ap = argparse.ArgumentParser(description="达人寄样 Excel 跟踪表每日检查")
    ap.add_argument("excel", help="Excel 跟踪表路径")
    ap.add_argument("--sheet", default=SHEET, help=f"数据工作表名，默认「{SHEET}」")
    ap.add_argument("--market", default="", help="仅统计指定国家/市场，留空则统计全部")
    ap.add_argument("--ddl-days", type=int, default=7, help="到货后未拍摄的违约天数，默认 7")
    ap.add_argument("--start-date", default="", help="DDL 规则生效起始日 YYYY-MM-DD，留空则不限制")
    ap.add_argument("--write-status", action="store_true", help="将 DDL 状态另存为新版本文件（不覆盖原文件）")
    args = ap.parse_args()

    path = Path(args.excel)
    if not path.exists():
        sys.exit(f"文件不存在：{path}")
    wb, headers, idx, rows = load_rows(path, args.sheet)
    today = datetime.date.today()
    start = parse_date(args.start_date)

    scope = [r for r in rows if field(r, "寄样编号")]
    if args.market:
        scope = [r for r in scope if args.market in str(field(r, "国家/市场") or "")]

    logistics = [r for r in scope if not parse_date(field(r, "到货时间"))]
    reviews = [r for r in scope if str(field(r, "是否评论") or "").strip() not in ("是", "否")]
    overdue = []
    ddl_updates = {}
    for r in scope:
        ship = parse_date(field(r, "寄样时间"))
        arr = parse_date(field(r, "到货时间"))
        shot = field(r, "拍摄/挂车时间")
        name = str(field(r, "达人昵称") or "未命名")
        oid = str(field(r, "寄样编号"))
        status = "不适用"
        if not shot and arr:
            if start and (not ship or ship < start):
                status = "不适用"
            else:
                deadline = arr + datetime.timedelta(days=args.ddl_days)
                if deadline < today:
                    status = "违约"
                    overdue.append((name, oid, arr, deadline))
                elif deadline <= today + datetime.timedelta(days=2):
                    status = "即将到期"
                else:
                    status = "正常"
        elif shot:
            status = "不适用"
        elif arr is None:
            status = "不适用"
        ddl_updates[name + "|" + oid] = status

    lines = [
        f"## 达人寄样每日跟进 · {today.isoformat()}",
        "",
        f"**范围**：{args.market or '全部市场'} 已寄样记录（共 {len(scope)} 条）",
        "",
        "### 物流跟进（到货时间为空）",
    ]
    if logistics:
        for r in logistics:
            lines.append(
                f"- {field(r, '达人昵称')}｜{field(r, '寄样编号')}｜"
                f"{field(r, '物流状态') or '待查询'}｜请核对后台订单状态"
            )
    else:
        lines.append("- 无需要跟进的未到货订单")

    lines += ["", "### 评论跟进（是否评论为空或待查询）"]
    if reviews:
        for r in reviews:
            lines.append(f"- {field(r, '达人昵称')}｜{field(r, '寄样编号')}｜请核对评价管理")
    else:
        lines.append("- 无需要跟进的未评论订单")

    lines += ["", f"### 违约提醒（到货满 {args.ddl_days} 天仍无拍摄时间）"]
    if overdue:
        for name, oid, arr, deadline in overdue:
            lines.append(f"- {name}｜{oid}｜到货 {arr.isoformat()}｜{deadline.isoformat()} 到期")
    else:
        lines.append("- 无违约记录")

    lines += [
        "",
        "### 汇总",
        f"物流待查 {len(logistics)} 条｜评论待查 {len(reviews)} 条｜违约 {len(overdue)} 条",
        "",
        "> 本小结仅输出待办，不自动修改业务字段；请人工核对后再回填表格。",
    ]
    print("\n".join(lines))

    if args.write_status:
        ws = wb[args.sheet]
        col_ddl = idx["DDL状态"] + 1
        for row_no, r in enumerate(ws.iter_rows(min_row=2), start=2):
            name = str(r[idx["达人昵称"]].value or "未命名") if idx["达人昵称"] < len(r) else "未命名"
            oid = str(r[idx["寄样编号"]].value or "") if idx["寄样编号"] < len(r) else ""
            if oid:
                r[col_ddl - 1].value = ddl_updates.get(name + "|" + oid, "不适用")
        out = next_version(path)
        wb.save(out)
        print(f"\nDDL 状态已另存为新版本：{out}（原文件未覆盖）")


if __name__ == "__main__":
    main()
