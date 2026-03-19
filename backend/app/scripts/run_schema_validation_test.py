from pydantic import ValidationError
from app.schemas.region import RegionCreate


def run_test():
    print("🧪 Testing Pydantic Schema Validation (Phase 3.1)")
    print("-" * 50)

    # ✅ Valid payload
    valid_payload = {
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

    try:
        RegionCreate(**valid_payload)
        print("✅ Valid payload accepted")
    except ValidationError as e:
        print("❌ Valid payload rejected:", e)

    # ❌ Invalid (ring not closed)
    invalid_payload_1 = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                ]
            ],
        }
    }

    try:
        RegionCreate(**invalid_payload_1)
        print("❌ Invalid payload (not closed) was accepted")
    except ValidationError:
        print("✅ Rejected unclosed polygon")

    # ❌ Invalid (bad latitude)
    invalid_payload_2 = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 200.0],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 200.0],
                ]
            ],
        }
    }

    try:
        RegionCreate(**invalid_payload_2)
        print("❌ Invalid payload (bad lat) was accepted")
    except ValidationError:
        print("✅ Rejected invalid latitude")

    print("-" * 50)
    print("Phase 3.1 Schema Validation Test Complete")


if __name__ == "__main__":
    run_test()
