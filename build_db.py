# build_db.py
# pip install osmium requests
import csv
import os
import sqlite3
import requests
import osmium

URL = "https://download.geofabrik.de/asia/israel-and-palestine-latest.osm.pbf"
PBF = "israel.osm.pbf"
DB = "businesses.db"
CSV_OUT = "businesses.csv"
KEYS = ("shop", "amenity", "office", "craft", "tourism", "healthcare")


def download():
    if os.path.exists(PBF):
        print("PBF exists, skipping download")
        return
    print("Downloading", URL)
    with requests.get(URL, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        done = 0
        with open(PBF, "wb") as f:
            for chunk in r.iter_content(1024 * 1024):
                f.write(chunk)
                done += len(chunk)
                if total:
                    print(f"\r{done * 100 // total}%", end="")
    print("\nDownload complete")


class Handler(osmium.SimpleHandler):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.count = 0

    def _add(self, obj, lat, lon):
        t = obj.tags
        name = t.get("name:he") or t.get("name")
        if not name:
            return
        category = ""
        for k in KEYS:
            if t.get(k):
                category = f"{k}={t.get(k)}"
                break
        if not category:
            return
        self.db.execute(
            "INSERT INTO biz(name, phone, category, city, street, house, website, lat, lon)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (
                name,
                t.get("phone") or t.get("contact:phone") or "",
                category,
                t.get("addr:city") or "",
                t.get("addr:street") or "",
                t.get("addr:housenumber") or "",
                t.get("website") or t.get("contact:website") or "",
                lat,
                lon,
            ),
        )
        self.count += 1
        if self.count % 20000 == 0:
            self.db.commit()
            print(self.count, "rows")

    def node(self, n):
        if n.location.valid():
            self._add(n, n.location.lat, n.location.lon)

    def way(self, w):
        try:
            loc = w.nodes[0].location
            if loc.valid():
                self._add(w, loc.lat, loc.lon)
        except Exception:
            pass


def main():
    download()

    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.executescript(
        """
        CREATE TABLE biz(
            id INTEGER PRIMARY KEY,
            name TEXT, phone TEXT, category TEXT,
            city TEXT, street TEXT, house TEXT,
            website TEXT, lat REAL, lon REAL
        );
        """
    )

    h = Handler(db)
    print("Parsing (takes a few minutes)...")
    h.apply_file(PBF, locations=True)
    db.commit()

    # FTS4 (not FTS5) so it works on Android 4.4 / API 19
    db.executescript(
        """
        CREATE VIRTUAL TABLE biz_fts USING fts4(name, city, street, category);
        INSERT INTO biz_fts(docid, name, city, street, category)
            SELECT id, name, city, street, category FROM biz;
        CREATE INDEX idx_phone ON biz(phone);
        CREATE TABLE credits(text TEXT);
        INSERT INTO credits VALUES
            ('(c) OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright');
        """
    )
    db.commit()

    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["name", "phone", "category", "city", "street", "house", "website", "lat", "lon"])
        for row in db.execute(
            "SELECT name, phone, category, city, street, house, website, lat, lon FROM biz"
        ):
            w.writerow(row)

    with open("CREDITS.txt", "w", encoding="utf-8") as f:
        f.write(
            "Data (c) OpenStreetMap contributors, licensed under ODbL.\n"
            "https://www.openstreetmap.org/copyright\n"
        )

    total = db.execute("SELECT COUNT(*) FROM biz").fetchone()[0]
    with_phone = db.execute("SELECT COUNT(*) FROM biz WHERE phone != ''").fetchone()[0]
    db.close()
    print(f"Done: {total} businesses, {with_phone} with phone")
    print("Files:", DB, CSV_OUT, "CREDITS.txt")


if __name__ == "__main__":
    main()
