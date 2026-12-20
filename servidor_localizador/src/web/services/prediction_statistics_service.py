from sqlalchemy import func, case

from src.core.database import db
from src.core.models.prediction import PredictionHistory


class PredictionStatisticsService:
    
    @staticmethod
    def _apply_filter(query, filter_method):
        if filter_method is not None:
            query = query.filter(
                PredictionHistory.filter_method == filter_method
            )

        return query

    @staticmethod
    def _percentage(value, total):
        if total == 0:
            return 0.0
        return round((value / total) * 100, 2)

    @classmethod
    def get_general_statistics(cls, filter_method=None):

        query = db.session.query(
            func.count(PredictionHistory.id).label("total"),
            func.sum(
                case(
                    (PredictionHistory.real_room.isnot(None), 1),
                    else_=0
                )
            ).label("validated"),
            func.sum(
                case(
                    (
                        PredictionHistory.real_room.isnot(None)
                        & (
                            PredictionHistory.predicted_room
                            == PredictionHistory.real_room
                        ),
                        1
                    ),
                    else_=0
                )
            ).label("correct")
        )

        query = cls._apply_filter(query, filter_method)

        result = query.one()

        total = result.total or 0
        validated = result.validated or 0
        correct = result.correct or 0

        incorrect = validated - correct
        pending = total - validated

        return {
            "total": total,
            "validated": validated,
            "pending": pending,
            "correct": correct,
            "incorrect": incorrect,
            "validation_percentage": cls._percentage(validated, total),
            "accuracy": cls._percentage(correct, validated),
            "error_rate": cls._percentage(incorrect, validated)
        }

    @classmethod
    def get_filter_comparison(cls):
        results = db.session.query(
            PredictionHistory.filter_method,
            func.count(PredictionHistory.id).label("total"),
            func.sum(
                case(
                    (PredictionHistory.real_room.isnot(None), 1),
                    else_=0
                )
            ).label("validated"),
            func.sum(
                case(
                    (
                        (
                            PredictionHistory.real_room.isnot(None)
                        ) & (
                            PredictionHistory.predicted_room
                            == PredictionHistory.real_room
                        ),
                        1
                    ),
                    else_=0
                )
            ).label("correct")
        ).group_by(
            PredictionHistory.filter_method
        ).all()

        comparison = []

        for row in results:
            total = row.total or 0
            validated = row.validated or 0
            correct = row.correct or 0
            incorrect = validated - correct

            comparison.append({
                "filter_method": row.filter_method,
                "total": total,
                "validated": validated,
                "correct": correct,
                "incorrect": incorrect,
                "accuracy": cls._percentage(correct, validated),
                "error_rate": cls._percentage(incorrect, validated)
            })

        return comparison

    @classmethod
    def get_room_statistics(cls, filter_method=None):

        query = db.session.query(
            PredictionHistory.real_room,
            func.count(PredictionHistory.id).label("total"),
            func.sum(
                case(
                    (
                        PredictionHistory.predicted_room
                        == PredictionHistory.real_room,
                        1
                    ),
                    else_=0
                )
            ).label("correct")
        ).filter(
            PredictionHistory.real_room.isnot(None)
        )

        query = cls._apply_filter(query, filter_method)

        results = query.group_by(
            PredictionHistory.real_room
        ).all()

        statistics = []

        for row in results:
            total = row.total or 0
            correct = row.correct or 0
            incorrect = total - correct

            statistics.append({
                "room": row.real_room,
                "total": total,
                "correct": correct,
                "incorrect": incorrect,
                "accuracy": cls._percentage(correct, total)
            })

        return statistics

    @classmethod
    def get_confusion_matrix(cls, filter_method=None):

        query = db.session.query(
            PredictionHistory.real_room,
            PredictionHistory.predicted_room,
            func.count(PredictionHistory.id).label("total")
        ).filter(
            PredictionHistory.real_room.isnot(None),
            PredictionHistory.predicted_room.isnot(None)
        )

        query = cls._apply_filter(query, filter_method)

        results = query.group_by(
            PredictionHistory.real_room,
            PredictionHistory.predicted_room
        ).order_by(
            PredictionHistory.real_room,
            PredictionHistory.predicted_room
        ).all()

        return [
            {
                "real_room": row.real_room,
                "predicted_room": row.predicted_room,
                "total": row.total
            }
            for row in results
        ]

    @classmethod
    def get_daily_statistics(cls, filter_method=None):

        query = db.session.query(
            func.date(PredictionHistory.prediction_date).label("date"),
            func.count(PredictionHistory.id).label("total"),
            func.sum(
                case(
                    (PredictionHistory.real_room.isnot(None), 1),
                    else_=0
                )
            ).label("validated"),
            func.sum(
                case(
                    (
                        (
                            PredictionHistory.real_room.isnot(None)
                        ) & (
                            PredictionHistory.predicted_room
                            == PredictionHistory.real_room
                        ),
                        1
                    ),
                    else_=0
                )
            ).label("correct")
        )

        query = cls._apply_filter(query, filter_method)

        results = query.group_by(
            func.date(PredictionHistory.prediction_date)
        ).order_by(
            func.date(PredictionHistory.prediction_date)
        ).all()

        return [
            {
                "date": row.date.isoformat(),
                "total": row.total or 0,
                "validated": row.validated or 0,
                "correct": row.correct or 0,
                "incorrect": (row.validated or 0) - (row.correct or 0)
            }
            for row in results
        ]

    @classmethod
    def get_dashboard_statistics(cls, filter_method=None):
        return {
            "general": cls.get_general_statistics(filter_method),
            "filters": cls.get_filter_comparison(),
            "rooms": cls.get_room_statistics(filter_method),
            "confusion_matrix": cls.get_confusion_matrix(filter_method),
            "daily": cls.get_daily_statistics(filter_method)
        }