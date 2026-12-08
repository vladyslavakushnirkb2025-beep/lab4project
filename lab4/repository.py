from abc import ABC, abstractmethod

import psycopg
from psycopg.rows import DictRow

from lab4.database import get_connection
from lab4.models import Processor


class ProcessorRepository(ABC):
    """Договір: що має вміти будь-яке сховище процесорів."""

    @abstractmethod
    def get_all(self) -> list[Processor]: ...

    @abstractmethod
    def get_by_id(self, processor_id: int) -> Processor | None: ...

    @abstractmethod
    def create(self, processor: Processor) -> Processor: ...

    @abstractmethod
    def update(self, processor_id: int, processor: Processor) -> Processor | None: ...

    @abstractmethod
    def delete(self, processor_id: int) -> bool: ...


class PostgresProcessorRepository(ProcessorRepository):
    """Конкретне сховище: зберігає процесори в PostgreSQL."""

    def _to_processor(
        self, conn: psycopg.Connection[DictRow], row: DictRow
    ) -> Processor:
        tech_rows = conn.execute(
            "SELECT technology_id FROM processor_technology "
            "WHERE processor_id = %s ORDER BY technology_id",
            (row["id"],),
        ).fetchall()
        return Processor(
            id=row["id"],
            model=row["model"],
            cores=row["cores"],
            frequency_ghz=row["frequency_ghz"],
            manufacturer_id=row["manufacturer_id"],
            technology_ids=[t["technology_id"] for t in tech_rows],
        )

    def _save_technologies(
        self,
        conn: psycopg.Connection[DictRow],
        processor_id: int,
        technology_ids: list[int],
    ) -> None:
        conn.execute(
            "DELETE FROM processor_technology WHERE processor_id = %s",
            (processor_id,),
        )
        for tech_id in technology_ids:
            conn.execute(
                "INSERT INTO processor_technology (processor_id, technology_id) "
                "VALUES (%s, %s)",
                (processor_id, tech_id),
            )

    def get_all(self) -> list[Processor]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM processors ORDER BY id").fetchall()
            return [self._to_processor(conn, row) for row in rows]

    def get_by_id(self, processor_id: int) -> Processor | None:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM processors WHERE id = %s", (processor_id,)
            ).fetchone()
            if row is None:
                return None
            return self._to_processor(conn, row)

    def create(self, processor: Processor) -> Processor:
        with get_connection() as conn:
            row = conn.execute(
                "INSERT INTO processors (model, cores, frequency_ghz, manufacturer_id) "
                "VALUES (%s, %s, %s, %s) RETURNING *",
                (
                    processor.model,
                    processor.cores,
                    processor.frequency_ghz,
                    processor.manufacturer_id,
                ),
            ).fetchone()
            assert row is not None
            self._save_technologies(conn, row["id"], processor.technology_ids)
            return self._to_processor(conn, row)

    def update(self, processor_id: int, processor: Processor) -> Processor | None:
        with get_connection() as conn:
            row = conn.execute(
                "UPDATE processors "
                "SET model = %s, cores = %s, frequency_ghz = %s, manufacturer_id = %s "
                "WHERE id = %s RETURNING *",
                (
                    processor.model,
                    processor.cores,
                    processor.frequency_ghz,
                    processor.manufacturer_id,
                    processor_id,
                ),
            ).fetchone()
            if row is None:
                return None
            self._save_technologies(conn, processor_id, processor.technology_ids)
            return self._to_processor(conn, row)

    def delete(self, processor_id: int) -> bool:
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM processors WHERE id = %s", (processor_id,))
            return cur.rowcount > 0
