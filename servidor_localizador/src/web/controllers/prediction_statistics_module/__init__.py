from flask import Blueprint, render_template, request
from src.web.services.prediction_statistics_service import PredictionStatisticsService


bp = Blueprint("estadisticas_predicciones", __name__, url_prefix="/estadisticas_predicciones")


@bp.route("/", methods=["GET"])
def statistics_view():

    filter_method = request.args.get("filter_method")

    valid_methods = ["Kalman", "Mean", "Median", "Ninguno"]

    if filter_method not in valid_methods:
        filter_method = None

    statistics = PredictionStatisticsService.get_dashboard_statistics(
        filter_method
    )

    return render_template(
        "statistics.html",
        statistics=statistics,
        selected_filter=filter_method,
        filter_methods=valid_methods
    )