import json
import time
import logging
from collections import deque

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class ResilientSystem:
    def __init__(self):
        # Estado inicial
        self.level = 1  # 1: Full, 2: Degradado, 3: Mínimo
        self.history = deque()  # Guarda tuplas de (timestamp, hubo_error)
        
        # Parámetros de resiliencia
        self.window_size_seconds = 20  # Ventana de tiempo a evaluar (20 segundos)
        self.threshold_degraded = 0.25 # Si > 25% de errores en la ventana, pasa a Nivel 2
        self.threshold_minimum = 0.50  # Si > 50% de errores en la ventana, pasa a Nivel 3

    def record_and_evaluate(self, is_error: bool):
        now = time.time()
        self.history.append((now, is_error))
        self._evaluate_health(now)

    def _evaluate_health(self, now: float):
        # Limpiar el historial para que solo evalúe los últimos N segundos (window_size_seconds)
        while self.history and self.history[0][0] < now - self.window_size_seconds:
            self.history.popleft()

        if not self.history:
            self._transition_to(1)
            return

        total_requests = len(self.history)
        error_requests = sum(1 for _, err in self.history if err)
        error_rate = error_requests / total_requests

        if error_rate >= self.threshold_minimum:
            self._transition_to(3)
        elif error_rate >= self.threshold_degraded:
            self._transition_to(2)
        else:
            self._transition_to(1)

    def _transition_to(self, new_level: int):
        if self.level != new_level:
            logger.info(f"⚠️ CAMBIO DE ESTADO: Nivel {self.level} -> Nivel {new_level}")
            self.level = new_level

    def handle_request(self, payload: dict):
        # 1. Monitorear e identificar errores simulados por la petición
        is_error = payload.get("error", False)
        self.record_and_evaluate(is_error)

        # 2. Responder según el formato requerido por API Gateway (statusCode, headers, body estricto en string)
        if self.level == 1:
            if is_error:
                return {
                    "statusCode": 500,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"status": "error", "message": "Fallo interno en procesamiento complejo.", "level": 1})
                }
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "status": "success", 
                    "level": 1,
                    "message": "Nivel 1 (Full): Todas las capacidades activas."
                })
            }

        elif self.level == 2:
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "status": "degraded", 
                    "level": 2,
                    "message": "Nivel 2 (Degradado): Capacidades limitadas. Solo servicios esenciales."
                })
            }

        elif self.level == 3:
            return {
                "statusCode": 503, # 503 para Service Unavailable / Mantenimiento
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "status": "maintenance", 
                    "level": 3,
                    "message": "Nivel 3 (Mínimo): Sistema en mantenimiento para recuperación. Intente más tarde."
                })
            }

# ATENCIÓN: Se inicializa la instancia global *fuera* del lambda_handler.
# Las funciones Lambda mantienen un contenedor persistente (Warm Start) entre invocaciones muy seguidas.
# Dado que el script de pruebas (reto3.js) hace 1 petición cada 3 segundos con 1 solo "VU" (Virtual User), 
# AWS va a reutilizar el MISMO contenedor, por lo que el estado (self.history y self.level) se mantendrá en memoria.
system = ResilientSystem()

def lambda_handler(event, context):
    logger.info(f"Evento crudo recibido: {json.dumps(event)}")
    
    payload = {}
    
    # Procesamiento del evento provisto por el API Gateway (Proxy Integration)
    if 'body' in event and event['body']:
        body_str = event['body']
        # Si el body está codificado o en formato cadena de texto por API Gateway
        if isinstance(body_str, str):
            try:
                payload = json.loads(body_str)
            except Exception as e:
                logger.error(f"Error parseando el body de API Gateway: {e}")
                payload = {}
        else:
            payload = body_str
    else:
        # En caso de que se invoque de prueba desde la consola y el evento sea directo el payload
        payload = event
        
    logger.info(f"Payload final extraído: {json.dumps(payload)}")
    
    response = system.handle_request(payload)
    
    return response

