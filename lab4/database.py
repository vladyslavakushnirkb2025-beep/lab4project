import psycopg
from psycopg.rows import DictRow, dict_row

DSN = "postgresql://postgres:postgres@localhost:5432/postgres"


def get_connection() -> psycopg.Connection[DictRow]:
    return psycopg.connect(DSN, row_factory=dict_row)
