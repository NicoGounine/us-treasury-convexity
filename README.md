**Nicolás Gounine**

This repository shows a Python model that tests how accurately modified duration and
convexity estimate the price of the 4.625% U.S. Treasury bond maturing
November 15, 2055 (CUSIP `912810UP1`).

**Key finding:** Adding convexity reduced the absolute pricing error by
about 91% for both a 100 basis point rise and a 100 basis point fall in yield.

## Research question

How far can the yield move before the estimated price is off by more
than 1 dollar per 100 dollars of face value?

## Bond details

| Field | Value |
|---|---|
| Issuer | U.S. Department of the Treasury |
| Security | 30-year U.S. Treasury bond |
| CUSIP | `912810UP1` |
| Original issue date | November 17, 2025 |
| Maturity date | November 15, 2055 |
| Annual coupon rate | 4.625% |
| Coupon dates | May 15 and November 15 |
| Semiannual coupon per $100 face value | $2.3125 |

**Source:** [U.S. Treasury offering announcement (PDF)](https://treasurydirect.gov/instit/annceresult/press/preanre/2026/A_20260108_4.pdf)

### Auction reference

At the January 13, 2026 reopening, the auction cleared at a 4.825%
yield and a price of $96.842230 per $100 face value, before accrued
interest. The model uses a 4.625% starting yield, equal to the coupon
rate, to begin the scenario analysis at par ($100).

**Source:** [U.S. Treasury auction results (PDF)](https://www.treasurydirect.gov/instit/annceresult/press/preanre/2026/R_20260113_2.pdf)

## Results

For the 4.625% U.S. Treasury due in 2055, adding convexity made the
range of yield changes within the $1 pricing-error limit about **2.5 times
as wide**. The model starts at a 4.625% yield and a price of $100.

| Pricing method | Yield fall at $1 error | Yield rise at $1 error |
|---|---:|---:|
| Modified duration only | −71.34 bp | +76.09 bp |
| Modified duration + convexity | −175.96 bp | +191.72 bp |

![Absolute pricing error versus yield change, with the four $1-error crossings marked](pricing-error.png)

### Example yield moves

| Yield change | Full repricing | Duration-only error | Duration + convexity error |
|---|---:|---:|---:|
| −100 bp | $118.0269 | $2.0170 | $0.1734 |
| +100 bp | $85.6830 | $1.6929 | $0.1507 |

Prices and absolute errors are in dollars per $100 of face value.
At ±100 bp, adding convexity reduced the pricing error by about 91%
in both directions. Each error is measured against full cash-flow
repricing at the same scenario yield.

## Method

The model assumes 59 equally spaced semiannual coupon payments and
starts at a 4.625% yield, where the bond prices at $100. It tests yield
changes from −200 to +200 basis points in 5 bp increments.

For each scenario, the script discounts every remaining cash flow at
the new yield to calculate the benchmark price. It then measures how
far the duration-only and duration-plus-convexity estimates are from
that benchmark.

## Run the analysis

```bash
python -m pip install matplotlib
python treasury_convexity.py
```

The script prints example prices and opens the pricing-error chart.