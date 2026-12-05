"""Overture Maps places and divisions in the NZ bounding box, release 2026-11-18.0, via DuckDB on S3 (plan S1).

  venv/bin/python -I code/fetch_overture.py   -> data/raw/overture/{places,divisions}.parquet
"""
from pathlib import Path

import duckdb

RUN = Path(__file__).resolve().parent.parent
OUT = RUN / "data" / "raw" / "overture"
REL = "2026-11-18.0"
BOX = "bbox.xmin > 165.8 AND bbox.xmax < 178.9 AND bbox.ymin > -47.5 AND bbox.ymax < -34.0"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    c = duckdb.connect()
    c.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET threads=8;")
    for name, path, cols in [
        ("divisions", "theme=divisions/type=division_area", "id, names.primary AS name, names.common AS common, subtype, class"),
        ("divisions_points", "theme=divisions/type=division", "id, names.primary AS name, names.common AS common, subtype"),
        ("places", "theme=places/type=place", "id, names.primary AS name, names.common AS common"),  # D2: no categories
    ]:
        if (OUT / (name + ".parquet")).exists():
            continue
        q = (f"COPY (SELECT {cols}, (bbox.xmin + bbox.xmax) / 2 AS lon, (bbox.ymin + bbox.ymax) / 2 AS lat "
             f"FROM read_parquet('s3://overturemaps-us-west-2/release/{REL}/{path}/*', hive_partitioning=1) "
             f"WHERE {BOX}) TO '{OUT / (name + '.parquet')}' (FORMAT parquet)")
        c.execute(q)
        n = c.execute(f"SELECT count(*) FROM '{OUT / (name + '.parquet')}'").fetchone()[0]
        print(name, n, flush=True)


if __name__ == "__main__":
    main()
