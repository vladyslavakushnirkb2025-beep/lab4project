from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from lab4.models import Processor
from lab4.repository import PostgresProcessorRepository, ProcessorRepository
from lab4.validators import is_valid_model

app = FastAPI(title="Processors API")

# Тут вибираємо сховище. Щоб перейти на інше, міняємо лише цей рядок.
repository: ProcessorRepository = PostgresProcessorRepository()


class ProcessorIn(BaseModel):
    """Які дані користувач надсилає при створенні/оновленні."""

    model: str
    cores: int
    frequency_ghz: float
    manufacturer_id: int
    technology_ids: list[int] = []


def to_processor(data: ProcessorIn) -> Processor:
    if not is_valid_model(data.model):
        raise HTTPException(status_code=422, detail="Invalid model name")
    return Processor(
        model=data.model,
        cores=data.cores,
        frequency_ghz=data.frequency_ghz,
        manufacturer_id=data.manufacturer_id,
        technology_ids=data.technology_ids,
    )


@app.get("/processors")
def list_processors() -> list[Processor]:
    return repository.get_all()


@app.get("/processors/{processor_id}")
def get_processor(processor_id: int) -> Processor:
    processor = repository.get_by_id(processor_id)
    if processor is None:
        raise HTTPException(status_code=404, detail="Not found")
    return processor


@app.post("/processors", status_code=201)
def create_processor(data: ProcessorIn) -> Processor:
    return repository.create(to_processor(data))


@app.put("/processors/{processor_id}")
def update_processor(processor_id: int, data: ProcessorIn) -> Processor:
    processor = repository.update(processor_id, to_processor(data))
    if processor is None:
        raise HTTPException(status_code=404, detail="Not found")
    return processor


@app.delete("/processors/{processor_id}")
def delete_processor(processor_id: int) -> dict[str, int]:
    if not repository.delete(processor_id):
        raise HTTPException(status_code=404, detail="Not found")
    return {"deleted": processor_id}
