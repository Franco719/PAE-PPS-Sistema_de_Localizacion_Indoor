import os

# Configuración del servidor web
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("PORT", os.getenv("FLASK_PORT", 5000)))

# Configuración de bases de datos
REDIS_URL = os.getenv("REDIS_URL")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Parámetros del localizador
MAX_REDES_MUESTREO = int(os.getenv("MAX_REDES_MUESTREO", 10))