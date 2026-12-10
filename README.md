# When Does Bond Duration Stop Being Accurate?

**Nicolás Gounine** · Python fixed-income project

This project measures how accurately modified duration and convexity estimate the price of the 4.625% U.S. Treasury bond due November 15, 2055. The benchmark is full discounted cash-flow repricing at each scenario yield.

**Key finding:** Adding convexity reduced the absolute pricing error by about 91% for both a 100 basis point rise and a 100 basis point fall in yield. It also made the range of yield changes within the $1 pricing-error limit about 2.5 times as wide.

## Research question

Starting from a yield of 4.625%, how far can the yield rise or fall before the estimated bond price differs from full cash-flow repricing by more than $1 per $100 of face value? How much does adding convexity extend that range?

## Bond details

| Field | Value |
|---|---|
| Issuer | U.S. Department of the Treasury |
| Security | 30-year fixed-rate U.S. Treasury bond |
| CUSIP | `912810UP1` |
| ISIN | `US912810UP11` |
| Original issue date | November 17, 2025 |
| Maturity date | November 15, 2055 |
| Annual coupon rate | 4.625% |
| Coupon dates | May 15 and November 15 |
| Semiannual coupon per $100 of face value | $2.3125 |

[U.S. Treasury offering announcement (PDF)](https://treasurydirect.gov/instit/annceresult/press/preanre/2026/A_20260108_4.pdf)

At the January 13, 2026 reopening, the bond cleared at a yield of 4.825% and a price of $96.842230 per $100 of face value, before accrued interest. The scenario analysis starts at a yield of 4.625%, equal to the coupon rate, so the model starts at par.

[U.S. Treasury auction results (PDF)](https://www.treasurydirect.gov/instit/annceresult/press/preanre/2026/R_20260113_2.pdf)

## Results

The table shows the signed yield changes at which each estimate reaches $1 of absolute pricing error per $100 of face value.

| Price estimate | Yield fall | Yield rise |
|---|---:|---:|
| Modified duration only | −71.34 bp | +76.09 bp |
| Modified duration + convexity | −175.96 bp | +191.72 bp |

![Absolute pricing error by yield change, with the four $1-error crossings marked](pricing-error.png)

### Example yield shocks

| Yield change | Full repricing | Duration-only error | Duration + convexity error |
|---|---:|---:|---:|
| −100 bp | $118.0269 | $2.0170 | $0.1734 |
| +100 bp | $85.6830 | $1.6929 | $0.1507 |

All prices and errors are in dollars per $100 of face value. In these scenarios, the bond gains more from a 100 bp fall in yield than it loses from a 100 bp rise. The convexity adjustment captures most of that difference.

### Interest-rate sensitivity at the starting yield

| Measure | Value |
|---|---:|
| Starting annual YTM | 4.625% |
| Starting price per $100 of face value | $100.00 |
| Modified duration | 16.0099 |
| Convexity | 368.7131 |
| DV01 per $100 of face value | $0.160099 |

At the starting yield, a one-basis-point rise implies an approximate loss of **$16.01 on a $10,000 face-value position**. The duration-based DV01 and the DV01 calculated by repricing at ±1 bp agree to six decimal places per $100 of face value.

## Method

The model assumes 59 equally spaced semiannual payments, with the first coupon one full period away. It discounts the fixed coupons and principal at a single yield to maturity. For each shock from −200 to +200 bp, in steps of 5 bp, the script compares three prices:

1. Full cash-flow repricing at the shocked yield.
2. A price estimate using modified duration at the starting yield.
3. A price estimate using modified duration and convexity at the starting yield.

The script derives both risk measures from the same discounted cash flows used for pricing. It then uses bisection to locate the $1-error crossings between grid points. The resulting thresholds apply to this bond under the model's starting yield and cash-flow assumptions. Comparing the model with a dated market quote also requires settlement timing and accrued interest.

## Formulas

### Time-value-of-money inputs

| Symbol | Meaning | Starting value |
|---|---|---:|
| `FV` | Face value repaid at maturity | $100 |
| `PMT` | Coupon payment per period | $2.3125 |
| `N` | Number of remaining coupon periods | 59 |
| `m` | Coupon payments per year | 2 |
| `c` | Annual coupon rate | 4.625% |
| `YTM₀` | Starting annual yield to maturity | 4.625% |
| `i₀` | Starting yield per period in decimal form | 0.023125 |
| `PV` | Present value of the bond's future cash flows | $100.00 |

The coupon payment is $PMT=FV\times c/m$, and the periodic discount rate is $i=YTM/m$. In a TVM calculation set up with one coupon period per calculator period, enter the periodic yield in `I/Y` as a percentage. Here, `I/Y = 2.3125` corresponds to $i_0=0.023125$. The formulas report `PV` as a positive price. A TVM calculator returns a negative `PV` when `PMT` and `FV` are entered as positive cash inflows.

### Discounted cash-flow pricing

Discount each coupon and the principal repayment at the periodic yield.

$$
P(YTM)=\sum_{t=1}^{N}\frac{PMT}{(1+i)^t}
+\frac{FV}{(1+i)^N}
$$

The final cash flow is $PMT+FV$. The starting price is $P_0=P(YTM_0)$, which equals $FV$ when the coupon rate and annual YTM are equal under the model's assumptions.

### Macaulay duration

Let $PV(CF_t)$ be the present value of the cash flow in period $t$ at the starting yield. Macaulay duration is the present-value-weighted average time to receive the cash flows, in years.

$$
\mathrm{MacDur}=\frac{\sum_{t=1}^{N}(t/m)\,PV(CF_t)}{P_0}
$$

### Modified duration

Modified duration measures the bond's first-order price sensitivity to a change in annual YTM. The rightmost expression is the one evaluated by the Python script.

$$
\mathrm{ModDur}=\frac{\mathrm{MacDur}}{1+i_0}
=\frac{\sum_{t=1}^{N}t\,PV(CF_t)}{m(1+i_0)P_0}
$$

### Convexity

Convexity measures the curvature of the price–yield relationship with respect to annual YTM.

$$
\mathrm{Convexity}=
\frac{\sum_{t=1}^{N}t(t+1)\,PV(CF_t)}
{m^2(1+i_0)^2P_0}
$$

### Price approximation

The yield shock is $\Delta YTM=YTM_{\mathrm{new}}-YTM_0$, expressed as a decimal. A 100 bp rise is $\Delta YTM=0.01$.

$$
P_{\mathrm{duration}}=P_0(1-\mathrm{ModDur}\,\Delta YTM)
$$

$$
P_{\mathrm{duration+convexity}}=
P_0\left(1-\mathrm{ModDur}\,\Delta YTM
+\frac{1}{2}\mathrm{Convexity}\,(\Delta YTM)^2\right)
$$

The duration term uses the slope at the starting yield. The convexity term accounts for curvature. For this bond, convexity is positive, so the squared-yield term raises the duration-only estimate for yield moves in either direction.

### DV01 / PVBP

DV01, also called the price value of a basis point (PVBP), expresses sensitivity in dollars. This project reports it as a positive magnitude, representing the approximate price loss for a one-basis-point rise in yield.

$$
\mathrm{DV01}\approx\mathrm{ModDur}\times P_0\times0.0001
$$

The script checks this estimate by repricing one basis point below and one basis point above the starting yield.

$$
\mathrm{DV01}_{\mathrm{repriced}}=
\frac{P(YTM_0-0.0001)-P(YTM_0+0.0001)}{2}
$$

### Absolute pricing error

$$
\mathrm{Absolute\ error}=
\left|P(YTM_{\mathrm{new}})-P_{\mathrm{estimate}}\right|
$$

The chart plots this error for each approximation. The dashed line marks an error of $1 per $100 of face value.

## Run the analysis

From the repository directory, run:

```bash
python -m pip install matplotlib
python treasury_convexity.py
```

The script prints the risk measures, an example yield scenario, and the four $1-error crossings. It saves the chart as `pricing-error.png` and displays it.

