import json
import urllib.error
import urllib.request
from typing import Any

BASE_URL = "http://127.0.0.1:8000/processors"


def send(method: str, url: str, data: dict[str, object] | None = None) -> Any:
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(
        url, data=body, method=method, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request) as response:
            text = response.read().decode()
            print(f"{method} {url} -> {response.status}")
    except urllib.error.HTTPError as error:
        text = error.read().decode()
        print(f"{method} {url} -> {error.code}")
    print(text)
    print()
    return json.loads(text)


def main() -> None:
    new_processor: dict[str, object] = {
        "model": "Core Ultra 9-285K",
        "cores": 24,
        "frequency_ghz": 3.7,
        "manufacturer_id": 1,
        "technology_ids": [1, 2],
    }

    print("=== 1. POST: створюємо процесор ===")
    created = send("POST", BASE_URL, new_processor)
    new_id = created["id"]

    print("=== 2. GET: отримуємо його ===")
    send("GET", f"{BASE_URL}/{new_id}")

    print("=== 3. PUT: змінюємо частоту ===")
    new_processor["frequency_ghz"] = 5.7
    send("PUT", f"{BASE_URL}/{new_id}", new_processor)

    print("=== 4. POST з поганою назвою (перевірка regex) ===")
    send("POST", BASE_URL, {**new_processor, "model": "<script>"})

    input(f"Відкрий DBeaver, перевір рядок {new_id} і натисни Enter...")

    print("=== 5. DELETE: видаляємо ===")
    send("DELETE", f"{BASE_URL}/{new_id}")

    print("=== 6. GET видаленого (має бути 404) ===")
    send("GET", f"{BASE_URL}/{new_id}")


if __name__ == "__main__":
    main()
