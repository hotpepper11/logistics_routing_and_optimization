import csv
from datetime import datetime, timedelta

from Driver import Driver
from HashTable import HashTable
from Package import Package
from Truck import Truck

# Global configuration for fleet size
TOTAL_TRUCKS = 3
TOTAL_DRIVERS = 2

# Time Complexity: O(N)
# Space Complexity: O(N)
def load_package_registry(hash_table):
    """Reads package details from CSV and populates the custom Hash Table."""
    with open('packages.csv') as csv_file:
        data_reader = csv.reader(csv_file, delimiter=',')

        for row in data_reader:
            pkg_id = int(row[0])
            address = row[1]
            city = row[2]
            state = row[3]
            zip_code = row[4]
            deadline = row[5]
            weight = row[6]
            notes = row[7]
            initial_status = "At the hub"

            new_package = Package(pkg_id, address, city, state, zip_code,
                                 deadline, weight, notes, initial_status)

            hash_table.insert(new_package)


# Time Complexity: O(N^2)
def load_distance_matrix():
    """Generates a 2D adjacency matrix representing distances between all locations."""
    with open('distances.csv') as csv_file:
        data_reader = csv.reader(csv_file, delimiter=',')

        size = count_total_locations()
        # Initialize an empty matrix
        matrix = [[0.0 for _ in range(size)] for _ in range(size)]

        for row_idx, row_data in enumerate(data_reader):
            for col_idx in range(size):
                if row_data[col_idx] != '':
                    val = float(row_data[col_idx])
                    matrix[row_idx][col_idx] = val
                    matrix[col_idx][row_idx] = val

        return matrix


# Time Complexity: O(N)
def load_location_directory():
    """Extracts a list of street addresses to map matrix indices to physical locations."""
    with open('addresses.csv') as csv_file:
        locations = []
        data_reader = csv.reader(csv_file, delimiter=',')

        for entry in data_reader:
            # Split and clean the address string to extract only the street name
            parsed_address = entry[0].split("\n")
            street = parsed_address[1].strip()
            locations.append(street)
    return locations


# Time Complexity: O(N)
def count_total_locations():
    """Helper to determine the dimensions needed for the distance matrix."""
    row_count = 0
    with open('addresses.csv') as csv_file:
        data_reader = csv.reader(csv_file, delimiter=',')
        for _ in data_reader:
            row_count += 1
    return row_count


# Time Complexity: O(1) (excluding data load overhead)
def calculate_travel_distance(addr1, addr2):
    """Retrieves the precise distance between two address strings."""
    distances = load_distance_matrix()
    directory = load_location_directory()

    idx1 = directory.index(addr1)
    idx2 = directory.index(addr2)

    return distances[idx1][idx2]


# Time Complexity: O(N)
def setup_fleet(num_v, num_d):
    """Initializes the required Truck and Driver instances for the simulation."""
    trucks = []
    drivers = []

    # Constrain the fleet by whichever resource is more limited
    active_units = min(num_v, num_d)

    for i in range(1, active_units + 1):
        v = Truck(i)
        trucks.append(v)
        
        d = Driver(i)
        d.assign_truck(trucks)
        drivers.append(d)

    return trucks, drivers


# Time Complexity: O(N^4)
def execute_package_assignment(ht, vehicle):
    """Assigns packages to a specific truck based on proximity and constraints."""
    while len(fetch_eligible_packages(ht, vehicle)) > 0 and not vehicle.is_full() and vehicle.at_hub:
        
        # Determine current search origin
        if not vehicle.packages_id_list:
            current_origin = vehicle.hub_address
        else:
            last_id = vehicle.packages_id_list[-1]
            current_origin = ht.lookup(last_id).delivery_address

        # Find the geographically closest eligible package
        target_pkg = get_closest_neighbor(current_origin, fetch_eligible_packages(ht, vehicle))
        vehicle.assign_package(target_pkg)

        # Implementation of specific correction for Package #9
        if target_pkg.id_number == 9:
            target_pkg.delivery_address = "410 S State St"
            target_pkg.delivery_city = "Salt Lake City"
            target_pkg.delivery_zip = "84111"
            optimize_route_sequence(ht, vehicle)

        # Ensure mandatory package groupings are respected
        for group in identify_package_bundles(ht):
            if target_pkg in group:
                for bundled_item in group:
                    if not bundled_item.is_truck_assigned():
                        vehicle.assign_package(bundled_item)
        
        optimize_route_sequence(ht, vehicle)


# Time Complexity: O(N^2)
def optimize_route_sequence(ht, vehicle):
    """Reorders the truck's load using a Nearest Neighbor approach to minimize mileage."""
    sequenced_ids = []
    location_cursor = vehicle.hub_address
    remaining_inventory = vehicle.get_package_list(ht)

    while remaining_inventory:
        next_stop = get_closest_neighbor(location_cursor, remaining_inventory)
        sequenced_ids.append(next_stop.id_number)
        location_cursor = next_stop.delivery_address
        remaining_inventory.remove(next_stop)

    vehicle.packages_id_list = sequenced_ids


# Time Complexity: O(N)
def get_closest_neighbor(origin, candidates):
    """Locates the package in a list with the minimum distance from the current origin."""
    best_match = None
    min_dist = float('inf')

    for pkg in candidates:
        if pkg:
            dist = calculate_travel_distance(origin, pkg.delivery_address)
            if dist < min_dist:
                min_dist = dist
                best_match = pkg

    return best_match


# Time Complexity: O(N^5)
def run_delivery_engine(ht, fleet):
    """Main loop that drives the trucks until every package has a delivery timestamp."""
    while not check_completion(ht):
        for truck in fleet:
            truck.set_packages_en_route(ht)
            pos = truck.hub_address

            # Cycle through the current load
            while truck.packages_id_list:
                pkg_id = truck.packages_id_list[0]
                pkg = ht.lookup(pkg_id)

                leg_dist = calculate_travel_distance(pos, pkg.delivery_address)
                truck.deliver_package(ht, pkg_id, leg_dist)
                pos = pkg.delivery_address

            # Return for replenishment
            truck.send_back_to_hub(calculate_travel_distance(pos, truck.hub_address))
        
        for truck in fleet:
            execute_package_assignment(ht, truck)


# Time Complexity: O(N)
def check_completion(ht):
    """Checks if any packages remain undelivered."""
    for p in ht.package_table:
        if p and p.delivery_timestamp is None:
            return False
    return True


# Time Complexity: O(N)
def fetch_unallocated_packages(ht):
    """Retrieves all packages that have not yet been assigned to a vehicle."""
    return [p for p in ht.package_table if p and not p.is_truck_assigned()]


# Time Complexity: O(N^3)
def fetch_eligible_packages(ht, vehicle):
    """Filters unassigned packages to find those that are legally assignable to the truck."""
    restricted = fetch_restricted_packages(ht, vehicle)
    return [p for p in fetch_unallocated_packages(ht) if p not in restricted]


# Time Complexity: O(N^3)
def fetch_restricted_packages(ht, vehicle):
    """Identifies packages that cannot be loaded due to constraints (time, ID, or associations)."""
    blocked = []
    bundles = identify_package_bundles(ht)

    for p in ht.package_table:
        if not p: continue
        
        if p.is_truck_assigned():
            blocked.append(p)
        elif p.get_required_truck_id() and p.get_required_truck_id() != vehicle.id:
            blocked.append(p)
            # Propagate restriction to bundled packages
            for group in bundles:
                if p in group:
                    for item in group:
                        if item not in blocked: blocked.append(item)
        elif p.get_delayed_arrival_time() and p.get_delayed_arrival_time() > vehicle.time_obj:
            if p not in blocked:
                blocked.append(p)

    return blocked


# Time Complexity: O(N^3)
def identify_package_bundles(ht):
    """Groups packages that are required to be delivered on the same trip."""
    master_bundles = []

    for p in ht.package_table:
        if p and "Must be delivered with" in p.special_notes:
            group = map_associative_chain(ht, p)
            
            merged = False
            for existing in master_bundles:
                if any(pkg in existing for pkg in group):
                    for pkg in group:
                        if pkg not in existing: existing.append(pkg)
                    merged = True
                    break
            
            if not merged:
                master_bundles.append(group)
    return master_bundles


# Time Complexity: O(N^2)
def map_associative_chain(ht, root_pkg):
    """Recursive helper to find all packages linked by 'Must be delivered with' notes."""
    if "Must be delivered with" in root_pkg.special_notes:
        chain = [root_pkg]
        raw_notes = root_pkg.special_notes.replace(",", " ")
        linked_ids = [int(s) for s in raw_notes.split() if s.isdigit()]

        for p_id in linked_ids:
            found_pkg = ht.lookup(p_id)
            chain.append(found_pkg)
            sub_chain = map_associative_chain(ht, found_pkg)
            if sub_chain:
                for item in sub_chain:
                    if item not in chain: chain.append(item)
        return chain


def run_ui(ht, fleet):
    """User interface for accessing project reports."""
    print("\n" + "="*43)
    print("Western Governors University Parcel Service")
    print("="*43)

    print("Options:")
    print("\t 1. View All Package Statuses")
    print("\t 2. Lookup Individual Package")
    print("\t 3. Quit")

    choice = input("\nSelect Option: ")
    if choice == '1': 
        render_full_status(ht, fleet)
    elif choice == '2': 
        render_single_query(ht, fleet)
    elif choice == '3': 
        print("Exiting...")
        exit()
    else:
        print("Invalid input.")
        run_ui(ht, fleet)


def render_full_status(ht, fleet):
    """Prints the status of every package at a user-defined time."""
    target_time = request_timestamp()
    print(f"\n--- System Status at {target_time.strftime('%I:%M %p')} ---")

    for i in range(1, len(ht.package_table) + 1):
        output_package_data(ht, i, target_time)

    show_fleet_mileage(fleet, target_time)
    run_ui(ht, fleet)


def show_fleet_mileage(fleet, target_time):
    """Calculates and prints the cumulative mileage for the fleet at a specific time."""
    limit = timedelta(hours=target_time.hour, minutes=target_time.minute)
    sum_miles = 0

    for truck in fleet:
        mileage_at_time = 0
        for entry in reversed(truck.mileage_timestamps):
            dist, time = entry
            if time <= limit:
                mileage_at_time = dist
                break
        sum_miles += mileage_at_time
        print(f"Truck {truck.id} Odometer: {mileage_at_time:0.2f} miles")
    
    print(f"\nTotal Fleet Mileage: {sum_miles:0.2f} miles")


def render_single_query(ht, fleet):
    """Handles logic for querying a specific package ID."""
    target_time = request_timestamp()
    pkg_id = request_valid_id(ht)
    
    print(f"\n--- Data for Package {pkg_id} at {target_time.strftime('%I:%M %p')} ---")
    output_package_data(ht, pkg_id, target_time)
    run_ui(ht, fleet)


def output_package_data(ht, pkg_id, clock):
    """Formats and prints individual package state based on a virtual time."""
    pkg = ht.lookup(pkg_id)
    limit = timedelta(hours=clock.hour, minutes=clock.minute)

    if pkg.en_route_timestamp > limit:
        status = "At the hub"
    elif pkg.delivery_timestamp > limit:
        status = f"In Transit (ETA: {pkg.delivery_timestamp})"
    else:
        status = f"Delivered at {pkg.delivery_timestamp}"

    print(f"ID: {pkg.id_number:2} | Status: {status:35} | Address: {pkg.delivery_address}, {pkg.delivery_city} {pkg.delivery_zip} | Weight: {pkg.package_mass}kg | Deadline: {pkg.delivery_deadline}")


def request_timestamp():
    """Validates user input for a time string."""
    while True:
        raw = input("Enter time (HH:MM AM/PM): ")
        try:
            return datetime.strptime(raw, "%I:%M %p")
        except ValueError:
            print("Format error. Use HH:MM AM/PM.")


def request_valid_id(ht):
    """Validates user input for a package ID."""
    while True:
        raw = input("Enter Package ID: ")
        if raw.isdigit() and ht.lookup(int(raw)):
            return int(raw)
        print("Invalid ID.")


def main():
    # Setup data structures
    central_registry = HashTable()
    load_package_registry(central_registry)

    # Setup fleet
    truck_fleet, driver_team = setup_fleet(TOTAL_TRUCKS, TOTAL_DRIVERS)

    # Handle delayed arrivals
    start_delay = None
    for pkg in central_registry.package_table:
        if pkg and pkg.get_delayed_arrival_time():
            if not start_delay or start_delay > pkg.get_delayed_arrival_time():
                start_delay = pkg.get_delayed_arrival_time()

    if len(truck_fleet) > 1:
        truck_fleet[-1].time_obj = start_delay

    # Run Assignment and Simulation
    for v in truck_fleet:
        execute_package_assignment(central_registry, v)

    run_delivery_engine(central_registry, truck_fleet)

    # Launch UI
    run_ui(central_registry, truck_fleet)


if __name__ == "__main__":
    main()
