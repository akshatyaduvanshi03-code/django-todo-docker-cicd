import os
import re
import sys
import uuid
import requests

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def extract_csrf_token(html: str) -> str:
    match = re.search(
        r'name=["\']csrfmiddlewaretoken["\']\s+value=["\']([^"\']+)["\']',
        html,
    )
    if not match:
        raise AssertionError("Could not find csrfmiddlewaretoken in HTML response.")
    return match.group(1)


def run_tests() -> None:
    session = requests.Session()
    unique_suffix = uuid.uuid4().hex[:8]
    created_title = f"Automation Task {unique_suffix}"
    updated_title = f"Updated Task {unique_suffix}"

    print(f"Starting automated route tests against {BASE_URL}...\n")

    # 1. GET /health/
    resp = session.get(f"{BASE_URL}/health/", timeout=5)
    assert resp.status_code == 200, f"GET /health/ returned {resp.status_code}"
    health_data = resp.json()
    assert health_data.get("status") == "healthy", f"Unexpected health payload: {health_data}"
    print(f"PASS: GET /health/ -> {resp.status_code} {health_data}")

    # 2. GET /
    resp = session.get(f"{BASE_URL}/", timeout=5)
    assert resp.status_code == 200, f"GET / returned {resp.status_code}"
    assert "My To-Do List" in resp.text, "Home page missing expected heading"
    print(f"PASS: GET / -> {resp.status_code}")

    # 3. GET /add/ and POST /add/
    resp = session.get(f"{BASE_URL}/add/", timeout=5)
    assert resp.status_code == 200, f"GET /add/ returned {resp.status_code}"
    csrf = extract_csrf_token(resp.text)
    print(f"PASS: GET /add/ -> {resp.status_code}")

    resp = session.post(
        f"{BASE_URL}/add/",
        data={"csrfmiddlewaretoken": csrf, "title": created_title},
        headers={"Referer": f"{BASE_URL}/add/"},
        timeout=5,
    )
    assert resp.status_code == 200, f"POST /add/ returned {resp.status_code}"
    assert created_title in resp.text, "Created task not visible on task list after POST /add/"
    print(f"PASS: POST /add/ -> created '{created_title}'")

    # Locate the created task's ID from the rendered edit link
    id_match = re.search(
        rf"{re.escape(created_title)}.*?/edit/(\d+)/",
        resp.text,
        re.DOTALL,
    )
    assert id_match, f"Could not find task ID for '{created_title}' in task list HTML"
    task_id = id_match.group(1)
    print(f"INFO: Extracted task_id={task_id}")

    # 4. GET /edit/<id>/ and POST /edit/<id>/
    resp = session.get(f"{BASE_URL}/edit/{task_id}/", timeout=5)
    assert resp.status_code == 200, f"GET /edit/{task_id}/ returned {resp.status_code}"
    csrf = extract_csrf_token(resp.text)
    print(f"PASS: GET /edit/{task_id}/ -> {resp.status_code}")

    resp = session.post(
        f"{BASE_URL}/edit/{task_id}/",
        data={"csrfmiddlewaretoken": csrf, "title": updated_title},
        headers={"Referer": f"{BASE_URL}/edit/{task_id}/"},
        timeout=5,
    )
    assert resp.status_code == 200, f"POST /edit/{task_id}/ returned {resp.status_code}"
    assert updated_title in resp.text, "Updated task title not visible after POST /edit/"
    print(f"PASS: POST /edit/{task_id}/ -> updated to '{updated_title}'")

    # 5. POST /toggle/<id>/
    csrf = extract_csrf_token(resp.text)
    resp = session.post(
        f"{BASE_URL}/toggle/{task_id}/",
        data={"csrfmiddlewaretoken": csrf},
        headers={"Referer": f"{BASE_URL}/"},
        timeout=5,
    )
    assert resp.status_code == 200, f"POST /toggle/{task_id}/ returned {resp.status_code}"
    assert "Completed" in resp.text, "Toggled task did not show Completed status"
    print(f"PASS: POST /toggle/{task_id}/ -> toggled completion status")

    # 6. POST /delete/<id>/
    csrf = extract_csrf_token(resp.text)
    resp = session.post(
        f"{BASE_URL}/delete/{task_id}/",
        data={"csrfmiddlewaretoken": csrf},
        headers={"Referer": f"{BASE_URL}/"},
        timeout=5,
    )
    assert resp.status_code == 200, f"POST /delete/{task_id}/ returned {resp.status_code}"
    assert updated_title not in resp.text, "Deleted task still present on task list"
    print(f"PASS: POST /delete/{task_id}/ -> deleted task cleanly")

    # 7. GET /admin/login/
    resp = session.get(f"{BASE_URL}/admin/login/", timeout=5)
    assert resp.status_code == 200, f"GET /admin/login/ returned {resp.status_code}"
    print(f"PASS: GET /admin/login/ -> {resp.status_code}")

    print("\nAll automated route tests passed successfully.")


if __name__ == "__main__":
    try:
        run_tests()
    except Exception as exc:
        print(f"\nTEST FAILURE: {exc}", file=sys.stderr)
        sys.exit(1)
