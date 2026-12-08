from lab4.database import get_connection

# 1. Видаляємо старі таблиці (щоб скрипт можна було запускати багато разів)
DROP_TABLES = """
DROP TABLE IF EXISTS processor_technology, processors, technologies, manufacturers
"""

# 2. Створюємо таблиці
CREATE_TABLES = [
    """
    CREATE TABLE manufacturers (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        country TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE technologies (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL UNIQUE
    )
    """,
    """
    CREATE TABLE processors (
        id SERIAL PRIMARY KEY,
        model TEXT NOT NULL,
        cores INTEGER NOT NULL,
        frequency_ghz DOUBLE PRECISION NOT NULL,
        manufacturer_id INTEGER NOT NULL
            REFERENCES manufacturers(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE processor_technology (
        processor_id INTEGER REFERENCES processors(id) ON DELETE CASCADE,
        technology_id INTEGER REFERENCES technologies(id) ON DELETE CASCADE,
        PRIMARY KEY (processor_id, technology_id)
    )
    """,
]

# 3. Тестові дані
MANUFACTURERS = [("Intel", "USA"), ("AMD", "USA")]

TECHNOLOGIES = ["Hyper-Threading", "Turbo Boost", "AVX2", "Precision Boost", "SMT"]

# Які технології має кожен виробник: {номер виробника: [номери технологій]}
TECH_BY_MANUFACTURER = {1: [1, 2, 3], 2: [3, 4, 5]}

# (назва серії, номер виробника, ядра, частота)
SERIES = [
    ("Core i3", 1, 4, 3.3),
    ("Core i5", 1, 6, 3.5),
    ("Core i7", 1, 12, 3.4),
    ("Core i9", 1, 24, 3.0),
    ("Ryzen 5", 2, 6, 3.7),
    ("Ryzen 7", 2, 8, 3.8),
    ("Ryzen 9", 2, 16, 4.0),
]

GENERATIONS = [7, 8, 9, 10, 11, 12, 13, 14]


def main() -> None:
    with get_connection() as conn:
        conn.execute(DROP_TABLES)
        for sql in CREATE_TABLES:
            conn.execute(sql)

        for name, country in MANUFACTURERS:
            conn.execute(
                "INSERT INTO manufacturers (name, country) VALUES (%s, %s)",
                (name, country),
            )

        for tech in TECHNOLOGIES:
            conn.execute("INSERT INTO technologies (name) VALUES (%s)", (tech,))

        count = 0
        for series, manufacturer_id, cores, freq in SERIES:
            for gen in GENERATIONS:
                model = f"{series}-{gen}600"
                row = conn.execute(
                    "INSERT INTO processors (model, cores, frequency_ghz, manufacturer_id) "
                    "VALUES (%s, %s, %s, %s) RETURNING id",
                    (model, cores, freq, manufacturer_id),
                ).fetchone()
                assert row is not None
                processor_id = row["id"]

                for tech_id in TECH_BY_MANUFACTURER[manufacturer_id]:
                    conn.execute(
                        "INSERT INTO processor_technology (processor_id, technology_id) "
                        "VALUES (%s, %s)",
                        (processor_id, tech_id),
                    )
                count += 1

    print(f"Готово! Додано процесорів: {count}")


if __name__ == "__main__":
    main()
