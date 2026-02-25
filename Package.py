from datetime import datetime, timedelta

class Package:
    """
    Represents an individual delivery item and manages its data, 
    constraints, and delivery lifecycle status.
    """
    def __init__(self, pkg_id, address, city, state, zip_code, deadline, 
                 weight, notes, status):
        # Primary attributes from data source
        self.id_number = pkg_id
        self.delivery_address = address
        self.delivery_city = city
        self.delivery_state = state
        self.delivery_zip = zip_code
        self.delivery_deadline = deadline
        self.package_mass = weight
        self.special_notes = notes
        
        # State tracking attributes
        self.delivery_status = status
        self.assigned_truck_id = None
        self.on_truck = False
        self.en_route_timestamp = None
        self.delivery_timestamp = None

    def is_truck_assigned(self):
        """Checks if the package has already been allocated to a vehicle."""
        return self.assigned_truck_id is not None

    def get_required_truck_id(self):
        """
        Parses special notes to identify if a specific truck ID is mandated.
        Returns the Truck ID (int) or None if no restriction exists.
        """
        if "Can only be on truck" in self.special_notes:
            # Extract digits from the instruction string
            truck_req = [int(i) for i in self.special_notes.split() if i.isdigit()]
            return truck_req[0] if truck_req else None
        return None

    def get_delayed_arrival_time(self):
        """
        Identifies if a package has a delayed availability at the hub.
        Handles both flight delays and address correction delays (10:20 AM).
        """
        # Case 1: Flight Delays
        if "Delayed on flight" in self.special_notes:
            fragments = self.special_notes.split()
            for part in fragments:
                try:
                    # Attempt to parse specific time mentioned in notes
                    time_val = datetime.strptime(part, "%H:%M")
                    return timedelta(hours=time_val.hour, minutes=time_val.minute)
                except ValueError:
                    continue
        
        # Case 2: Address Correction (Package #9 constraint)
        if "Wrong address listed" in self.special_notes:
            return timedelta(hours=10, minutes=20)
            
        return None

    def get_delivery_deadline_timedelta(self):
        """
        Parses the deadline string (e.g., '10:30 AM') and converts 
        it into a timedelta for time-based comparisons.
        """
        fragments = self.delivery_deadline.split()
        for part in fragments:
            try:
                time_val = datetime.strptime(part, "%H:%M")
                return timedelta(hours=time_val.hour, minutes=time_val.minute)
            except ValueError:
                continue
        return None
