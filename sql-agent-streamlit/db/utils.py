import pandas as pd
from sqlalchemy import inspect, text

def get_schema(engine):
    inspector = inspect(engine)
    schema = {}
    for table in inspector.get_table_names():
        cols = inspector.get_columns(table)
        schema[table] = [(c["name"], str(c["type"])) for c in cols]
    return schema


def run_sql(engine, query):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)