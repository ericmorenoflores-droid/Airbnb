import random


class Place:
    """Represents an Airbnb listing in the city."""

    def __init__(self, place_id, host_id, city):
        self.place_id = place_id
        self.host_id = host_id
        self.city = city

    def setup(self):
        """Set up neighbours, area, nightly rate and initial price."""

        n = self.city.size
        x = self.place_id % n
        y = self.place_id // n

        # Find neighbouring listings
        neighbours = [
            (x-1, y-1), (x, y-1), (x+1, y-1),
            (x-1, y),             (x+1, y),
            (x-1, y+1), (x, y+1), (x+1, y+1)
        ]

        neighbours = [
            i + j*n for i, j in neighbours
            if 0 <= i < n and 0 <= j < n
        ]

        self.neighbours = neighbours

        # Identify the area of the city
        self.area = (x >= n/2) + 2 * (y >= n/2)

        # Generate the nightly rate
        min_rate, max_rate = self.city.area_rates[self.area]
        self.rate = random.randint(min_rate, max_rate)

        # Record the initial property price
        self.price = {0: 900 * self.rate}

    def update_occupancy(self):
        """Update monthly occupancy based on the area's average rate."""

        area_rates = [
            place.rate for place in self.city.places
            if place.area == self.area
        ]

        average_rate = sum(area_rates) / len(area_rates)

        if self.rate > average_rate:
            self.occupancy = random.randint(5, 15)
        else:
            self.occupancy = random.randint(10, 20)