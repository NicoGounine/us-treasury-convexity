import matplotlib.pyplot as plt


# Bond terms for the 4.625% U.S. Treasury due November 15, 2055.
# This simplified model assumes the next coupon is exactly one period away.
face_value = 100
annual_coupon_rate = 0.04625
payments_per_year = 2
remaining_periods = 59

# Starting yield and example scenario, expressed as decimals.
starting_yield = 0.04625
example_yield = 0.0475
one_bp = 0.0001
error_limit = 1.00  # Dollars per $100 face value.


def discounted_cash_flows(annual_yield):
    coupon_payment = face_value * annual_coupon_rate / payments_per_year
    discount_base = 1 + annual_yield / payments_per_year

    for period in range(1, remaining_periods + 1):
        cash_flow = coupon_payment
        if period == remaining_periods:
            cash_flow += face_value

        present_value = cash_flow / discount_base**period
        # Hand back one (period, present value) pair at a time.
        yield period, present_value


def bond_price(annual_yield):
    # Add up the present values of every coupon and the principal.
    return sum(pv for _, pv in discounted_cash_flows(annual_yield))


def bond_sensitivities(annual_yield):
    discount_base = 1 + annual_yield / payments_per_year
    cash_flows = list(discounted_cash_flows(annual_yield))
    price = sum(pv for _, pv in cash_flows)

    # Modified duration measures the starting slope of the price-yield curve.
    modified_duration = sum(period * pv for period, pv in cash_flows) / (
        payments_per_year * discount_base * price
    )

    # Convexity measures the starting curvature of the price-yield curve.
    convexity = sum(period * (period + 1) * pv for period, pv in cash_flows) / (
        payments_per_year**2 * discount_base**2 * price
    )

    return modified_duration, convexity


def estimated_price(starting_price, delta_y, modified_duration, convexity=0.0):
    # Passing zero convexity gives the duration-only estimate.
    return starting_price * (
        1 - modified_duration * delta_y + 0.5 * convexity * delta_y**2
    )


def find_error_crossing(direction, starting_price, modified_duration, convexity):
    # Search from 0 to 200 bp. Direction is -1 for a fall and +1 for a rise.
    low_bp, high_bp = 0.0, 200.0

    upper_delta_y = direction * high_bp * one_bp
    upper_exact = bond_price(starting_yield + upper_delta_y)
    upper_estimate = estimated_price(
        starting_price, upper_delta_y, modified_duration, convexity
    )
    if abs(upper_exact - upper_estimate) < error_limit:
        return None

    for _ in range(30):
        midpoint_bp = (low_bp + high_bp) / 2
        delta_y = direction * midpoint_bp * one_bp
        exact_price = bond_price(starting_yield + delta_y)
        approximation = estimated_price(
            starting_price, delta_y, modified_duration, convexity
        )

        # Keep the half of the search interval containing the crossing.
        if abs(exact_price - approximation) < error_limit:
            low_bp = midpoint_bp
        else:
            high_bp = midpoint_bp

    return direction * (low_bp + high_bp) / 2


def main():
    starting_price = bond_price(starting_yield)
    modified_duration, convexity = bond_sensitivities(starting_yield)

    # DV01 is the approximate dollar loss for a 1 bp yield rise.
    dv01 = modified_duration * starting_price * one_bp
    repriced_dv01 = (
        bond_price(starting_yield - one_bp)
        - bond_price(starting_yield + one_bp)
    ) / 2

    print(f"Starting yield: {starting_yield:.3%}")
    print(f"Starting price per $100 face: ${starting_price:.2f}")
    print(f"Modified duration: {modified_duration:.4f}")
    print(f"Convexity: {convexity:.4f}")
    print(f"DV01 per $100 face: ${dv01:.6f}")
    print(f"DV01 from repricing: ${repriced_dv01:.6f}")

    # Follow one scenario before calculating the full chart.
    delta_y = example_yield - starting_yield
    exact_price = bond_price(example_yield)
    duration_price = estimated_price(starting_price, delta_y, modified_duration)
    adjusted_price = estimated_price(
        starting_price, delta_y, modified_duration, convexity
    )

    print(
        f"\nExample yield change: {delta_y / one_bp:+.1f} bp\n"
        f"Full repricing: ${exact_price:.4f}\n"
        f"Duration estimate: ${duration_price:.4f}\n"
        f"Convexity adjustment: ${adjusted_price - duration_price:.4f}\n"
        f"Duration + convexity estimate: ${adjusted_price:.4f}\n"
        f"Remaining absolute error: ${abs(exact_price - adjusted_price):.4f}"
    )

    shocks_bp = list(range(-200, 201, 5))
    duration_errors = []
    adjusted_errors = []

    for shock_bp in shocks_bp:
        delta_y = shock_bp * one_bp
        exact_price = bond_price(starting_yield + delta_y)
        duration_price = estimated_price(starting_price, delta_y, modified_duration)
        adjusted_price = estimated_price(
            starting_price, delta_y, modified_duration, convexity
        )

        duration_errors.append(abs(exact_price - duration_price))
        adjusted_errors.append(abs(exact_price - adjusted_price))

    fig, ax = plt.subplots(figsize=(8, 5))
    duration_line, = ax.plot(shocks_bp, duration_errors, label="Duration only")
    adjusted_line, = ax.plot(
        shocks_bp, adjusted_errors, label="Duration + convexity"
    )
    ax.axhline(error_limit, color="gray", linestyle="--", label="$1 error")

    print("\nYield changes at $1 of pricing error per $100 face value")
    for line, convexity_value in [(duration_line, 0.0), (adjusted_line, convexity)]:
        crossings = []
        for direction, move in [(-1, "fall"), (1, "rise")]:
            crossing = find_error_crossing(
                direction, starting_price, modified_duration, convexity_value
            )
            if crossing is None:
                print(f"{line.get_label()} ({move}): no crossing within 200 bp")
            else:
                crossings.append(crossing)
                print(f"{line.get_label()} ({move}): {crossing:+.2f} bp")

        ax.scatter(
            crossings,
            [error_limit] * len(crossings),
            color=line.get_color(),
            zorder=3,
        )

    ax.set_xlabel(f"Yield change from {starting_yield:.3%} (basis points)")
    ax.set_ylabel("Absolute pricing error (USD per $100 face value)")
    ax.set_title("Pricing error for the 4.625% U.S. Treasury due 2055")
    ax.legend()
    fig.tight_layout()
    fig.savefig("pricing-error.png", dpi=200, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()




