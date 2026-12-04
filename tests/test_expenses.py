from .conftest import register_and_login


def make_expense(client, headers, **overrides):
    payload = {
        "title": "Lunch",
        "amount": "12.50",
        "category": "food",
        "spent_on": "2026-03-10",
    }
    payload.update(overrides)
    return client.post("/expenses", json=payload, headers=headers)


def test_create_and_get_expense(client, auth_headers):
    created = make_expense(client, auth_headers, notes="with team")
    assert created.status_code == 201
    expense_id = created.json()["id"]

    fetched = client.get(f"/expenses/{expense_id}", headers=auth_headers)
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Lunch"
    assert fetched.json()["notes"] == "with team"


def test_create_validation(client, auth_headers):
    assert make_expense(client, auth_headers, amount="-5").status_code == 422
    assert make_expense(client, auth_headers, amount="0").status_code == 422
    assert make_expense(client, auth_headers, amount="1.999").status_code == 422
    assert make_expense(client, auth_headers, title="").status_code == 422


def test_update_expense_partially(client, auth_headers):
    expense_id = make_expense(client, auth_headers).json()["id"]
    resp = client.patch(
        f"/expenses/{expense_id}", json={"amount": "20.00"}, headers=auth_headers
    )
    assert resp.status_code == 200
    body = resp.json()
    assert float(body["amount"]) == 20.0
    assert body["title"] == "Lunch"  # untouched


def test_delete_expense(client, auth_headers):
    expense_id = make_expense(client, auth_headers).json()["id"]
    assert client.delete(f"/expenses/{expense_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/expenses/{expense_id}", headers=auth_headers).status_code == 404


def test_users_cannot_access_each_others_expenses(client):
    alice = register_and_login(client, "alice@demo.com")
    bob = register_and_login(client, "bob@demo.com")
    expense_id = make_expense(client, alice).json()["id"]

    assert client.get(f"/expenses/{expense_id}", headers=bob).status_code == 404
    assert client.patch(
        f"/expenses/{expense_id}", json={"title": "hacked"}, headers=bob
    ).status_code == 404
    assert client.delete(f"/expenses/{expense_id}", headers=bob).status_code == 404
    assert client.get("/expenses", headers=bob).json()["total"] == 0


def test_filters_search_and_pagination(client, auth_headers):
    make_expense(client, auth_headers, title="Coffee", category="food", spent_on="2026-03-01")
    make_expense(client, auth_headers, title="Bus pass", category="transport", spent_on="2026-03-05")
    make_expense(client, auth_headers, title="Dinner", category="food", spent_on="2026-03-20")

    food = client.get("/expenses?category=food", headers=auth_headers).json()
    assert food["total"] == 2

    ranged = client.get(
        "/expenses?start_date=2026-03-02&end_date=2026-03-31", headers=auth_headers
    ).json()
    assert ranged["total"] == 2

    found = client.get("/expenses?search=bus", headers=auth_headers).json()
    assert [e["title"] for e in found["items"]] == ["Bus pass"]

    page1 = client.get("/expenses?page=1&page_size=2", headers=auth_headers).json()
    page2 = client.get("/expenses?page=2&page_size=2", headers=auth_headers).json()
    assert page1["total"] == 3
    assert len(page1["items"]) == 2 and len(page2["items"]) == 1
    # newest first
    assert page1["items"][0]["title"] == "Dinner"


def test_monthly_summary(client, auth_headers):
    make_expense(client, auth_headers, amount="10.00", category="food", spent_on="2026-03-01")
    make_expense(client, auth_headers, amount="15.50", category="food", spent_on="2026-03-31")
    make_expense(client, auth_headers, amount="40.00", category="transport", spent_on="2026-03-15")
    make_expense(client, auth_headers, amount="99.00", category="food", spent_on="2026-04-01")

    resp = client.get("/expenses/summary?month=2026-03", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["month"] == "2026-03"
    assert float(body["total"]) == 65.5
    assert body["count"] == 3
    assert [c["category"] for c in body["by_category"]] == ["transport", "food"]


def test_summary_handles_december_and_bad_format(client, auth_headers):
    make_expense(client, auth_headers, amount="5.00", spent_on="2026-12-31")
    resp = client.get("/expenses/summary?month=2026-12", headers=auth_headers)
    assert float(resp.json()["total"]) == 5.0
    assert client.get("/expenses/summary?month=2026-13", headers=auth_headers).status_code == 422
