import sys

import requests

BASE_URL = "http://127.0.0.1:5002"

RECORDS = [
    {"name": "Sam", "age": "45", "city": "Chicago"},
    {"name": "Alex", "age": "30", "city": "Orlando"},
]


def check_export():
    # REQUEST: POST a JSON list to /export.
    response = requests.post(f"{BASE_URL}/export", json=RECORDS, timeout=3)
    # RECEIVE: the CSV text is in the body of the reply.
    csv_text = response.text
    assert response.status_code == 200, (
        f"Got {response.status_code}: {csv_text}"
    )
    assert csv_text.splitlines() == [
        "name,age,city",
        "Sam,45,Chicago",
        "Alex,30,Orlando"
    ], csv_text
    print("PASS: /export returned CSV:")
    print(csv_text)
    return csv_text


def check_export_empty():
    response = requests.post(f"{BASE_URL}/export", json=[], timeout=3)
    assert response.status_code == 200 and response.text == ""
    print("PASS: /export with an empty list returned an empty CSV (no error)")


def check_import(csv_text):
    # REQUEST: POST CSV text in the request body to /import.
    response = requests.post(f"{BASE_URL}/import", data=csv_text, timeout=3)
    # RECEIVE: parse the JSON list from the reply.
    json_data = response.json()
    assert response.status_code == 200, (
        f"Got {response.status_code}: {json_data}"
    )
    assert json_data == RECORDS, json_data
    print("PASS: /import returned JSON:", json_data)


def check_import_header_only():
    response = requests.post(
        f"{BASE_URL}/import", data="name,age,city\n", timeout=3
    )
    assert response.status_code == 200 and response.json() == []
    print("PASS: /import with a header and no rows returned []")


def check_error(path, kwargs, explanation):
    response = requests.post(f"{BASE_URL}{path}", timeout=3, **kwargs)
    data = response.json()
    assert response.status_code == 400, (
        f"Expected 400; got {response.status_code}"
    )
    assert isinstance(data.get("error"), str) and data["error"]
    print(f"PASS: {explanation} -> HTTP 400: {data['error']}")


def main():
    print("Testing Import/Export Microservice at", BASE_URL)
    csv_text = check_export()
    check_export_empty()
    check_import(csv_text)
    check_import_header_only()
    check_error(
        "/export",
        {"data": "not json {", "headers": {"Content-Type": "application/json"}},
        "invalid JSON for export"
    )
    check_error(
        "/export",
        {"json": {"name": "Ava"}},
        "JSON that is not a list"
    )
    check_error("/import", {"data": ""}, "empty CSV for import")
    # The service must still be running after the errors above.
    check_import(csv_text)
    print("\nAll tests passed.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print(
            "ERROR: Cannot connect. Start the service first: python service.py",
            file=sys.stderr
        )
        sys.exit(1)
    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        AssertionError
    ) as exc:
        print(f"TEST FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
