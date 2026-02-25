class Driver:
    """
    Represents a delivery driver responsible for operating a vehicle.
    Manages the association between the driver and their assigned truck.
    """
    def __init__(self, driver_id):
        self.driver_id = driver_id
        self.assigned_vehicle = None

    def assign_truck(self, fleet):
        """
        Scans the fleet to find an available truck without an assigned driver.
        Returns True if a link is established, False otherwise.
        """
        for vehicle in fleet:
            # Check if the truck is currently unstaffed
            if vehicle.driver is None:
                vehicle.driver = self
                self.assigned_vehicle = vehicle
                return True
        return False

    def remove_truck(self):
        """
        Dissolves the current driver-vehicle association, making both available 
        for new assignments.
        """
        if self.assigned_vehicle:
            self.assigned_vehicle.driver = None
            self.assigned_vehicle = None
