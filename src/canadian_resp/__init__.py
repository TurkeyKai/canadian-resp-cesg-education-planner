"""Canadian RESP & 20% CESG ($7,200 Cap) Education Savings Optimizer + LM Studio."""

from .engine import (
    RESPStrategyResult,
    compare_resp_strategies,
    query_lm_studio_resp_brief,
    simulate_resp_plan,
)
from .report import generate_html_report

__all__ = [
    "RESPStrategyResult",
    "simulate_resp_plan",
    "compare_resp_strategies",
    "query_lm_studio_resp_brief",
    "generate_html_report",
]
