#!/usr/bin/env python3
"""
週報自動產生腳本
用法：python generate_report.py [資料檔路徑]
     python generate_report.py data/2026-W25.csv
     python generate_report.py          ← 自動抓 data/ 資料夾裡最新的 CSV
"""

import csv
import sys
import os
import glob
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
TEMPLATE_PATH = SCRIPT_DIR / "templates" / "report_template.html"
DATA_DIR = SCRIPT_DIR / "data"
OUTPUT_DIR = SCRIPT_DIR / "output"


def find_latest_csv():
    files = sorted(glob.glob(str(DATA_DIR / "*.csv")))
    if not files:
        print("❌ 找不到任何 CSV 資料檔，請在 data/ 資料夾放入本週數據。")
        sys.exit(1)
    return files[-1]


def load_csv(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({k.strip(): v.strip() for k, v in row.items()})
    return rows


def safe_float(val):
    try:
        return float(val.replace(",", ""))
    except Exception:
        return None


def calc_change(current, previous):
    if current is None or previous is None or previous == 0:
        return None, "same"
    diff = current - previous
    pct = diff / abs(previous) * 100
    if diff > 0:
        return pct, "up"
    elif diff < 0:
        return pct, "down"
    return 0, "same"


def build_cards(rows):
    icons = {"人": "👤", "筆": "📝", "元": "💰", "件": "📋", "小時": "⏱️", "%": "📈"}
    cards_html = ""
    for row in rows:
        label = row.get("指標", "")
        val = row.get("本週數值", "")
        prev = row.get("上週數值", "")
        target = row.get("目標值", "")
        unit = row.get("單位", "")

        cur_f = safe_float(val)
        prev_f = safe_float(prev)
        tgt_f = safe_float(target)

        pct, direction = calc_change(cur_f, prev_f)

        # 判斷達標（客訴/回應時間等越低越好的指標，若數值<目標為達標）
        low_is_good = any(k in label for k in ["客訴", "時間", "退款", "錯誤"])
        if tgt_f is not None and cur_f is not None:
            hit = cur_f <= tgt_f if low_is_good else cur_f >= tgt_f
            card_class = "card target-hit" if hit else "card target-miss"
        else:
            card_class = "card"

        # 方向標示（客訴/時間下降是好事）
        if low_is_good:
            arrow = {"up": "▲", "down": "▼", "same": "–"}[direction]
            arrow_class = {"up": "down", "down": "up", "same": "same"}[direction]
        else:
            arrow = {"up": "▲", "down": "▼", "same": "–"}[direction]
            arrow_class = direction

        change_text = f'{arrow} {abs(pct):.1f}%（上週：{prev} {unit}）' if pct is not None else f'上週：{prev} {unit}'
        icon = icons.get(unit, "📊")

        # 數值格式化
        try:
            display_val = f"{float(val.replace(',', '')):,.0f}" if "." not in val else f"{float(val):.1f}"
        except Exception:
            display_val = val

        cards_html += f"""
    <div class="{card_class}">
      <div class="label">{icon} {label}</div>
      <div><span class="value">{display_val}</span><span class="unit">{unit}</span></div>
      <div class="change {arrow_class}">{change_text}</div>
    </div>"""
    return cards_html


def build_table_rows(rows):
    html = ""
    for row in rows:
        label = row.get("指標", "")
        val = row.get("本週數值", "")
        prev = row.get("上週數值", "")
        target = row.get("目標值", "")
        unit = row.get("單位", "")

        cur_f = safe_float(val)
        prev_f = safe_float(prev)
        tgt_f = safe_float(target)
        pct, direction = calc_change(cur_f, prev_f)

        low_is_good = any(k in label for k in ["客訴", "時間", "退款", "錯誤"])

        if pct is not None:
            if low_is_good:
                cls = "up" if direction == "down" else ("down" if direction == "up" else "same")
            else:
                cls = direction
            arrow = "▲" if direction == "up" else ("▼" if direction == "down" else "–")
            change_str = f'<span class="{cls}">{arrow} {abs(pct):.1f}%</span>'
        else:
            change_str = "–"

        if tgt_f is not None and cur_f is not None:
            hit = cur_f <= tgt_f if low_is_good else cur_f >= tgt_f
            hit_str = '<span class="up">✅ 達標</span>' if hit else '<span class="down">❌ 未達</span>'
        else:
            hit_str = "–"

        html += f"<tr><td>{label}</td><td>{val}</td><td>{prev}</td><td>{target}</td><td>{unit}</td><td>{change_str}</td><td>{hit_str}</td></tr>\n"
    return html


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else find_latest_csv()
    csv_path = Path(csv_path)
    if not csv_path.is_absolute():
        csv_path = SCRIPT_DIR / csv_path

    print(f"📂 讀取資料：{csv_path.name}")
    rows = load_csv(csv_path)

    week_label = csv_path.stem  # e.g. 2026-W25
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    html = (template
            .replace("{{WEEK_LABEL}}", week_label)
            .replace("{{GENERATED_AT}}", generated_at)
            .replace("{{CARDS}}", build_cards(rows))
            .replace("{{TABLE_ROWS}}", build_table_rows(rows)))

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"{week_label}.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"✅ 週報已產出：{out_path}")
    print(f"   在瀏覽器開啟：file://{out_path.resolve()}")


if __name__ == "__main__":
    main()
