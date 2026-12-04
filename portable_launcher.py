"""Windows portable entry point: serves the bundled UI and opens a browser."""
import socket
import threading
import time
import webbrowser

import uvicorn
import server


def choose_port() -> int:
    for port in range(5555, 5566):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No hay puertos libres entre 5555 y 5565.")


def lan_ip() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("192.0.2.1", 80))
            return sock.getsockname()[0]
        except OSError:
            return "<IP-DE-ESTE-PC>"


def main() -> None:
    port = choose_port()
    url = f"http://127.0.0.1:{port}"
    print("Spitzenlast EMS portable está iniciado.")
    print(f"Local:   {url}")
    print(f"Red LAN: http://{lan_ip()}:{port}")
    print("Cierra esta ventana para detener el servidor.")
    threading.Thread(target=lambda: (time.sleep(1.2), webbrowser.open(url)), daemon=True).start()
    uvicorn.run(server.app, host="0.0.0.0", port=port, log_level="info")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"No se pudo iniciar Spitzenlast: {exc}")
        input("Pulsa Intro para cerrar...")
