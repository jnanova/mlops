"""make_sales.py: the schema shop, MADE-UP sales of the real products of the release (Lab 7 onwards).

The release says what each product is, but nothing about how often it is sold. To study indexes, joins, sorting
and column stores, the lab needs a table much larger than the 10,600 products: this module makes one, the same on
every computer (NumPy's PCG64 generator with seed 402). The sales are invented; only the products are real.

    shop.store(store_id, city, state, kind)              40 shops: supermarkets, kirana stores and online shops
    shop.calendar(day, dow, month, is_weekend)           the 365 days of 2025
    shop.sale(sale_id, day, store_id, code, qty, price_paise)   1,000,000 sales, in the order of their day
How the numbers are made: a product's popularity follows a Zipf-like law over a random order of the products (a few
products sell a lot, most sell little); weekends sell 30% more; a shop's size sets its share; the quantity is 1 plus
a geometric number; the unit price is a base price of the product (larger packs cost more) times a factor of the
kind of shop (online 0.95, kirana 1.02), in paise.

    python3 make_sales.py         (or: db.py start shop) builds the schema in your database food
"""
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
N_SALES = 1_000_000
SEED = 402
CITIES = [("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Nagpur", "Maharashtra"),
          ("Delhi", "Delhi"), ("Bengaluru", "Karnataka"), ("Mysuru", "Karnataka"), ("Chennai", "Tamil Nadu"),
          ("Coimbatore", "Tamil Nadu"), ("Hyderabad", "Telangana"), ("Kolkata", "West Bengal"),
          ("Ahmedabad", "Gujarat"), ("Surat", "Gujarat"), ("Jaipur", "Rajasthan"), ("Lucknow", "Uttar Pradesh"),
          ("Kochi", "Kerala"), ("Thiruvananthapuram", "Kerala"), ("Bhopal", "Madhya Pradesh"),
          ("Puttaparthi", "Andhra Pradesh"), ("Anantapur", "Andhra Pradesh"), ("Visakhapatnam", "Andhra Pradesh")]
KINDS = ["supermarket", "kirana", "online"]
FACTOR = {"supermarket": 1.0, "kirana": 1.02, "online": 0.95}


def make():
    """(stores, calendar, sales) as lists of tuples and a dict of NumPy columns."""
    import gzip
    import csv
    rng = np.random.Generator(np.random.PCG64(SEED))
    with gzip.open(os.path.join(HERE, "..", "data", "products_r1.csv.gz"), "rt", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        prods = [(r["code"], r["quantity_value"], r["quantity_unit"]) for r in rd]
    codes = np.array([p[0] for p in prods], dtype=object)
    # stores: two per city, the kind drawn; a size that sets the share of sales
    stores = []
    for i, (city, state) in enumerate(CITIES * 2):
        kind = KINDS[int(rng.integers(0, 3))]
        stores.append((i + 1, city, state, kind))
    size = rng.lognormal(0.0, 0.5, len(stores))
    size /= size.sum()
    # days of 2025, weekends heavier
    days = np.arange(np.datetime64("2025-01-01"), np.datetime64("2026-01-01"))
    dow = (days.astype("datetime64[D]").view("int64") - 4) % 7          # 1970-01-01 was a Thursday: Monday = 0
    wday = np.where(dow >= 5, 1.3, 1.0)
    wday /= wday.sum()
    # popularity: Zipf-like over a random order of the products
    order = rng.permutation(len(codes))
    pop = np.empty(len(codes))
    pop[order] = 1.0 / (np.arange(len(codes)) + 10.0) ** 0.9
    pop /= pop.sum()
    # base price in rupees: larger packs cost more
    q = np.array([float(p[1]) if p[1] not in ("", None) else np.nan for p in prods])
    base = np.where(np.isnan(q), rng.lognormal(4.0, 0.6, len(codes)),
                    np.clip(8.0 * np.power(np.nan_to_num(q, nan=100.0), 0.55) * rng.lognormal(0, 0.3, len(codes)),
                            5, 5000))
    day_i = np.sort(rng.choice(len(days), size=N_SALES, p=wday))
    store_i = rng.choice(len(stores), size=N_SALES, p=size)
    prod_i = rng.choice(len(codes), size=N_SALES, p=pop)
    qty = 1 + rng.geometric(0.6, size=N_SALES) - 1
    qty = np.minimum(qty, 12)
    kind = np.array([FACTOR[s[3]] for s in stores])
    price = np.round(base[prod_i] * kind[store_i] * 100).astype(np.int64)
    cal = [(str(d), int(w), int(str(d)[5:7]), bool(w >= 5)) for d, w in zip(days, dow)]
    sales = {"day": days[day_i], "store_id": store_i + 1, "code": codes[prod_i], "qty": qty, "price": price}
    return stores, cal, sales


def load(conn):
    stores, cal, s = make()
    with conn.cursor() as cur:
        cur.execute("DROP SCHEMA IF EXISTS shop CASCADE")
        cur.execute("CREATE SCHEMA shop")
        cur.execute("COMMENT ON SCHEMA shop IS 'MADE-UP sales of the real products of the release: invented by "
                    "common/make_sales.py (seed 402) for the labs on storage, indexes, joins and column stores'")
        cur.execute("CREATE TABLE shop.store (store_id smallint PRIMARY KEY, city text NOT NULL, state text NOT NULL,"
                    " kind text NOT NULL CHECK (kind IN ('supermarket', 'kirana', 'online')))")
        cur.execute("CREATE TABLE shop.calendar (day date PRIMARY KEY, dow smallint NOT NULL, month smallint NOT NULL,"
                    " is_weekend boolean NOT NULL)")
        cur.execute("CREATE TABLE shop.sale (sale_id bigint PRIMARY KEY, day date NOT NULL, store_id smallint NOT NULL"
                    " REFERENCES shop.store, code text NOT NULL, qty smallint NOT NULL CHECK (qty > 0),"
                    " price_paise integer NOT NULL CHECK (price_paise > 0))")
        with cur.copy("COPY shop.store FROM STDIN") as cp:
            for r in stores:
                cp.write_row(r)
        with cur.copy("COPY shop.calendar FROM STDIN") as cp:
            for r in cal:
                cp.write_row(r)
        buf = io.StringIO()
        for i in range(len(s["code"])):
            buf.write("%d\t%s\t%d\t%s\t%d\t%d\n" % (i + 1, s["day"][i], s["store_id"][i], s["code"][i],
                                                     s["qty"][i], s["price"][i]))
        data = buf.getvalue().encode()
        with cur.copy("COPY shop.sale FROM STDIN") as cp:
            for k in range(0, len(data), 1 << 20):
                cp.write(data[k:k + (1 << 20)])
        cur.execute("ANALYZE shop.store; ANALYZE shop.calendar; ANALYZE shop.sale")
    conn.commit()
    print("db.py: schema shop made: %d stores, %d days, %d made-up sales" % (len(stores), len(cal), len(s["code"])))


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import db
    db.start()
    c = db.connect()
    load(c)
    c.close()
