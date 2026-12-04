# aws-iceberg-lakehouse

[![CI](https://github.com/jaiderandresgarciagarcia-blip/aws-iceberg-lakehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/jaiderandresgarciagarcia-blip/aws-iceberg-lakehouse/actions/workflows/ci.yml)

Lakehouse con Apache Iceberg sobre S3, consultado con Athena. Toma los viajes de taxi amarillo de NYC (ene–mar 2024, 9,5 M filas), los pasa de Parquet plano a una tabla Iceberg particionada por día y compara cuántos datos hay que leer en cada caso.

## Arquitectura

```mermaid
flowchart LR
    TLC[NYC TLC<br/>Parquet mensual] --> RAW[(S3 raw<br/>yellow/)]
    RAW --> EXT[Athena<br/>raw_trips externa]
    EXT -- INSERT INTO --> ICE[(S3 lake<br/>trips Iceberg<br/>day pickup)]
    ICE --> GLUE[Glue Data Catalog]
    GLUE --> ATH[Athena workgroup<br/>límite de bytes por consulta]
```

- **Terraform**: buckets `raw`, `lake` y resultados de Athena (con el módulo `s3_bucket` de [aws-terraform-data-platform](https://github.com/jaiderandresgarciagarcia-blip/aws-terraform-data-platform) en `v1.0.0`), base de datos de Glue y workgroup de Athena con `bytes_scanned_cutoff_per_query` para que una consulta mal escrita no salga cara.
- **SQL** (`sql/athena`): tabla externa, tabla Iceberg con `PARTITIONED BY (day(tpep_pickup_datetime))`, carga y `OPTIMIZE`.
- **Consultas** (`sql/queries`): las mismas corren en Athena y en el benchmark local.

## Resultados (benchmark local)

Sin cuenta de AWS, el benchmark replica el caso en local: Parquet plano con DuckDB contra Iceberg (PyIceberg + catálogo SQLite) con el mismo particionado. **MB** son los datos de los archivos que cada consulta tiene que abrir, que es lo que Athena cobra (5 USD por TB escaneado).

| Consulta | Formato | Tiempo (s) | Archivos | MB |
|---|---|---:|---:|---:|
| q1 ingresos de una semana | Parquet | 0.05 | 3 | 153.0 |
| | Iceberg | 0.10 | 8 | **11.4** (−93 %) |
| q2 top zonas de un día | Parquet | 0.03 | 3 | 153.0 |
| | Iceberg | 0.02 | 1 | **2.0** (−99 %) |
| q3 distancia promedio por mes | Parquet | 0.08 | 3 | 153.0 |
| | Iceberg | 0.22 | 95 | 153.7 |

- Con filtro de fecha, la partición por día descarta casi todos los archivos sin que la consulta lo pida: el filtro es sobre `tpep_pickup_datetime`, no sobre una columna de partición.
- En local los tiempos no cambian mucho porque DuckDB ya salta row groups con las estadísticas del Parquet y lee de disco. En Athena la diferencia está en los bytes escaneados.
- q3 recorre todo y con 95 archivos pequeños va más lento: para eso está `04_optimize_trips.sql` (compactación).
- Carga de 9,5 M filas a Iceberg: 2,8 s.

## Cómo correrlo

### Local

```bash
pip install -r requirements.txt
mkdir -p data/raw
for m in 01 02 03; do
  curl -o data/raw/yellow_tripdata_2024-$m.parquet \
    https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-$m.parquet
done
cd src
python iceberg_local.py ../data
python benchmark.py ../data
```

### AWS

El estado remoto usa el `bootstrap` del proyecto [aws-terraform-data-platform](https://github.com/jaiderandresgarciagarcia-blip/aws-terraform-data-platform).

```bash
cd envs/dev
cp backend.hcl.example backend.hcl
terraform init -backend-config=backend.hcl
terraform apply

export RAW_BUCKET=$(terraform output -json lakehouse | jq -r .raw_bucket)
export LAKE_BUCKET=$(terraform output -json lakehouse | jq -r .lake_bucket)
export DATABASE=$(terraform output -json lakehouse | jq -r .database)
export WORKGROUP=$(terraform output -json lakehouse | jq -r .workgroup)

aws s3 cp ../../data/raw s3://$RAW_BUCKET/yellow/ --recursive
cd ../..
python src/athena.py sql/athena/*.sql
python src/athena.py sql/queries/*.sql
```

`athena.py` imprime estado, tiempo y MB escaneados de cada consulta.

### Destruir

```bash
cd envs/dev && terraform destroy
```

En prod `force_destroy = false`: hay que vaciar los buckets antes.

## Ramas

`feature/*` → `dev` → `qa` → `main`, con PR y CI (pytest + `terraform validate` de los tres ambientes).

---

**English:** Iceberg lakehouse on S3 + Athena with NYC taxi data. Terraform (reusing a versioned module from another repo), Athena SQL to build a day-partitioned Iceberg table, and a local DuckDB/PyIceberg benchmark: date-filtered queries read 93–99 % less data than flat Parquet.

## Licencia

[MIT](LICENSE)
