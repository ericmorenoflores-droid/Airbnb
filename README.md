# Airbnb

## Group
 - Eric Moreno Flores (GitHub username : ericmorenosflores-droid)
 - Pol Garcia (GitHub username : polgalo1)
 - Maties Domenech (GitHub username : maties14247)
 - Thomas Monnier (GitHub username : t-monnier)

## Data
We used the listings.csv summary files (from the visualisations folder) of two cities, release of 17/09/2026:
- Barcelona: https://data.insideairbnb.com/spain/catalonia/barcelona/2026-09-17/visualisations/listings.csv
- Madrid: https://data.insideairbnb.com/spain/comunidad-de-madrid/madrid/2026-09-17/visualisations/listings.csv

### Important
Both files download as "listings.csv", save them in "data/" with these names so the notebook can read them :
- barcelona_listings.csv
- madrid_listings.csv

## How to run
In a terminal :

    conda env create -f environment.yml
    conda activate airbnb_pot
    pip install -e .
    python main.py

It will generate "reports/graph1.png", "reports/graph2_v0.png" and "reports/graph2_v1.png"

For Part 2, open "notebooks/part2.ipynb" and, after putting the datasets in "data/", run all the cells. 
It will generate "reports/graph3.png"

## Notes
The simulation uses a fixed random seed (SEED = 42 in main.py), so results are reproducible. The results below correspond to that specific seed.

The rules are : 
- v0 (original rule): in Host.make_bids the buyer bids all its profits (bid_price = self.profits).
- v1 (modified rule): the buyer bids the asking price + 10% (bid_price = round(ask_price * 1.10, 2)).  

In both versions bids are ranked by spread (profits - ask_price).

The original rule makes prices explode (mean property price x22 to x51 in 15 years, see graph2_v0.png), because every sale price equals all the cash the buyer has saved. 

The modified rule changes the amount paid and its affordability but keeps bid priority unchanged. Prices grow much more slowly (x2.1 to x4.7, see graph2_v1.png). A buyer only bids if its profits cover the asking price + 10%, so it keeps the rest of its cash after buying. Ownership becomes more concentrated: with the modified rule 28 hosts still own at least one place at the end, instead of 47 with the original rule.

main.py runs both versions: graph1.png and graph2_v0.png use the original rule, graph2_v1.png the modified one (City(..., bid_rule="v1")).

Part 2 compares host concentration in Barcelona and Madrid (for entire homes and private rooms). Hosts are grouped by the number of listings they manage in the city, and we repeat the analysis with only the listings reviewed in the last 12 months as a robustness check.