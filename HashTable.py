class HashTable:
    """
    A self-adjusting Hash Table implementation using Quadratic Probing 
    to handle collisions and ensure efficient data retrieval.
    """
    def __init__(self, initial_capacity=40, c1=0, c2=1):
        self.initial_capacity = initial_capacity
        # Main data storage
        self.package_table = [None] * initial_capacity
        # Tracks bucket state for reliable probing and deletion
        self.bucket_status_table = ["EMPTY_SINCE_START"] * initial_capacity

        # Probing constants (Default is Quadratic Probing where c1=0, c2=1)
        self.c1 = c1
        self.c2 = c2

    def insert(self, package):
        """
        Calculates a hash for the package ID and inserts it into an available bucket.
        If the table is full, it triggers an automatic resize.
        """
        step = 0
        probed_count = 0
        table_size = len(self.package_table)
        
        # Initial hash index
        index = hash(package.id_number) % table_size

        while probed_count < table_size:
            # Check for available slot (Either brand new or previously cleared)
            if self.bucket_status_table[index] in ["EMPTY_SINCE_START", "EMPTY_AFTER_REMOVAL"]:
                self.package_table[index] = package
                self.bucket_status_table[index] = "OCCUPIED"
                return True

            # Collision occurred; calculate next index using quadratic sequence
            step += 1
            index = (hash(package.id_number) + (self.c1 * step) + (self.c2 * step ** 2)) % table_size
            probed_count += 1

        # Table saturation reached: Expand capacity and retry insertion
        self.resize_table()
        self.insert(package)
        return True

    def lookup(self, key):
        """
        Searches for a package by ID. Returns the Package object if found,
        otherwise returns None.
        """
        step = 0
        probed_count = 0
        table_size = len(self.package_table)
        index = hash(key) % table_size

        # Probe until an empty-since-start bucket is found or entire table is checked
        while (self.bucket_status_table[index] != "EMPTY_SINCE_START") and (probed_count < table_size):
            target = self.package_table[index]
            if target and target.id_number == key:
                return target

            # Continue probing sequence
            step += 1
            index = (hash(key) + self.c1 * step + self.c2 * step ** 2) % table_size
            probed_count += 1

        return None

    def resize_table(self):
        """
        Doubles the table capacity and re-hashes all existing items to 
        maintain performance as the data grows.
        """
        # Create a new temporary table with double capacity
        new_capacity = self.initial_capacity * 2
        expanded_ht = HashTable(initial_capacity=new_capacity, c1=self.c1, c2=self.c2)

        # Re-insert all existing packages into the new structure
        for pkg in self.package_table:
            if pkg:
                expanded_ht.insert(pkg)

        # Update current instance attributes
        self.initial_capacity = expanded_ht.initial_capacity
        self.package_table = expanded_ht.package_table
        self.bucket_status_table = expanded_ht.bucket_status_table

    def __str__(self):
        """Standardized string representation of the internal table structure."""
        output = "   --------\n"
        for idx, item in enumerate(self.package_table):
            val = "ID:" + str(item.id_number) if item else 'EMPTY'
            output += f'{idx:2}:|{val:^8}|\n'
        output += "   --------"
        return output
