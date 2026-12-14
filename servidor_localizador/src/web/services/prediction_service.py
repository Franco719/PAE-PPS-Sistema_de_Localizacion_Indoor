from src.core.database import db
from src.core.models.prediction import (
    PredictionHistory,
    PredictionInput,
    PredictionInputDetail
)
from datetime import datetime


class PredictionService:

    @staticmethod
    def create_prediction(prediction, nodo_id, real_room = None):
        try:
            prediction_input = PredictionInput(
                nodo_id=nodo_id,
                scan_date=prediction.get("scan_date"),
                details=[
                    PredictionInputDetail(
                        bssid=bssid,
                        rssi_raw=rssi
                    )
                    for bssid, rssi in prediction["input"].items()
                ]
            )

            history = PredictionHistory(
                training_id=prediction["training_id"],
                filter_method=prediction["filter_method"],
                predicted_room=prediction.get("predicted_room"),
                real_room=real_room if prediction["prediction_success"] else None,
                validation_date=(
                    datetime.now()
                    if real_room and prediction["prediction_success"]
                    else None
                ),
                prediction_date=prediction["prediction_date"],
                prediction_success=prediction["prediction_success"],
                errors=prediction.get("errors"),
                input=prediction_input
            )

            db.session.add(history)
            db.session.commit()

            return history

        except Exception:
            db.session.rollback()
            raise