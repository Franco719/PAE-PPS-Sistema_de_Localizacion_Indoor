from src.core.database import db
from datetime import datetime


class SessionScan(db.Model):
    __tablename__ = "SessionScan"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nodo_id = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.DateTime, default=datetime.now, nullable=False)
    finish_date = db.Column(db.DateTime)
    scans = db.relationship("Scan", back_populates="session", cascade="all, delete-orphan", passive_deletes=True)
    room = db.Column(db.String(50), nullable=False)
    
    
    @classmethod
    def create_session_scan(cls, **kwargs):
        new_session_scan = cls(**kwargs)
        
        db.session.add(new_session_scan)
        db.session.commit()
        
        return new_session_scan
    
    
    @classmethod
    def close_session_scan_by_id(cls, id: int):
        session_scan = cls.query.filter_by(id=id).first()
        
        if session_scan:
            session_scan.finish_date = datetime.now()
            
        db.session.commit()
    
    
    