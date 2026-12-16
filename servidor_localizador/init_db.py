from app import create_app
from src.core.database import db

# Importar los modelos para registrarlos en SQLAlchemy
from src.core.models.kalman_state import KalmanState
from src.core.models.nn_training import Training, TrainingState
from src.core.models.prediction import PredictionHistory, PredictionInput, PredictionInputDetail
from src.core.models.scan import Scan
from src.core.models.session_scan import SessionScan
from src.core.models.wifi_sample import WiFiSample

app = create_app(env="production")

with app.app_context():
    db.create_all()
    print("Tablas creadas correctamente.")