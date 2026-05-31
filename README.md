# Supply Chain Network Optimizer

A linear programming model that finds the **minimum-cost shipping plan** to move goods from suppliers through distribution centers to customers, subject to supply, demand, and capacity constraints.

Built with Python and [PuLP](https://coin-or.github.io/PuLP/), an open-source linear programming library.

---

## Problem Overview

This project models a two-echelon supply chain network:

```
Suppliers  →  Distribution Centers  →  Customers
```

The optimizer determines how many units to ship on each arc in the network to satisfy all customer demand at minimum total cost, while respecting:

- **Supply limits** — each supplier has a maximum available inventory
- **Demand requirements** — each customer must receive exactly what they need
- **DC capacity constraints** — distribution centers have throughput limits
- **Flow balance** — units flowing into each DC must equal units flowing out

---

## Network Structure

| Layer | Nodes |
|---|---|
| Suppliers | Atlanta, Chicago, Dallas |
| Distribution Centers | Nashville, Kansas City, Phoenix |
| Customers | New York, Miami, Denver, Seattle, Boston |

---

## Results (Example Run)

```
============================================================
  SUPPLY CHAIN NETWORK OPTIMIZER — RESULTS
============================================================
  Solver status : Optimal
  Total cost    : $13,995.00
============================================================

  SUPPLIER  →  DISTRIBUTION CENTER FLOWS
  Atlanta      →  DC Nashville      800 units  @ $4.50  =  $3,600.00
  Chicago      →  DC Nashville      100 units  @ $5.80  =    $580.00
  Chicago      →  DC Kansas City    350 units  @ $3.90  =  $1,365.00
  Dallas       →  DC Phoenix        250 units  @ $5.20  =  $1,300.00

  DISTRIBUTION CENTER  →  CUSTOMER FLOWS
  DC Nashville    →  New York        400 units  @ $5.10  =  $2,040.00
  DC Nashville    →  Miami           300 units  @ $4.30  =  $1,290.00
  DC Nashville    →  Boston          200 units  @ $5.80  =  $1,160.00
  DC Kansas City  →  Denver          350 units  @ $4.10  =  $1,435.00
  DC Phoenix      →  Seattle         250 units  @ $4.90  =  $1,225.00
```

---

## Mathematical Formulation

**Decision variables:**
- `x[s,d]` — units shipped from supplier `s` to DC `d`
- `x[d,c]` — units shipped from DC `d` to customer `c`

**Objective:** Minimize total shipping cost

$$\min \sum_{s,d} c_{sd} \cdot x_{sd} + \sum_{d,c} c_{dc} \cdot x_{dc}$$

**Subject to:**

| Constraint | Description |
|---|---|
| `Σ x[s,d] ≤ supply[s]` | Supplier capacity |
| `Σ x[d,c] = demand[c]` | Customer demand satisfied |
| `Σ x[s,d] = Σ x[d,c]` | DC flow balance |
| `Σ x[s,d] ≤ capacity[d]` | DC throughput limit |
| `x ≥ 0` | Non-negativity |

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/supply-chain-optimizer.git
cd supply-chain-optimizer
pip install -r requirements.txt
python optimizer.py
```

---

## Technologies

- **Python 3.8+**
- **PuLP** — linear programming formulation and solver interface
- **pandas** — results formatting and display
- **CBC Solver** — open-source LP/MIP solver (bundled with PuLP)

---

## Future Extensions

- [ ] Add binary variables to model fixed DC opening costs (mixed-integer program)
- [ ] Multi-period planning with inventory holding costs
- [ ] Sensitivity analysis on cost coefficients and demand
- [ ] Interactive visualization of optimal flows using NetworkX

---

## Author

**Thomas Adcock**  
Industrial Engineering student, Mississippi State University  
[LinkedIn](https://www.linkedin.com/in/thomas-adcock-ab7852310)
