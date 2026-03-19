import os
import json


BASE_STORAGE = "/app/storage/predictions"


class StorageService:

    @staticmethod
    def save_prediction_asset(prediction_id, data: dict):

        folder = os.path.join(BASE_STORAGE, str(prediction_id))
        os.makedirs(folder, exist_ok=True)

        file_path = os.path.join(folder, "result.json")

        with open(file_path, "w") as f:
            json.dump(data, f)

        return file_path