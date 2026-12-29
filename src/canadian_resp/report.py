"""Warm editorial HTML + SVG report for Canadian RESP & CESG Education Planner."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from .engine import RESPStrategyResult


def _bars_svg(results: Sequence[RESPStrategyResult]) -> str:
    w, h = 720, 44 + len(results) * 46
    max_b = max((r.final_balance_age18 for r in results), default=100_000.0) or 1.0
    bars = []
    for idx, r in enumerate(results):
        y = 20 + idx * 46
        bw = (r.final_balance_age18 / max_b) * 340
        bars.append(
            f'<text x="16" y="{y + 18}" font-size="12" fill="#3d2b1f" font-weight="700">{r.name}</text>'
            f'<rect x="265" y="{y + 4}" width="{bw:.1f}" height="22" rx="6" fill="#c2410c"/>'
            f'<text x="{273 + bw:.1f}" y="{y + 19}" font-size="12" fill="#7c2d12" font-weight="700">${r.final_balance_age18:,.0f}</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(
    results: Sequence[RESPStrategyResult],
    brief: str,
    mode: str,
    output_path: Optional[Path] = None,
) -> str:
    rows = "".join(
        f"<tr><td><strong>{r.name}</strong></td><td>${r.total_contributed:,.0f}</td><td>${r.total_cesg_grants:,.0f}</td>"
        f"<td>${r.total_investment_growth:,.0f}</td><td><strong>${r.final_balance_age18:,.0f}</strong></td></tr>"
        for r in results
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Canadian RESP &amp; CESG Education Planner</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.memo{{background:#fef3c7;border-left:4px solid #c2410c;padding:14px 18px;border-radius:8px;margin:16px 0;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Canadian RESP &amp; CESG ($7,200 Grant) Education Planner</h1>
<div class="memo"><strong>Family Education Planning Brief ({mode}):</strong><br>{brief}</div>
<h2>Age-18 Projected Education Fund Comparison</h2>
{_bars_svg(results)}
<table><thead><tr><th>Strategy</th><th>Contributed</th><th>CESG Grants</th><th>Tax-Deferred Growth</th><th>Age-18 Balance</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
