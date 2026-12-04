from datetime import datetime

import pyarrow as pa
import pyarrow.parquet as pq

from iceberg_local import COLUMNS, load


def write_month(path, pickups):
    n = len(pickups)
    data = {c: [1] * n for c in COLUMNS}
    data["tpep_pickup_datetime"] = pickups
    data["tpep_dropoff_datetime"] = pickups
    for c in ("trip_distance", "fare_amount", "tip_amount", "total_amount"):
        data[c] = [10.0] * n
    pq.write_table(pa.table(data), path)


def test_particiona_por_dia_y_descarta_fechas_fuera_de_rango(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    write_month(raw / "2024-01.parquet", [datetime(2024, 1, 1, 8), datetime(2024, 1, 2, 9), datetime(2008, 12, 31)])
    write_month(raw / "2024-02.parquet", [datetime(2024, 2, 1, 10)])

    table = load(tmp_path, sorted(raw.glob("*.parquet")))

    assert table.scan().count() == 3
    one_day = table.scan(row_filter="tpep_pickup_datetime >= '2024-01-02T00:00:00' and tpep_pickup_datetime < '2024-01-03T00:00:00'")
    assert len(list(one_day.plan_files())) == 1
