"""Zero-dependency Canadian RESP & CESG (20% match up to $7,200 lifetime) Optimizer + LM Studio."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Sequence, Tuple


LIFETIME_CONTRIB_CAP = 50_000.0
LIFETIME_CESG_CAP = 7_200.0
ANNUAL_CESG_MATCH_RATE = 0.20
ANNUAL_CESG_MAX_DEFAULT = 500.0  # $500/yr normally ($1,000/yr with catch-up room)


@dataclass(frozen=True)
class RESPStrategyResult:
    name: str
    total_contributed: float
    total_cesg_grants: float
    total_investment_growth: float
    final_balance_age18: float
    yearly_balances: List[float]


def simulate_resp_plan(
    name: str,
    annual_contributions: Sequence[float],
    annual_return: float = 0.065,
    start_age: int = 0,
    target_age: int = 18,
) -> RESPStrategyResult:
    """Simulate Canadian RESP compounding with strict $50k contribution & $7,200 CESG caps."""
    if not (0 <= start_age < target_age <= 25):
        raise ValueError("Ages must satisfy 0 <= start_age < target_age <= 25")
    if annual_return < -0.5 or annual_return > 0.30:
        raise ValueError("annual_return out of realistic bounds")

    n_years = target_age - start_age
    balance = 0.0
    cum_contrib = 0.0
    cum_cesg = 0.0
    carry_forward_room = 0.0
    yearly = [0.0]

    for yr in range(n_years):
        age = start_age + yr
        desired = annual_contributions[yr] if yr < len(annual_contributions) else 0.0
        if desired < 0.0:
            raise ValueError("Contributions must be non-negative")
        allowed_contrib = min(desired, max(0.0, LIFETIME_CONTRIB_CAP - cum_contrib))
        cum_contrib += allowed_contrib

        # CESG eligible through calendar year child turns 17
        grant = 0.0
        if age <= 17 and cum_cesg < LIFETIME_CESG_CAP:
            carry_forward_room += ANNUAL_CESG_MAX_DEFAULT
            max_this_year = min(1_000.0, carry_forward_room)
            raw_grant = min(allowed_contrib * ANNUAL_CESG_MATCH_RATE, max_this_year)
            grant = min(raw_grant, LIFETIME_CESG_CAP - cum_cesg)
            cum_cesg += grant
            carry_forward_room = max(0.0, carry_forward_room - grant)

        balance = (balance + allowed_contrib + grant) * (1.0 + annual_return)
        yearly.append(balance)

    growth = balance - cum_contrib - cum_cesg
    return RESPStrategyResult(
        name=name,
        total_contributed=cum_contrib,
        total_cesg_grants=cum_cesg,
        total_investment_growth=growth,
        final_balance_age18=balance,
        yearly_balances=yearly,
    )


def compare_resp_strategies(annual_return: float = 0.065) -> List[RESPStrategyResult]:
    """Compare classic Canadian RESP strategies: $2,500/yr Steady, $16.5k Front-Load + $2.5k/yr, and $50k Lump Sum."""
    steady = [2_500.0] * 14 + [1_000.0] + [0.0] * 3  # $36,000 total -> full $7,200 CESG
    front_hybrid = [16_500.0] + [2_500.0] * 13 + [1_000.0] + [0.0] * 3  # $50,000 total + full $7,200 CESG
    lump_sum = [50_000.0] + [0.0] * 17  # $50,000 day 1 -> only $500 CESG, max compounding
    return [
        simulate_resp_plan("Annual $2,500/yr (Max CESG)", steady, annual_return=annual_return),
        simulate_resp_plan("Hybrid $16.5k Front-Load + $2.5k/yr", front_hybrid, annual_return=annual_return),
        simulate_resp_plan("Day-1 $50k Lump Sum", lump_sum, annual_return=annual_return),
    ]


def query_lm_studio_resp_brief(
    results: Sequence[RESPStrategyResult],
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 8.0,
) -> Tuple[str, str]:
    """Query local LM Studio for a Canadian family RESP / CESG education savings brief."""
    best = max(results, key=lambda r: r.final_balance_age18)
    fallback = (
        f"Offline Deterministic Canadian RESP Brief: '{best.name}' achieves the highest age-18 balance "
        f"(${best.final_balance_age18:,.0f}, including ${best.total_cesg_grants:,.0f} in federal CESG grants "
        f"and ${best.total_investment_growth:,.0f} tax-deferred growth). The Hybrid front-load captures both "
        f"the full $7,200 CESG match and early compounding on the extra $14,000 lifetime cap."
    )
    items = [f"{r.name}:final=${r.final_balance_age18:,.0f},CESG=${r.total_cesg_grants:,.0f}" for r in results]
    prompt = f"You are a Canadian Certified Financial Planner (CFP). Compare these 3 RESP strategies in 3 crisp sentences: {', '.join(items)}."
    payload = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "max_tokens": 180}
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"].strip()
            if text:
                return text, "lm_studio_live"
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        pass
    return fallback, "offline_fallback"
