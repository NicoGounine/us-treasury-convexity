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

print(f"Gain when yield falls: ${gain_when_yield_falls:.2f}")
print(f"Loss when yield rises: ${loss_when_yield_rises:.2f}")

yields = [0.02625, 0.03625, 0.04625, 0.05625, 0.06625]

for annual_yield in yields:
    price = bond_price(annual_yield)
    print(f"Yield {annual_yield:.3%}  |  Price ${price:.2f}")

