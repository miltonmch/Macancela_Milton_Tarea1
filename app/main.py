"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


def es_modo_mantenimiento() -> bool:
    return os.getenv("MAINTENANCE_MODE", "false").strip().lower() == "true"


def version_app() -> str:
    return os.getenv("APP_VERSION", "1.0").strip()


def limite_pedidos_por_defecto(version: str) -> int:
    return 10 if version == "1.0" else 20


def obtener_limite_pedidos(version: str) -> int:
    raw = os.getenv("LIMITE_PEDIDOS")
    if raw is not None and raw.strip() != "":
        try:
            valor = int(raw.strip())
            if valor >= 0:
                return valor
        except ValueError:
            pass
    return limite_pedidos_por_defecto(version)


class Manejador(BaseHTTPRequestHandler):
    def responder_json(self, codigo_http: int, payload: dict):
        datos = json.dumps(payload).encode("utf-8")
        self.send_response(codigo_http)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        ruta = self.path.split("?", 1)[0]
        if ruta not in ("/", "/salud", "/pedidos/limite"):
            self.send_error(404, "Ruta no encontrada")
            return

        if es_modo_mantenimiento():
            self.responder_json(503, {"estado": "mantenimiento"})
            return

        version = version_app()

        if ruta == "/pedidos/limite":
            self.responder_json(
                200,
                {
                    "aplicacion": "portal-pedidos",
                    "version": version,
                    "limite_pedidos": obtener_limite_pedidos(version),
                    "modo_mantenimiento": False,
                },
            )
            return

        respuesta = {
            "aplicacion": "portal-pedidos",
            "estado": "activo",
            "version": version,
        }
        self.responder_json(200, respuesta)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()