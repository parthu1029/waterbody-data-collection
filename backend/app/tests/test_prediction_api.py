from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


# ------------------------------------------------
# helper: create region first (prediction needs it)
# ------------------------------------------------
def create_region():
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [[
                [77.5, 12.9],
                [77.6, 12.9],
                [77.6, 13.0],
                [77.5, 13.0],
                [77.5, 12.9],
            ]]
        }
    }

    resp = client.post("/api/regions", json=payload)
    return resp.json()["data"]["id"]


# ------------------------------------------------
# TEST CREATE PREDICTION
# ------------------------------------------------
def test_create_prediction():

    region_id = create_region()

    payload = {
        "region_id": region_id,
        "model_name": "mock_unet",
        "model_version": "v1",
    }

    response = client.post("/api/predictions", json=payload)

    assert response.status_code == 201

    data = response.json()
    assert data["success"] is True
    assert data["data"]["status"] in ["completed", "failed"]


# ------------------------------------------------
# TEST GET PREDICTION
# ------------------------------------------------
def test_get_prediction():

    region_id = create_region()

    create_resp = client.post("/api/predictions", json={
        "region_id": region_id,
        "model_name": "mock_unet",
        "model_version": "v1",
    })

    prediction_id = create_resp.json()["data"]["id"]

    response = client.get(f"/api/predictions/{prediction_id}")

    assert response.status_code == 200
    assert response.json()["success"] is True


# ------------------------------------------------
# TEST SAVE RESULT
# ------------------------------------------------
def test_save_prediction():

    region_id = create_region()

    create_resp = client.post("/api/predictions", json={
        "region_id": region_id,
        "model_name": "mock_unet",
        "model_version": "v1",
    })

    prediction_id = create_resp.json()["data"]["id"]

    save_resp = client.post(
        f"/api/predictions/{prediction_id}/save",
        json={
            "result_data": {
                "mask": "test",
                "confidence": 0.95,
            }
        },
    )

    assert save_resp.status_code == 200

    data = save_resp.json()

    assert data["success"] is True
    assert data["data"]["is_saved"] is True


# ------------------------------------------------
# TEST INVALID PREDICTION PAYLOAD
# ------------------------------------------------
def test_prediction_validation():

    response = client.post("/api/predictions", json={
        "region_id": "invalid",
        "model_name": "",
        "model_version": "v1",
    })

    assert response.status_code == 422


# ------------------------------------------------
# TEST NOT FOUND
# ------------------------------------------------
def test_prediction_not_found():

    response = client.get(
        "/api/predictions/11111111-1111-1111-1111-111111111111"
    )

    assert response.status_code == 404
