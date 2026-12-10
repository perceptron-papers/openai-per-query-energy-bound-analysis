#!/usr/bin/env python3
"""Derive what OpenAI's Dec 9, 2026 per-query figures imply but do not state.

Inputs are OpenAI's published median / average / 90th-percentile values per
measure (July 2026 ChatGPT + Codex traffic). Source:
https://openai.com/index/how-much-water-and-electricity-does-ai-use

The bound: sort queries by one measure. The bottom 50% each use at most the
median, the next 40% each use at most the p90. So the bottom 90% together
account for at most 0.5*median + 0.4*p90 of the per-query average, and the
top 10% account for at least the rest. Each measure is ranked separately
(OpenAI says the medians are separate queries and must not be added), so
each bound is about that measure's own top decile, not one shared set of
queries.

Also: rounding stress test (published figures are rounded; push every input
against the bound), an arithmetic audit of OpenAI's scale comparisons, and
a workload budgeting calculator (median vs mean vs p90).
"""
import json

# measure: (unit, median, mean, p90, decimals published)
MEASURES = {
    "electricity": ("Wh", 0.33, 2.9, 2.7),
    "water_at_data_center": ("mL", 0.002, 0.97, 1.0),
    "water_to_generate_electricity_us": ("mL", 0.91, 11.0, 11.0),
    "emissions_us": ("g CO2e", 0.15, 1.5, 1.5),
}


def top_decile_bound(median, mean, p90):
    """Lower bound on top-10% share of total, and on top-decile average."""
    bottom90_max = 0.5 * median + 0.4 * p90
    top10_min_per_query = mean - bottom90_max  # spread over all queries
    return {
        "bottom90_max_per_query": bottom90_max,
        "top10_min_share": top10_min_per_query / mean,
        "top10_min_average": top10_min_per_query / 0.1,
    }


def rounding_stress(median, mean, p90, half_steps):
    """Worst case for the bound given rounding of the published figures.

    half_steps: (median, mean, p90) half of the last published digit.
    Push mean down, median and p90 up: that shrinks the top-decile share.
    """
    hm, hmean, hp = half_steps
    return top_decile_bound(median + hm, mean - hmean, p90 + hp)


# half of last published digit per measure: (median, mean, p90)
HALF_STEPS = {
    "electricity": (0.005, 0.05, 0.05),
    "water_at_data_center": (0.0005, 0.005, 0.05),
    "water_to_generate_electricity_us": (0.005, 0.5, 0.5),
    "emissions_us": (0.005, 0.05, 0.05),
}


def audit_scale_comparisons():
    """Check OpenAI's household comparisons against its own figures."""
    checks = []
    # TV: median 0.33 Wh = 15 s of TV; mean 2.9 Wh = "a little over 2 minutes"
    checks.append(("TV watts implied by median (0.33 Wh / 15 s)", 0.33 / (15 / 3600)))
    checks.append(("TV watts implied by mean (2.9 Wh / 120 s)", 2.9 / (120 / 3600)))
    checks.append(("TV watts implied by p90 (2.7 Wh / 120 s)", 2.7 / (120 / 3600)))
    # On-site water: half-liter bottle = 250,000 median or 500 p90 queries
    checks.append(("bottle mL from median (250000 x 0.002)", 250000 * 0.002))
    checks.append(("bottle mL from p90 (500 x 1.0)", 500 * 1.0))
    # Shower 60 L: 30M median or 60,000 p90
    checks.append(("shower L from median (30M x 0.002 mL)", 30_000_000 * 0.002 / 1000))
    checks.append(("shower L from p90 (60000 x 1.0 mL)", 60_000 * 1.0 / 1000))
    # Microwave 1 min: 51 median or about 6 average queries
    checks.append(("microwave W from median (51 x 0.33 Wh in 1 min)", 51 * 0.33 * 60))
    checks.append(("microwave W from mean (6 x 2.9 Wh in 1 min)", 6 * 2.9 * 60))
    # Coffee pot: 364 median or about 40 average
    checks.append(("coffee Wh from median (364 x 0.33)", 364 * 0.33))
    checks.append(("coffee Wh from mean (40 x 2.9)", 40 * 2.9))
    # Dryer load: 9,700 median or about 1,100 average
    checks.append(("dryer Wh from median (9700 x 0.33)", 9700 * 0.33))
    checks.append(("dryer Wh from mean (1100 x 2.9)", 1100 * 2.9))
    # Driver 22 miles/day: 58,000 median or 5,800 average queries of emissions
    checks.append(("driver kg CO2e/day from median (58000 x 0.15 g)", 58000 * 0.15 / 1000))
    checks.append(("driver kg CO2e/day from mean (5800 x 1.5 g)", 5800 * 1.5 / 1000))
    # 1B queries at the mean, and the TV claim (<3% of U.S. home TV electricity/day)
    checks.append(("1B queries at mean, GWh", 1e9 * 2.9 / 1e9))
    checks.append(("implied U.S. home TV GWh/day if 2.9 GWh is 3%", 2.9 / 0.03))
    return checks


def budget(queries_per_day, label="workload"):
    """Electricity per day budgeting the same workload three ways."""
    _, median, mean, p90 = MEASURES["electricity"]
    out = {k: queries_per_day * v / 1000 for k, v in
           [("median_kwh", median), ("mean_kwh", mean), ("p90_kwh", p90)]}
    out["mean_over_median"] = mean / median
    out["p90_over_median"] = p90 / median
    print(f"{label}: {queries_per_day:,} queries/day -> "
          f"median budget {out['median_kwh']:.2f} kWh/day, "
          f"mean {out['mean_kwh']:.2f}, p90 {out['p90_kwh']:.2f} "
          f"(mean is {out['mean_over_median']:.1f}x the median budget)")
    return out


def main():
    results = {"measures": {}, "audit": {}, "budgets": {}}
    print("Top-decile lower bounds from OpenAI's published triple\n")
    for name, (unit, median, mean, p90) in MEASURES.items():
        b = top_decile_bound(median, mean, p90)
        s = rounding_stress(median, mean, p90, HALF_STEPS[name])
        results["measures"][name] = {
            "unit": unit, "median": median, "mean": mean, "p90": p90,
            "top10_min_share": b["top10_min_share"],
            "top10_min_average": b["top10_min_average"],
            "top10_min_average_over_median": b["top10_min_average"] / median,
            "rounding_worst_case_share": s["top10_min_share"],
            "mean_over_median": mean / median,
        }
        print(f"{name} ({unit}): median {median}, mean {mean}, p90 {p90}")
        print(f"  top 10% use at least {b['top10_min_share']:.1%} of the total; "
              f"top-decile average at least {b['top10_min_average']:.3g} {unit} "
              f"({b['top10_min_average'] / median:.0f}x the median)")
        print(f"  rounding worst case still {s['top10_min_share']:.1%}; "
              f"mean/median = {mean / median:.1f}x\n")

    print("Arithmetic audit of OpenAI's scale comparisons\n")
    for label, value in audit_scale_comparisons():
        results["audit"][label] = value
        print(f"  {label}: {value:,.3g}")

    print("\nWorkload budgets (electricity)\n")
    results["budgets"]["agent_fleet_100k"] = budget(100_000, "agent fleet, 100k queries/day")
    results["budgets"]["one_million"] = budget(1_000_000, "1M queries/day")

    # Training amortization vs inference figures (OpenAI: about 2.43 Wh/query)
    print(f"\nPretraining amortization 2.43 Wh/query = {2.43 / 0.33:.1f}x the median "
          f"inference query, {2.43 / 2.9:.0%} of the mean inference query. "
          f"Excluded from the headline figures.")
    results["training_wh_per_query"] = 2.43

    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nwrote results.json")


if __name__ == "__main__":
    main()
