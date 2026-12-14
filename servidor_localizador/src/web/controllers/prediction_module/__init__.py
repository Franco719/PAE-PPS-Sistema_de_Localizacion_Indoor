from flask import request, jsonify, Blueprint, render_template, redirect, url_for, flash
from src.web.services.nn_service import NNService
from src.web.services.prediction_service import PredictionService
from src.web.schemas.prediction_module import prediction_schema
from src.core.models.wifi_sample import WiFiSample
from src.core.models.prediction import PredictionHistory, PredictionInput
from marshmallow import ValidationError
from datetime import datetime
from src.core.database import redis_client


bp = Blueprint("modulo_prediccion", __name__, url_prefix="/modulo_prediccion")


@bp.route('/', methods=['GET'])
def prediction_view():
    
    rooms = WiFiSample.get_rooms()
        
    return render_template("prediction.html", rooms=rooms)
    
    
@bp.route("/predecir_posicion", methods=["POST"])
def predict():

    """real_room = request.form.get("real_room")
    room_introduced = False
    
    if real_room:
        try:
            prediction_schema.load(request.form)
            room_introduced = True
        except ValidationError as err:
            for messages in err.messages.values():
                for message in messages:
                    flash(message, "error")"""
    
    nn_service = NNService()
    
    redis_records = redis_client.get_raw_reading(1)
    
    kalman_prediction = nn_service.predict_position(nodo_id=1, filter_method="Kalman", redis_records=redis_records)
    median_prediction = nn_service.predict_position(nodo_id=1, filter_method="Median", redis_records=redis_records)
    mean_prediction = nn_service.predict_position(nodo_id=1, filter_method="Mean", redis_records=redis_records)
    ninguno_prediction = nn_service.predict_position(nodo_id=1, filter_method="Ninguno", redis_records=redis_records)
    
    if kalman_prediction["prediction_success"]:
        kalman_history = PredictionService.create_prediction(
            prediction=kalman_prediction,
            nodo_id=1
        )
        kalman_prediction["history_id"] = kalman_history.id

    if median_prediction["prediction_success"]:
        median_history = PredictionService.create_prediction(
            prediction=median_prediction,
            nodo_id=1
        )
        median_prediction["history_id"] = median_history.id
    
    if mean_prediction["prediction_success"]:
        mean_history = PredictionService.create_prediction(
            prediction=mean_prediction,
            nodo_id=1
        )
        mean_prediction["history_id"] = mean_history.id
    
    if ninguno_prediction["prediction_success"]:
        ninguno_history = PredictionService.create_prediction(
            prediction=ninguno_prediction,
            nodo_id=1
        )
        ninguno_prediction["history_id"] = ninguno_history.id
        
    rooms = WiFiSample.get_rooms()
    
    return render_template(
        "prediction.html",
        kalman_prediction=kalman_prediction,
        median_prediction=median_prediction,
        mean_prediction=mean_prediction,
        ninguno_prediction=ninguno_prediction,
        rooms=rooms
    )
    
""" 
@bp.route("/introducir_sala", methods=["POST"])
def save_real_room():
    try:
        validated_data = prediction_schema.load(request.form)
    except ValidationError as err:
        for messages in err.messages.values():
            for message in messages:
                flash(message, "error")
                
        return redirect(url_for("modulo_prediccion.prediction_view"))
        
    if validated_data["kalman_prediction_id"]:
        PredictionHistory.update_real_room(validated_data["kalman_prediction_id"], validated_data["real_room"])
        
    if validated_data["median_prediction_id"]:
        PredictionHistory.update_real_room(validated_data["median_prediction_id"], validated_data["real_room"])
            
    if validated_data["mean_prediction_id"]:
        PredictionHistory.update_real_room(validated_data["mean_prediction_id"], validated_data["real_room"])
            
    if validated_data["ninguno_prediction_id"]:
        PredictionHistory.update_real_room(validated_data["ninguno_prediction_id"], validated_data["real_room"])
            
    
    return redirect(url_for("modulo_prediccion.prediction_view"))"""


@bp.route("/introducir_sala", methods=["POST"])
def save_real_room():

    real_room = request.form.get("real_room")

    # Si se ingresó una sala, validamos los datos.
    if real_room:
        try:
            validated_data = prediction_schema.load(request.form)
        except ValidationError as err:
            for messages in err.messages.values():
                for message in messages:
                    flash(message, "error")

            return redirect(url_for("modulo_prediccion.prediction_view"))

        id_fields = [
            "kalman_prediction_id",
            "median_prediction_id",
            "mean_prediction_id",
            "ninguno_prediction_id"
        ]

        for field in id_fields:
            prediction_id = validated_data.get(field)

            if prediction_id:
                PredictionHistory.update_real_room(
                    prediction_id,
                    real_room
                )

        flash("Sala real guardada correctamente.", "success")

    else:
        flash("Predicciones guardadas sin validar.", "success")

    return redirect(url_for("modulo_prediccion.prediction_view"))