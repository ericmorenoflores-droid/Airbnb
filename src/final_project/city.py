import pandas as pd

from final_project.host import Host
from final_project.place import Place


class City:
    """Represents the whole city: a grid of places and their hosts."""

    def __init__(self, size, area_rates, bid_rule="v0"):
        self.size = size
        self.area_rates = area_rates
        self.step = 0
        # "v0" = regla original de pujas, "v1" = regla modificada (ver Host)
        self.bid_rule = bid_rule

    def initialize(self):
        """Create one Place per grid cell and one Host owning each place."""

        self.places = [
            Place(place_id, place_id, self)
            for place_id in range(self.size * self.size)
        ]
        for place in self.places:
            place.setup()

        self.hosts = [
            Host(place.host_id, place, self)
            for place in self.places
        ]

    def approve_bids(self, bids):
        """Return the bids that can be executed, best spread first.

        A buyer can buy at most one place per iteration and each place can
        be sold only once per iteration.
        """

        if not bids:
            return []

        bids_df = pd.DataFrame(bids)
        # kind="stable" keeps ties in their original order (reproducible)
        bids_df = bids_df.sort_values("spread", ascending=False, kind="stable")

        buyers = set()
        sold_places = set()
        transactions = []

        for bid in bids_df.to_dict("records"):
            if bid["buyer_id"] in buyers or bid["place_id"] in sold_places:
                continue
            buyers.add(bid["buyer_id"])
            sold_places.add(bid["place_id"])
            transactions.append(bid)

        return transactions

    def execute_transactions(self, transactions):
        """Transfer money and ownership for every approved transaction."""

        for t in transactions:
            buyer = self.hosts[t["buyer_id"]]
            seller = self.hosts[t["seller_id"]]
            place = self.places[t["place_id"]]

            # Money: the buyer pays the bid price to the seller
            buyer.profits -= t["bid_price"]
            seller.profits += t["bid_price"]

            # Ownership
            seller.assets.discard(place.place_id)
            buyer.assets.add(place.place_id)
            place.host_id = buyer.host_id

            # Price history
            place.price[self.step] = t["bid_price"]

    def clear_market(self):
        """Collect bids from all hosts, approve them and execute them."""

        bids = []
        for host in self.hosts:
            bids.extend(host.make_bids())

        transactions = self.approve_bids(bids)

        if transactions:
            self.execute_transactions(transactions)

        return transactions

    def iterate(self):
        """Advance the simulation one month."""

        self.step += 1

        for place in self.places:
            place.update_occupancy()

        for host in self.hosts:
            host.update_profits()

        return self.clear_market()
