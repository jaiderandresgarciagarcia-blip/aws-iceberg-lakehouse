import os
import sys
import time
from pathlib import Path
from string import Template

import boto3


def run(sql: str) -> dict:
    athena = boto3.client("athena")
    qid = athena.start_query_execution(
        QueryString=sql,
        WorkGroup=os.environ["WORKGROUP"],
        QueryExecutionContext={"Database": os.environ["DATABASE"]},
    )["QueryExecutionId"]
    while True:
        q = athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]
        if q["Status"]["State"] not in ("QUEUED", "RUNNING"):
            return q
        time.sleep(1)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        q = run(Template(Path(path).read_text()).substitute(os.environ))
        stats = q["Statistics"]
        print(f"{Path(path).name}: {q['Status']['State']} "
              f"{stats.get('EngineExecutionTimeInMillis', 0) / 1000:.2f}s "
              f"{stats.get('DataScannedInBytes', 0) / 1024 ** 2:.1f} MB")
