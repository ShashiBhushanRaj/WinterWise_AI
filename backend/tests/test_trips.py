from datetime import date

def register_and_login(client, email):
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Winter Traveller",
            "password": "StrongPassword123!",
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "StrongPassword123!",
        },
    )

    assert login_response.status_code == 200, login_response.text

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def sample_trip():
    return {
        "title": "Himachal Winter Adventure",
        "description": "A winter trip through Himachal Pradesh.",
        "start_date": "2027-01-10",
        "end_date": "2027-01-15",
        "travellers_count": 2,
        "budget": 25000,
        "destinations": [
            {
                "name": "Manali",
                "country": "India",
                "arrival_date": "2027-01-10",
                "departure_date": "2027-01-13",
                "latitude": 32.2432,
                "longitude": 77.1892,
                "sequence": 1,
                "activities": [
                    {
                        "name": "Snow sightseeing",
                        "description": "Explore the winter landscape.",
                        "activity_date": "2027-01-11",
                        "category": "sightseeing",
                    }
                ],
            }
        ],
    }


def test_create_trip(client):
    headers = register_and_login(client, "trip1@example.com")

    response = client.post(
        "/api/v1/trips",
        json=sample_trip(),
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Himachal Winter Adventure"
    assert len(data["destinations"]) == 1
    assert data["destinations"][0]["name"] == "Manali"
    assert data["destinations"][0]["activities"][0]["name"] == (
        "Snow sightseeing"
    )


def test_list_my_trips(client):
    headers = register_and_login(client, "trip2@example.com")

    client.post("/api/v1/trips", json=sample_trip(), headers=headers)

    response = client.get("/api/v1/trips", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_single_trip(client):
    headers = register_and_login(client, "trip3@example.com")

    created = client.post(
        "/api/v1/trips",
        json=sample_trip(),
        headers=headers,
    )
    trip_id = created.json()["id"]

    response = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == trip_id


def test_update_trip(client):
    headers = register_and_login(client, "trip4@example.com")

    created = client.post(
        "/api/v1/trips",
        json=sample_trip(),
        headers=headers,
    )
    trip_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/trips/{trip_id}",
        json={"title": "Updated Winter Adventure"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Winter Adventure"


def test_delete_trip(client):
    headers = register_and_login(client, "trip5@example.com")

    created = client.post(
        "/api/v1/trips",
        json=sample_trip(),
        headers=headers,
    )
    trip_id = created.json()["id"]

    response = client.delete(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )

    assert response.status_code == 204

    check = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=headers,
    )
    assert check.status_code == 404


def test_user_cannot_access_another_users_trip(client):
    user_a_headers = register_and_login(client, "traveller_a@example.com")
    user_b_headers = register_and_login(client, "traveller_b@example.com")

    created = client.post(
        "/api/v1/trips",
        json=sample_trip(),
        headers=user_a_headers,
    )
    trip_id = created.json()["id"]

    # User B must not read User A's trip.
    read_response = client.get(
        f"/api/v1/trips/{trip_id}",
        headers=user_b_headers,
    )
    assert read_response.status_code == 404

    # User B must not update User A's trip.
    update_response = client.patch(
        f"/api/v1/trips/{trip_id}",
        json={"title": "Unauthorized change"},
        headers=user_b_headers,
    )
    assert update_response.status_code == 404

    # User B must not delete User A's trip.
    delete_response = client.delete(
        f"/api/v1/trips/{trip_id}",
        headers=user_b_headers,
    )
    assert delete_response.status_code == 404


def test_invalid_trip_dates_rejected(client):
    headers = register_and_login(client, "trip6@example.com")

    payload = sample_trip()
    payload["start_date"] = "2027-01-15"
    payload["end_date"] = "2027-01-10"

    response = client.post(
        "/api/v1/trips",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 422


def test_trip_requires_authentication(client):
    response = client.get("/api/v1/trips")

    assert response.status_code in (401, 403)