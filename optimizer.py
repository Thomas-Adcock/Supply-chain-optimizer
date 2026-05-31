"""
Supply Chain Network Optimizer
================================
Finds the minimum-cost shipping plan to move goods from
suppliers through distribution centers to customers,
subject to supply, demand, and capacity constraints.

Author: Thomas Adcock
"""

import pulp
import pandas as pd


# ---------------------------------------------------------------------------
# 1. NETWORK DATA
# ---------------------------------------------------------------------------

# Suppliers and their maximum available units
suppliers = {
    "Supplier_Atlanta":  800,
    "Supplier_Chicago":  600,
    "Supplier_Dallas":   700,
}

# Distribution centers (DCs) and their throughput capacity
dist_centers = {
    "DC_Nashville":  900,
    "DC_Kansas_City": 750,
    "DC_Phoenix":    650,
}

# Customers and their required demand (units)
customers = {
    "Customer_New_York":    400,
    "Customer_Miami":       300,
    "Customer_Denver":      350,
    "Customer_Seattle":     250,
    "Customer_Boston":      200,
}

# Shipping cost per unit: Supplier -> DC ($)
cost_supplier_to_dc = {
    ("Supplier_Atlanta",  "DC_Nashville"):   4.50,
    ("Supplier_Atlanta",  "DC_Kansas_City"): 7.20,
    ("Supplier_Atlanta",  "DC_Phoenix"):     9.10,
    ("Supplier_Chicago",  "DC_Nashville"):   5.80,
    ("Supplier_Chicago",  "DC_Kansas_City"): 3.90,
    ("Supplier_Chicago",  "DC_Phoenix"):     8.30,
    ("Supplier_Dallas",   "DC_Nashville"):   6.40,
    ("Supplier_Dallas",   "DC_Kansas_City"): 4.70,
    ("Supplier_Dallas",   "DC_Phoenix"):     5.20,
}

# Shipping cost per unit: DC -> Customer ($)
cost_dc_to_customer = {
    ("DC_Nashville",   "Customer_New_York"):  5.10,
    ("DC_Nashville",   "Customer_Miami"):     4.30,
    ("DC_Nashville",   "Customer_Denver"):    8.90,
    ("DC_Nashville",   "Customer_Seattle"):  12.40,
    ("DC_Nashville",   "Customer_Boston"):    5.80,
    ("DC_Kansas_City", "Customer_New_York"):  7.60,
    ("DC_Kansas_City", "Customer_Miami"):     8.20,
    ("DC_Kansas_City", "Customer_Denver"):    4.10,
    ("DC_Kansas_City", "Customer_Seattle"):   7.30,
    ("DC_Kansas_City", "Customer_Boston"):    8.00,
    ("DC_Phoenix",     "Customer_New_York"): 11.20,
    ("DC_Phoenix",     "Customer_Miami"):    10.80,
    ("DC_Phoenix",     "Customer_Denver"):    3.50,
    ("DC_Phoenix",     "Customer_Seattle"):   4.90,
    ("DC_Phoenix",     "Customer_Boston"):   12.10,
}


# ---------------------------------------------------------------------------
# 2. BUILD THE LINEAR PROGRAM
# ---------------------------------------------------------------------------

model = pulp.LpProblem("Supply_Chain_Network_Optimization", pulp.LpMinimize)

# Decision variables: units shipped on each arc (non-negative continuous)
x_sup_dc = {
    (s, d): pulp.LpVariable(f"flow_{s}_to_{d}", lowBound=0)
    for s in suppliers
    for d in dist_centers
}

x_dc_cust = {
    (d, c): pulp.LpVariable(f"flow_{d}_to_{c}", lowBound=0)
    for d in dist_centers
    for c in customers
}

# Objective: minimize total shipping cost
model += (
    pulp.lpSum(cost_supplier_to_dc[(s, d)] * x_sup_dc[(s, d)]
               for s in suppliers for d in dist_centers)
    + pulp.lpSum(cost_dc_to_customer[(d, c)] * x_dc_cust[(d, c)]
                 for d in dist_centers for c in customers)
), "Total_Shipping_Cost"


# ---------------------------------------------------------------------------
# 3. CONSTRAINTS
# ---------------------------------------------------------------------------

# Supply limits: each supplier cannot ship more than it has
for s, supply in suppliers.items():
    model += (
        pulp.lpSum(x_sup_dc[(s, d)] for d in dist_centers) <= supply,
        f"Supply_limit_{s}"
    )

# Demand satisfaction: each customer must receive exactly what it needs
for c, demand in customers.items():
    model += (
        pulp.lpSum(x_dc_cust[(d, c)] for d in dist_centers) == demand,
        f"Demand_{c}"
    )

# DC flow balance: units in == units out (no inventory held at DC)
for d in dist_centers:
    model += (
        pulp.lpSum(x_sup_dc[(s, d)] for s in suppliers)
        == pulp.lpSum(x_dc_cust[(d, c)] for c in customers),
        f"Flow_balance_{d}"
    )

# DC capacity: throughput cannot exceed capacity
for d, capacity in dist_centers.items():
    model += (
        pulp.lpSum(x_sup_dc[(s, d)] for s in suppliers) <= capacity,
        f"DC_capacity_{d}"
    )


# ---------------------------------------------------------------------------
# 4. SOLVE
# ---------------------------------------------------------------------------

solver = pulp.PULP_CBC_CMD(msg=0)
status = model.solve(solver)

print("\n" + "=" * 60)
print("  SUPPLY CHAIN NETWORK OPTIMIZER — RESULTS")
print("=" * 60)
print(f"  Solver status : {pulp.LpStatus[model.status]}")
print(f"  Total cost    : ${pulp.value(model.objective):,.2f}")
print("=" * 60)


# ---------------------------------------------------------------------------
# 5. DISPLAY RESULTS
# ---------------------------------------------------------------------------

# --- Supplier -> DC flows ---
print("\n  SUPPLIER  →  DISTRIBUTION CENTER FLOWS")
print("-" * 60)
sup_dc_rows = []
for (s, d), var in x_sup_dc.items():
    units = var.varValue
    if units and units > 0.01:
        cost = cost_supplier_to_dc[(s, d)] * units
        sup_dc_rows.append({
            "From": s.replace("Supplier_", ""),
            "To": d.replace("DC_", "DC — "),
            "Units": int(units),
            "Cost/unit": f"${cost_supplier_to_dc[(s, d)]:.2f}",
            "Subtotal": f"${cost:,.2f}",
        })

df_sup = pd.DataFrame(sup_dc_rows)
print(df_sup.to_string(index=False))

# --- DC -> Customer flows ---
print("\n\n  DISTRIBUTION CENTER  →  CUSTOMER FLOWS")
print("-" * 60)
dc_cust_rows = []
for (d, c), var in x_dc_cust.items():
    units = var.varValue
    if units and units > 0.01:
        cost = cost_dc_to_customer[(d, c)] * units
        dc_cust_rows.append({
            "From": d.replace("DC_", "DC — "),
            "To": c.replace("Customer_", ""),
            "Units": int(units),
            "Cost/unit": f"${cost_dc_to_customer[(d, c)]:.2f}",
            "Subtotal": f"${cost:,.2f}",
        })

df_dc = pd.DataFrame(dc_cust_rows)
print(df_dc.to_string(index=False))

# --- DC utilization summary ---
print("\n\n  DISTRIBUTION CENTER UTILIZATION")
print("-" * 60)
for d, capacity in dist_centers.items():
    used = sum(
        x_sup_dc[(s, d)].varValue
        for s in suppliers
        if x_sup_dc[(s, d)].varValue
    )
    pct = (used / capacity) * 100
    bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
    print(f"  {d.replace('DC_', 'DC — '):<18} {bar}  {used:.0f}/{capacity} units ({pct:.1f}%)")

# --- Supplier utilization summary ---
print("\n\n  SUPPLIER UTILIZATION")
print("-" * 60)
for s, supply in suppliers.items():
    used = sum(
        x_sup_dc[(s, d)].varValue
        for d in dist_centers
        if x_sup_dc[(s, d)].varValue
    )
    pct = (used / supply) * 100
    bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
    print(f"  {s.replace('Supplier_', ''):<18} {bar}  {used:.0f}/{supply} units ({pct:.1f}%)")

print("\n" + "=" * 60)
print("  Optimization complete.")
print("=" * 60 + "\n")
