<<<<<<< HEAD
"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def es_modo_mantenimiento() -> bool:
    return os.getenv("MAINTENANCE_MODE", "false").strip().lower() == "true"


class Manejador(BaseHTTPRequestHandler):
    def responder_json(self, codigo_http: int, payload: dict):
        datos = json.dumps(payload).encode("utf-8")
        self.send_response(codigo_http)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path not in ("/", "/salud"):
            self.send_error(404, "Ruta no encontrada")
            return

        if es_modo_mantenimiento():
            self.responder_json(503, {"estado": "mantenimiento"})
            return

        respuesta = {
            "aplicacion": "portal-pedidos",
            "estado": "activo",
            "version": "1.0",
        }
        self.responder_json(200, respuesta)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
=======
"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/salud"):
            self.send_error(404, "Ruta no encontrada")
            return
        respuesta = {"aplicacion": "portal-pedidos", "estado": "activo", "version": "1.0"}
        datos = json.dumps(respuesta).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
>>>>>>> origin/main
