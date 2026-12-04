def create_customer(client, headers, email="alex@example.com", name="Alex Johnson"):
    return client.post(
        "/customers",
        headers=headers,
        json={"name": name, "email": email, "phone": "123456789", "city": "Rotterdam"},
    )


def test_create_customer(client, api_headers):
    response = create_customer(client, api_headers)
    assert response.status_code == 201
    assert response.json()["email"] == "alex@example.com"
    assert response.json()["id"] == 1


def test_api_key_required(client):
    response = client.get("/customers")
    assert response.status_code == 401


def test_list_customers_pagination_and_search(client, api_headers):
    create_customer(client, api_headers, "alex@example.com", "Alex Johnson")
    create_customer(client, api_headers, "sam@example.com", "Sam Taylor")
    create_customer(client, api_headers, "alex2@example.com", "Alex Smith")

    page = client.get("/customers?page=1&per_page=1", headers=api_headers)
    assert page.status_code == 200
    assert page.json()["total"] == 3
    assert len(page.json()["items"]) == 1

    search = client.get("/customers?name=alex", headers=api_headers)
    assert search.status_code == 200
    assert search.json()["total"] == 2


def test_get_customer_and_not_found(client, api_headers):
    created = create_customer(client, api_headers).json()
    response = client.get(f"/customers/{created['id']}", headers=api_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Alex Johnson"

    missing = client.get("/customers/999", headers=api_headers)
    assert missing.status_code == 404


def test_update_customer(client, api_headers):
    created = create_customer(client, api_headers).json()
    response = client.put(
        f"/customers/{created['id']}",
        headers=api_headers,
        json={"city": "Amsterdam"},
    )
    assert response.status_code == 200
    assert response.json()["city"] == "Amsterdam"


def test_update_unknown_customer(client, api_headers):
    response = client.put("/customers/999", headers=api_headers, json={"city": "Utrecht"})
    assert response.status_code == 404


def test_delete_customer(client, api_headers):
    created = create_customer(client, api_headers).json()
    response = client.delete(f"/customers/{created['id']}", headers=api_headers)
    assert response.status_code == 204
    assert client.get(f"/customers/{created['id']}", headers=api_headers).status_code == 404


def test_delete_unknown_customer(client, api_headers):
    response = client.delete("/customers/999", headers=api_headers)
    assert response.status_code == 404


def test_duplicate_email_returns_409(client, api_headers):
    create_customer(client, api_headers, "duplicate@example.com")
    response = create_customer(client, api_headers, "duplicate@example.com", "Another Person")
    assert response.status_code == 409


def test_invalid_customer_payload_returns_422(client, api_headers):
    response = client.post(
        "/customers",
        headers=api_headers,
        json={"name": "", "email": "not-an-email"},
    )
    assert response.status_code == 422


def test_invalid_pagination_returns_422(client, api_headers):
    response = client.get("/customers?page=0", headers=api_headers)
    assert response.status_code == 422
