from sqlalchemy import func, distinct

from src.core.database import db
from src.core.models.wifi_sample import WiFiSample


class SampleStatisticsService:

    @staticmethod
    def get_room_distribution():

        scan_date = func.date_trunc(
            "second",
            WiFiSample.record_date
        )

        results = (
            db.session.query(
                WiFiSample.room,
                func.count(
                    distinct(
                        func.concat(
                            WiFiSample.nodo_id,
                            "-",
                            scan_date
                        )
                    )
                ).label("total")
            )
            .group_by(WiFiSample.room)
            .order_by(WiFiSample.room)
            .all()
        )

        total_scans = sum(
            result.total for result in results
        )

        if total_scans == 0:
            return {
                "total": 0,
                "rooms": []
            }

        rooms = [
            {
                "name": result.room,
                "count": result.total,
                "percentage": round(
                    result.total / total_scans * 100,
                    2
                )
            }
            for result in results
        ]

        return {
            "total": total_scans,
            "rooms": rooms
        }