from datetime import timedelta

class Truck:
    """
    Represents a delivery vehicle. Tracks physical location (hub vs. field),
    odometer readings, and the current payload of packages.
    """
    # Global defaults for the fleet
    DEFAULT_SPEED_MPH = 18
    MAX_CAPACITY = 16

    def __init__(self, truck_id, speed=DEFAULT_SPEED_MPH, capacity=MAX_CAPACITY):
        self.id = truck_id
        self.packages_id_list = []
        self.mph = speed
        self.max_num_packages = capacity
        
        # Performance and state tracking
        self.total_distance_traveled = 0.0
        self.mileage_timestamps = []  # List of [cumulative_miles, timedelta_obj]
        self.driver = None
        self.time_obj = timedelta(hours=8)  # Initial operational start time
        self.hub_address = "4001 South 700 East"
        self.at_hub = True

    def assign_package(self, package):
        """
        Allocates a package to this vehicle if capacity allows.
        Returns True on success, False if the truck is at maximum capacity.
        """
        if len(self.packages_id_list) < self.max_num_packages:
            self.packages_id_list.append(package.id_number)
            package.assigned_truck_id = self.id
            return True
        return False

    def set_packages_en_route(self, hash_table):
        """
        Time Complexity: O(N)
        Updates the status of all currently loaded packages to 'En route' 
        and records the departure timestamp.
        """
        for pkg_id in self.packages_id_list:
            pkg = hash_table.lookup(pkg_id)
            if pkg:
                pkg.delivery_status = "En route"
                pkg.en_route_timestamp = self.time_obj

    def deliver_package(self, hash_table, pkg_id, travel_distance):
        """
        Simulates the delivery of a specific package. 
        Updates vehicle mileage, clock, and the package's delivery state.
        """
        pkg = hash_table.lookup(pkg_id)
        self.packages_id_list.remove(pkg_id)
        self.at_hub = False
        
        # Calculate logistics overhead
        self.record_movement(travel_distance)
        
        # Finalize package state
        pkg.delivery_status = "Delivered"
        pkg.delivery_timestamp = self.time_obj

    def send_back_to_hub(self, distance_from_hub):
        """
        Simulates the return trip to the base for replenishment.
        """
        self.record_movement(distance_from_hub)
        self.at_hub = True

    def record_movement(self, miles):
        """
        Internal helper to increment mileage and advance the vehicle clock 
        based on average speed.
        """
        self.total_distance_traveled += miles
        # Add transit time: (miles / miles_per_hour) * 60 minutes
        transit_time_minutes = (miles / self.mph) * 60
        self.time_obj += timedelta(minutes=transit_time_minutes)
        
        # Log the state for reporting snapshots
        self.mileage_timestamps.append([self.total_distance_traveled, self.time_obj])

    def get_package_list(self, hash_table):
        """
        Returns a list of full Package objects based on the current ID payload.
        """
        return [hash_table.lookup(p_id) for p_id in self.packages_id_list]

    def is_full(self):
        """Checks if the vehicle has reached its maximum package capacity."""
        return len(self.packages_id_list) >= self.max_num_packages
