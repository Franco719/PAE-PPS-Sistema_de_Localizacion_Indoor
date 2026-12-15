from src.core.database import db
from src.core.models.session_scan import SessionScan
from datetime import datetime


class Scan(db.Model):
    __tablename__ = "Scan"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nodo_id = db.Column(db.Integer, nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey("SessionScan.id", ondelete="CASCADE"),nullable=False)
    record_date = db.Column(db.DateTime, nullable=False)
    session = db.relationship("SessionScan", back_populates="scans")
    samples = db.relationship("WiFiSample", back_populates="scan",cascade="all, delete-orphan",passive_deletes=True)
    record_date = db.Column(db.DateTime, default=datetime.now)
    room = db.Column(db.String(50), nullable=False)
    
    
    @classmethod
    def create_scan(cls, **kwargs):
        new_scan = cls(**kwargs)
        
        db.session.add(new_scan)
        db.session.flush() # Hago un flush (que hace un guardado pero no una escritura final) para obtener un id, y se commitea cuando se escriban todas las muestras en la API
        
        return new_scan