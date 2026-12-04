import sys
import time
from pathlib import Path

import duckdb

from iceberg_local import catalog

QUERIES = {
    "q1_week_revenue": "tpep_pickup_datetime >= '2024-02-01T00:00:00' and tpep_pickup_datetime < '2024-02-08T00:00:00'",
    "q2_day_top_zones": "tpep_pickup_datetime >= '2024-03-15T00:00:00' and tpep_pickup_datetime < '2024-03-16T00:00:00'",
    "q3_monthly_distance": None,
}
SQL_DIR = Path(__file__).resolve().parents[1] / "sql" / "queries"
MB = 1024 * 1024


def parquet_run(raw_files, sql):
    con = duckdb.connect()
    files = ", ".join(f"'{f.as_posix()}'" for f in raw_files)
    con.execute(f"CREATE VIEW trips AS SELECT * FROM read_parquet([{files}])")
    start = time.perf_counter()
    con.sql(sql).fetchall()
    return time.perf_counter() - start, len(raw_files), sum(f.stat().st_size for f in raw_files)


def iceberg_run(table, sql, row_filter):
    start = time.perf_counter()
    scan = table.scan(row_filter=row_filter) if row_filter else table.scan()
    tasks = list(scan.plan_files())
    trips = scan.to_arrow()
    duckdb.sql(sql).fetchall()
    return time.perf_counter() - start, len(tasks), sum(t.file.file_size_in_bytes for t in tasks)


if __name__ == "__main__":
    data_dir = Path(sys.argv[1])
    raw_files = sorted((data_dir / "raw").glob("*.parquet"))
    table = catalog(data_dir).load_table("nyc.trips")

    print("| Consulta | Formato | Tiempo (s) | Archivos | MB |")
    print("|---|---|---:|---:|---:|")
    for name, row_filter in QUERIES.items():
        sql = (SQL_DIR / f"{name}.sql").read_text()
        for fmt, (secs, n, size) in (
            ("Parquet", parquet_run(raw_files, sql)),
            ("Iceberg", iceberg_run(table, sql, row_filter)),
        ):
            print(f"| {name} | {fmt} | {secs:.2f} | {n} | {size / MB:.1f} |")
