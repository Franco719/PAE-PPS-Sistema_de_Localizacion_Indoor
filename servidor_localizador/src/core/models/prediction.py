from src.core.database import db
from src.web.services.nn_service import NNService
from datetime import datetime


class PredictionHistory(db.Model):
    __tablename__ = "PredictionHistory"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    training_id = db.Column(db.Integer, db.ForeignKey("Training.id"), nullable=False)
    filter_method = db.Column(db.String(32), nullable=False)
    predicted_room = db.Column(db.String(32), nullable=True)
    real_room = db.Column(db.String(32), nullable=True)
    validation_date = db.Column(db.DateTime, nullable=True)
    prediction_date = db.Column(db.DateTime, nullable=False)
    prediction_success = db.Column(db.Boolean, nullable=False)
    errors = db.Column(db.Text, nullable=True)
    input_id = db.Column(db.Integer, db.ForeignKey("PredictionInput.id"), nullable=False, unique=True)
    input = db.relationship("PredictionInput", back_populates="prediction")   
    
    
    @classmethod
    def update_real_room(cls, prediction_id: int, room: str):
        prediction = db.session.get(cls, prediction_id)

        if prediction and not prediction.real_room:
            prediction.real_room = room
            prediction.validation_date = datetime.now()
            db.session.commit()
    
    
class PredictionInput(db.Model):
    __tablename__ = "PredictionInput"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nodo_id = db.Column(db.Integer, nullable=False)
    scan_date = db.Column(db.DateTime, nullable=False)
    prediction = db.relationship(
        "PredictionHistory",
        back_populates="input",
        uselist=False
    )
    details = db.relationship("PredictionInputDetail", backref="prediction_input", cascade="all, delete-orphan")   
    
    
class PredictionInputDetail(db.Model):
    __tablename__ = "PredictionInputDetail"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    input_id = db.Column(db.Integer, db.ForeignKey("PredictionInput.id"), nullable=False)
    bssid = db.Column(db.String(50), nullable=False)
    rssi_raw = db.Column(db.Integer, nullable=False)