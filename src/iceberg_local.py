import sys
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.transforms import DayTransform

COLUMNS = [
    "VendorID", "tpep_pickup_datetime", "tpep_dropoff_datetime", "passenger_count",
    "trip_distance", "PULocationID", "DOLocationID", "payment_type",
    "fare_amount", "tip_amount", "total_amount",
]
START, END = datetime(2024, 1, 1), datetime(2024, 4, 1)


def catalog(data_dir: Path) -> SqlCatalog:
    warehouse = data_dir / "warehouse"
    warehouse.mkdir(parents=True, exist_ok=True)
    return SqlCatalog(
        "local",
        uri=f"sqlite:///{data_dir / 'catalog.db'}",
        warehouse=warehouse.as_uri(),
        **{"py-io-impl": "pyiceberg.io.fsspec.FsspecFileIO"},
    )


def read_month(path: Path) -> pa.Table:
    t = pq.read_table(path, columns=COLUMNS)
    t = t.rename_columns([c.lower() for c in COLUMNS])
    ts = t["tpep_pickup_datetime"]
    return t.filter(pc.and_(pc.greater_equal(ts, START), pc.less(ts, END)))


def load(data_dir: Path, files: list[Path]):
    cat = catalog(data_dir)
    cat.create_namespace_if_not_exists("nyc")
    if cat.table_exists("nyc.trips"):
        cat.drop_table("nyc.trips")

    first = read_month(files[0])
    table = cat.create_table("nyc.trips", schema=first.schema)
    with table.update_spec() as spec:
        spec.add_field("tpep_pickup_datetime", DayTransform(), "pickup_day")

    table.append(first)
    for f in files[1:]:
        table.append(read_month(f))
    return table


if __name__ == "__main__":
    data_dir = Path(sys.argv[1])
    t = load(data_dir, sorted((data_dir / "raw").glob("*.parquet")))
    print(f"{t.scan().count()} filas cargadas en nyc.trips")
