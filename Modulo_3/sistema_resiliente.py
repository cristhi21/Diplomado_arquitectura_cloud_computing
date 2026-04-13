import time
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from collections import deque

# Configuración de logs para ver las transiciones en consola
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Sistema Resiliente Adaptativo")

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
        """Registra la petición y evalúa la salud del sistema"""
        now = time.time()
        self.history.append((now, is_error))
        self._evaluate_health(now)

    def _evaluate_health(self, now: float):
        """Calcula el porcentaje de errores y ajusta el nivel del sistema según los umbrales"""
        # Limpiar historial viejo que ya pasó de la ventana de tiempo
        while self.history and self.history[0][0] < now - self.window_size_seconds:
            self.history.popleft()

        if not self.history:
            self._transition_to(1)
            return

        total_requests = len(self.history)
        error_requests = sum(1 for _, err in self.history if err)
        error_rate = error_requests / total_requests

        # Evaluación de los niveles de forma progresiva
        if error_rate >= self.threshold_minimum:
            self._transition_to(3) # Muchos errores, estado crítico
        elif error_rate >= self.threshold_degraded:
            self._transition_to(2) # Algunos errores, estado degradado
        else:
            self._transition_to(1) # Saludable, recuperación automática

    def _transition_to(self, new_level: int):
        """Realiza la transición de estado si es necesario y avisa por log"""
        if self.level != new_level:
            logger.info(f"⚠️ CAMBIO DE ESTADO: Nivel {self.level} -> Nivel {new_level}")
            self.level = new_level

    def handle_request(self, payload: dict):
        """Procesa la petición y responde de acuerdo al nivel del sistema"""
        
        # 1. Monitorear e identificar errores simulados por la petición
        is_error = payload.get("error", False)
        self.record_and_evaluate(is_error)

        # 2. Responder según el nivel actual de resiliencia
        if self.level == 1:
            # Nivel 1 (full): todas las capacidades activas
            if is_error:
                # Simulamos un fallo del sistema (que desencadenó el error)
                return JSONResponse(
                    status_code=500, 
                    content={"status": "error", "message": "Fallo interno en procesamiento complejo."}
                )
            return JSONResponse(
                status_code=200, 
                content={
                    "status": "success", 
                    "level": 1,
                    "message": "Nivel 1 (Full): Todas las capacidades activas.",
                    "data": {"payload_recibido": payload.get("message")}
                }
            )

        elif self.level == 2:
            # Nivel 2 (degradado): prioriza los servicios esenciales, deshabilita procesos pesados
            return JSONResponse(
                status_code=200, 
                content={
                    "status": "degraded", 
                    "level": 2,
                    "message": "Nivel 2 (Degradado): Capacidades limitadas. Solo servicios esenciales."
                }
            )

        elif self.level == 3:
            # Nivel 3 (mínimo): mensaje de mantenimiento para evitar caída total 
            return JSONResponse(
                status_code=503, 
                content={
                    "status": "maintenance", 
                    "level": 3,
                    "message": "Nivel 3 (Mínimo): Sistema en mantenimiento para recuperación. Intente más tarde."
                }
            )

# Instancia global del sistema
system = ResilientSystem()

@app.post("/prod/service-api")
async def service_api(request: Request):
    """
    Endpoint que recibe las peticiones de k6 (reto3.js).
    """
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    
    return system.handle_request(payload)

if __name__ == "__main__":
    import uvicorn
    # Para arrancar el servidor: python sistema_resiliente.py
    uvicorn.run(app, host="0.0.0.0", port=8000)
