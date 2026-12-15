from flask import Blueprint, render_template, jsonify, request
from sqlalchemy import func
from src.core.database.redis_client import db as redis_db
from src.core.database import db
from src.core.models.session_scan import SessionScan
from src.core.models.scan import Scan
from src.core.models.wifi_sample import WiFiSample

bp = Blueprint("modulo_gestion_muestras", __name__, url_prefix="/gestion-muestras")


def get_pagination():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    page = max(page, 1)
    per_page = min(max(per_page, 1), 50)

    return page, per_page


def pagination_metadata(page, per_page, total):
    return {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page,
        "has_next": page * per_page < total,
        "has_previous": page > 1
    }


@bp.route("/", methods=["GET"])
def management_view():
    return render_template("sample_management.html")


@bp.route("/sessions", methods=["GET"])
def get_sessions():
    page, per_page = get_pagination()

    total = db.session.query(func.count(SessionScan.id)).scalar()

    results = (
        db.session.query(
            SessionScan,
            func.count(func.distinct(Scan.id)).label("scan_count"),
            func.count(WiFiSample.id).label("sample_count")
        )
        .outerjoin(Scan, Scan.session_id == SessionScan.id)
        .outerjoin(WiFiSample, WiFiSample.scan_id == Scan.id)
        .group_by(SessionScan.id)
        .order_by(SessionScan.start_date.desc(), SessionScan.id.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    sessions = [
        {
            "id": session.id,
            "nodo_id": session.nodo_id,
            "room": session.room,
            "start_date": session.start_date.isoformat() if session.start_date else None,
            "finish_date": session.finish_date.isoformat() if session.finish_date else None,
            "scan_count": scan_count,
            "sample_count": sample_count
        }
        for session, scan_count, sample_count in results
    ]

    return jsonify({
        "items": sessions,
        **pagination_metadata(page, per_page, total)
    })


@bp.route("/sessions/<int:session_id>/scans", methods=["GET"])
def get_session_scans(session_id):
    page, per_page = get_pagination()

    session_exists = db.session.get(SessionScan, session_id)

    if not session_exists:
        return jsonify({"error": "La sesión no existe."}), 404

    total = (
        db.session.query(func.count(Scan.id))
        .filter(Scan.session_id == session_id)
        .scalar()
    )

    results = (
        db.session.query(
            Scan,
            func.count(WiFiSample.id).label("sample_count")
        )
        .outerjoin(WiFiSample, WiFiSample.scan_id == Scan.id)
        .filter(Scan.session_id == session_id)
        .group_by(Scan.id)
        .order_by(Scan.record_date.desc(), Scan.id.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    scans = [
        {
            "id": scan.id,
            "nodo_id": scan.nodo_id,
            "room": scan.room,
            "record_date": scan.record_date.isoformat() if scan.record_date else None,
            "sample_count": sample_count
        }
        for scan, sample_count in results
    ]

    return jsonify({
        "items": scans,
        **pagination_metadata(page, per_page, total)
    })


@bp.route("/scans/<int:scan_id>/samples", methods=["GET"])
def get_scan_samples(scan_id):
    page, per_page = get_pagination()

    scan_exists = db.session.get(Scan, scan_id)

    if not scan_exists:
        return jsonify({"error": "El escaneo no existe."}), 404

    query = WiFiSample.query.filter_by(scan_id=scan_id)

    total = query.count()

    samples = (
        query
        .order_by(WiFiSample.id)
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    items = [
        {
            "id": sample.id,
            "bssid": sample.bssid,
            "ssid": sample.ssid,
            "rssi_raw": sample.rssi_raw,
            "rssi_kalman_filtered": sample.rssi_kalman_filtered,
            "rssi_median_filtered": sample.rssi_median_filtered,
            "rssi_mean_filtered": sample.rssi_mean_filtered,
            "record_date": sample.record_date.isoformat() if sample.record_date else None
        }
        for sample in samples
    ]

    return jsonify({
        "items": items,
        **pagination_metadata(page, per_page, total)
    })


@bp.route("/sessions/<int:session_id>", methods=["DELETE"])
def delete_session(session_id):
    session = db.session.get(SessionScan, session_id)

    if not session:
        return jsonify({"error": "La sesión no existe."}), 404
    
    active_session_id = redis_db.get("Session_ID")

    if active_session_id and int(active_session_id) == session_id:
        return jsonify({
            "error": "No se puede eliminar una sesión que está en curso."
        }), 409

    try:
        db.session.delete(session)
        db.session.commit()

        return jsonify({
            "message": "Sesión y sus datos asociados eliminados correctamente."
        })

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se pudo eliminar la sesión."
        }), 500


@bp.route("/scans/<int:scan_id>", methods=["DELETE"])
def delete_scan(scan_id):
    scan = db.session.get(Scan, scan_id)

    if not scan:
        return jsonify({"error": "El escaneo no existe."}), 404

    try:
        db.session.delete(scan)
        db.session.commit()

        return jsonify({
            "message": "Escaneo y sus muestras eliminados correctamente."
        })

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "No se pudo eliminar el escaneo."
        }), 500