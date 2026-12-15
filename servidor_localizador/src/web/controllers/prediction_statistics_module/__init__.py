from flask import Blueprint, render_template
from src.web.services.prediction_statistics_service import PredictionStatisticsService


bp = Blueprint("estadisticas_predicciones", __name__,url_prefix="/estadisticas_predicciones")


@bp.route("/", methods=["GET"])
def statistics_view():

    statistics = (
        PredictionStatisticsService.get_dashboard_statistics()
    )

    return render_template(
        "statistics.html",
        statistics=statistics
    )