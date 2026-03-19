from fastapi.testclient import TestClient
from uuid import uuid4

from app.main import app


client = TestClient(app)


# ---------- CREATE REGION ----------

def test_create_region_api():
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9],
                ]
            ],
        }
    }

    response = client.post("/api/regions", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["success"] is True
    assert "id" in data["data"]
    assert data["data"]["area_km2"] > 0


# ---------- CREATE INVALID REGION ----------

def test_create_invalid_region():
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [0, 0],
                    [1, 1],
                    [1, 0],
                    [0, 1],
                    [0, 0],
                ]
            ],
        }
    }

    response = client.post("/api/regions", json=payload)

    assert response.status_code == 400

    data = response.json()

    assert data["success"] is False


# ---------- GET REGION BY ID ----------

def test_get_region_by_id():
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9],
                ]
            ],
        }
    }

    create_resp = client.post("/api/regions", json=payload)
    region_id = create_resp.json()["data"]["id"]

    response = client.get(f"/api/regions/{region_id}")

    assert response.status_code == 200
    assert response.json()["success"] is True


# ---------- GET NON EXISTENT ----------

def test_get_region_not_found():
    response = client.get(f"/api/regions/{uuid4()}")

    assert response.status_code == 404

    data = response.json()
    assert data["success"] is False


# ---------- LIST REGIONS ----------

def test_list_regions():
    response = client.get("/api/regions")

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert isinstance(data["data"], list)
