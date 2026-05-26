# Logistics Routing & Optimization Engine

A Python-based optimization engine built to solve a multi-vehicle variation of the Traveling Salesman Problem (TSP). The system uses a Nearest Neighbor heuristic to determine efficient delivery paths for a fleet of trucks under strict real-world constraints, such as delivery deadlines, capacity limits, and route dependencies.

To demonstrate core computer science fundamentals, this project utilizes a custom-built Hash Table implementation with an explicit collision-handling strategy instead of Python's native dictionary data structure.

## Core Features & Engineering Choices

* Custom Chaining Hash Table: Built a hash table from scratch (`HashTable.py`) using bucket chaining to handle key collisions. It manages packet lookups, insertion, and state updates in $O(1)$ average time complexity.
* Nearest Neighbor Heuristic: Implemented an iterative greedy algorithm to calculate distance matrices on the fly. It dynamically selects the next closest delivery point that satisfies active constraints (e.g., packages that must be on specific trucks or delivered before 10:30 AM).
* Data Ingestion & Parsing: Parses legacy spreadsheet data (`Distance Table` and `Package File`) to construct an ad-hoc spatial graph of delivery coordinates and package attributes.
* State & Time Tracking: Tracks truck mileage, current simulation time, and package delivery status dynamically as the simulation runs.

## Technical Architecture

* Language: Python 3.x
* Core Modules:
  * `HashTable.py` — Custom key-value store handling data ingestion lookups.
  * `Truck.py` / `Driver.py` — State tracking modules for vehicle capacity, speed (18 mph constant), and mileage accumulators.
  * `Package.py` — Delivery status management (e.g., `At Hub`, `En Route`, `Delivered`).

---

## Local Setup & Execution

### Prerequisites
You just need a standard Python 3 installation. No external database or heavy dependencies required.

### 1) Clone the Repo
```bash
git clone https://github.com/thomassmithdev/logistics_routing_and_optimization.git
cd logistics_routing_and_optimization
```

### 2) Run the Optimization Simulation
Execute the main entry script to boot the CLI interface:
```bash
python main.py
```

### 3) Reviewing Results
The console application will output:
  * The final accumulated mileage of all delivery trucks combined (demonstrating it finishes under the target mileage thresholds).
  * A time-lookup interface allowing you to check the exact status and location of any package at any specific minute of the day.

# Contact
- Thomas Smith - hello@tsmithdev.com
- Location: Missoula, MT
