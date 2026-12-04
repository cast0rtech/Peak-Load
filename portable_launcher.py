"""Windows portable entry point: serves the bundled UI and opens a browser."""
import socket
import ipaddress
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


def lan_ips() -> list[str]:
    addresses = set()
    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = item[4][0]
            parsed = ipaddress.ip_address(ip)
            if not parsed.is_loopback and not parsed.is_link_local:
                addresses.add(ip)
    except OSError:
        pass
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("192.0.2.1", 80))
            ip = sock.getsockname()[0]
            parsed = ipaddress.ip_address(ip)
            if not parsed.is_loopback and not parsed.is_link_local:
                addresses.add(ip)
        except OSError:
            pass
    return sorted(addresses)


def main() -> None:
    port = choose_port()
    url = f"http://127.0.0.1:{port}"
    print("Spitzenlast EMS portable está iniciado.")
    print(f"Local:   {url}")
    ips = lan_ips()
    if ips:
        for ip in ips:
            print(f"Desde otro PC: http://{ip}:{port}")
    else:
        print("No pude detectar la IP LAN; ejecuta ipconfig en este PC.")
    print(f"Puerto TCP usado: {port} (5555-5565)")
    print("Si otro PC no conecta, ejecuta allow_firewall.bat como administrador.")
    print("Cierra esta ventana para detener el servidor.")
    threading.Thread(target=lambda: (time.sleep(1.2), webbrowser.open(url)), daemon=True).start()
    uvicorn.run(server.app, host="0.0.0.0", port=port, log_level="info")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"No se pudo iniciar Spitzenlast: {exc}")
        input("Pulsa Intro para cerrar...")
