class Host:
    def __init__(self, host_id, place, city, profits=0):
        self.host_id = host_id
        self.city = city
        self.profits = profits
        self.area = place.area
        self.assets = {place.place_id}

    def update_profits(self):
        for pid in self.assets:
            place = self.city.places[pid]
            self.profits += place.rate * place.occupancy

    def make_bids(self):
        # Vecinos de todas mis propiedades, sin repetir
        opportunities = set()
        for pid in self.assets:
            opportunities.update(self.city.places[pid].neighbours)
        opportunities -= self.assets  # quitar las que ya son mías

        bids = []
        for pid in sorted(opportunities):
            place = self.city.places[pid]
            ask_price = place.price[max(place.price)]  # último precio

            if self.profits >= ask_price:
                # Original rule (v0) : the buyer's profits
                bid_price = self.profits
                # Modified rule (v1): the asking price + 10%
                if getattr(self.city, "bid_rule", "v0") == "v1":
                    # rounded to avoid floating-point imprecision (90000 * 1.10 = 99000.00000000001)
                    bid_price = round(ask_price * 1.10, 2) 
                    if bid_price > self.profits:  # if can't afford the +10%
                        continue
                bids.append({
                    "place_id": pid,
                    "seller_id": place.host_id,
                    "buyer_id": self.host_id,
                    "spread": self.profits - ask_price,
                    "bid_price": bid_price
                })
        return bids