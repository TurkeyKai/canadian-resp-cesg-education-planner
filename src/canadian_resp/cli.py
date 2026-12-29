"""CLI for Canadian RESP & CESG Education Planner + LM Studio."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import compare_resp_strategies, query_lm_studio_resp_brief
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Canadian RESP & 20% CESG Education Planner + LM Studio")
    parser.add_argument("--return-rate", type=float, default=0.065)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    results = compare_resp_strategies(annual_return=args.return_rate)
    if args.lm_studio:
        brief, mode = query_lm_studio_resp_brief(results, base_url=args.lm_studio_url, model=args.model)
    else:
        brief, mode = query_lm_studio_resp_brief(results, base_url="http://127.0.0.1:1/offline", timeout=0.05)

    print(f"=== Canadian RESP & CESG Planner (Return={args.return_rate*100:.1f}%/yr) ===")
    for r in results:
        print(f"  {r.name:36s} | Contrib=${r.total_contributed:6,.0f} | CESG=${r.total_cesg_grants:5,.0f} | Age18=${r.final_balance_age18:9,.0f}")
    print(f"  Brief [{mode}]: {brief}")
    if args.report is not None:
        generate_html_report(results, brief, mode, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
