def bond_price(annual_yield):
    face_value = 100
    annual_coupon_rate = 0.04625
    periods_remaining = 59

    coupon_payment = face_value * annual_coupon_rate / 2
    semiannual_yield = annual_yield / 2

    price = 0.0

    for period in range(1, periods_remaining + 1):
        price += coupon_payment / (1 + semiannual_yield) ** period

    price += face_value / (1 + semiannual_yield) ** periods_remaining
    return price

print(f"Bond price: ${bond_price(0.04625):.2f}")

gain_when_yield_falls = bond_price(0.03625) - bond_price(0.04625)
loss_when_yield_rises = bond_price(0.04625) - bond_price(0.05625)

print(
    f"Gain when yield falls: ${gain_when_yield_falls:.2f}\n"
    f"Loss when yield rises: ${loss_when_yield_rises:.2f}"
)

yields = [0.02625, 0.03625, 0.04625, 0.05625, 0.06625]

for annual_yield in yields:
    price = bond_price(annual_yield)
    print(f"Yield {annual_yield:.3%}  |  Price ${price:.2f}")

starting_yield = 0.04625
new_yield = 0.0475
delta_y = new_yield - starting_yield

starting_price = bond_price(starting_yield)

duration_price = starting_price * (1 - 16.0099 * delta_y)

exact_price = bond_price(new_yield)

print(
    f"Yield change: {delta_y * 10_000:+.1f} bp\n"
    f"Duration estimate: ${duration_price:.4f}\n"
    f"Exact price: ${exact_price:.4f}"
)

convexity = 368.7131

convexity_adjustment = 0.5 * starting_price * convexity * delta_y**2
adjusted_price = duration_price + convexity_adjustment

print(
    f"Convexity adjustment: ${convexity_adjustment:.4f}\n"
    f"Duration + convexity estimate: ${adjusted_price:.4f}\n"
    f"Remaining gap: {exact_price - adjusted_price:+.4f} USD"
)

starting_yield = 0.04625
starting_price = bond_price(starting_yield)
modified_duration = 16.0099
convexity = 368.7131

shocks_bp = list(range(-200, 201, 5))
duration_errors = []
adjusted_errors = []

for shock_bp in shocks_bp:
    delta_y = shock_bp / 10_000
    new_yield = starting_yield + delta_y

    exact_price = bond_price(new_yield)

    duration_price = starting_price * (1 - modified_duration * delta_y)

    convexity_adjustment = 0.5 * starting_price * convexity * delta_y**2
    adjusted_price = duration_price + convexity_adjustment

    duration_error = abs(exact_price - duration_price)
    adjusted_error = abs(exact_price - adjusted_price)
    duration_errors.append(duration_error)
    adjusted_errors.append(adjusted_error)

def find_error_crossing(direction, convexity_value):
    low, high = 0.0, 200.0

    for _ in range(30):
        midpoint = (low + high) / 2
        delta_y = direction * midpoint / 10_000

        exact_price = bond_price(starting_yield + delta_y)
        estimate = starting_price * (
            1 - modified_duration * delta_y
            + 0.5 * convexity_value * delta_y**2
        )

        # Keep the half of the interval containing the $1 crossing.
        if abs(exact_price - estimate) < 1:
            low = midpoint
        else:
            high = midpoint

    return direction * (low + high) / 2

import matplotlib.pyplot as plt
print("\nYield changes at $1 of pricing error per $100 face value")
for label, convexity_value in [
    ("Duration only", 0.0),
    ("Duration + convexity", convexity),
]:
    fall = find_error_crossing(-1, convexity_value)
    rise = find_error_crossing(1, convexity_value)
    print(f"{label}: {fall:+.2f} bp / {rise:+.2f} bp")
    plt.scatter([fall, rise], [1, 1], zorder=3)

#GRAPH

plt.plot(shocks_bp, duration_errors, label="Duration only")
plt.plot(shocks_bp, adjusted_errors, label="Duration + convexity")
plt.axhline(1, color="gray", linestyle="--", label="$1 error")
plt.xlabel("Yield change from 4.625% (basis points)")
plt.ylabel("Absolute pricing error ($ per $100 face value)")
plt.title("Pricing error for the 4.625% U.S. Treasury due 2055")
plt.legend()
plt.tight_layout()
plt.savefig("pricing-error.png", dpi=200, bbox_inches="tight")
plt.show()




