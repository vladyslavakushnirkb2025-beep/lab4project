import re

# Модель процесора: літери, цифри, пробіл, дефіс. Від 2 до 50 символів.
MODEL_PATTERN = re.compile(r"^[A-Za-z0-9 \-]{2,50}$")

# Назва виробника/країни: починається з літери, далі літери, пробіл, дефіс.
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z \-]{1,49}$")


def is_valid_model(model: str) -> bool:
    return MODEL_PATTERN.fullmatch(model) is not None


def is_valid_name(name: str) -> bool:
    return NAME_PATTERN.fullmatch(name) is not None
