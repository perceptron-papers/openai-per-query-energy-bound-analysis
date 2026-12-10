# Results (Dec 10, 2026 run of analyze.py)

Inputs: OpenAI's published Dec 9, 2026 figures (July 2026 ChatGPT + Codex
traffic). Electricity median 0.33 Wh, mean 2.9 Wh, p90 2.7 Wh. On-site
water 0.002 / 0.97 / 1.0 mL. Grid water (U.S.) 0.91 / 11 / 11 mL.
Emissions (U.S.) 0.15 / 1.5 / 1.5 g CO2e.

## Top-decile lower bounds (derived, not published by OpenAI)

- Electricity: top 10% use at least 57.1% of total; top-decile average at
  least 16.5 Wh (50x the median). Rounding worst case: 55.5%.
- Water at data center: at least 58.7%; top-decile average at least
  5.69 mL. Rounding worst case: 56.3%. (Median is near zero because much
  of the fleet does not evaporate water; the share bound is the robust
  number, the multiple of the median is not.)
- Water to generate electricity (U.S.): at least 55.9%; top-decile average
  at least 61.4 mL (68x median). Rounding worst case: 51.8%.
- Emissions (U.S.): at least 55.0%; top-decile average at least 8.25 g
  CO2e (55x median). Rounding worst case: 51.9%.

Each measure is ranked separately; the top decile for electricity is not
necessarily the top decile for water.

## Arithmetic audit of OpenAI's scale comparisons

All internally consistent within rounding: TV implied at 79-87 W across
the three figures; bottle 500 mL and shower 60 L exact from both median
and p90 counts; microwave 1,010 W (median) vs 1,040 W (mean); coffee
120 Wh vs 116 Wh; dryer 3,200 Wh vs 3,190 Wh; driver 8.7 kg CO2e/day from
both median and mean counts. One billion queries at the mean is 2.9 GWh;
OpenAI's "less than 3% of U.S. home TV electricity per day" implies U.S.
home TVs use more than about 97 GWh/day, which the post does not source
in the text we read.

## Budgets

100,000 queries/day: 33 kWh/day at the median, 290 at the mean, 270 at
the p90. Mean budget is 8.8x the median budget. Pretraining amortization
(2.43 Wh/query, excluded from headline figures) is 7.4x the median
inference query and 84% of the mean.
