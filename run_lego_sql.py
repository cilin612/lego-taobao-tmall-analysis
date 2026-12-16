# -*- coding: utf-8 -*-
"""Run the six LEGO SQL files against MySQL and save each result to CSV."""
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

BASE = Path(__file__).resolve().parent
load_dotenv(str(BASE / ".env"))
engine = create_engine(
    f"mysql+mysqlconnector://{os.getenv('MYSQL_USER')}:"
    f"{os.getenv('MYSQL_PASSWORD')}@{os.getenv('MYSQL_HOST')}/"
    f"{os.getenv('MYSQL_DATABASE')}"
)

reports = BASE / "reports"
reports.mkdir(exist_ok=True)

for path in sorted((BASE / "sql").glob("*.sql")):
    sql = path.read_text(encoding="utf-8")
    print("\n" + "=" * 70)
    print("###", path.name)
    try:
        df = pd.read_sql(sql, engine)
    except Exception as exc:
        print("ERROR:", exc)
        continue
    print(df.to_string(index=False))
    out = reports / (path.stem + ".csv")
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print("rows:", len(df), "->", out)

print("\nDone. Results saved in:", reports)
