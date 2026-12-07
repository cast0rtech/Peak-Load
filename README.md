# Spitzenlast · Janitza UMG 96RM-E

## Español

Aplicación local y self-hosted para monitorizar analizadores Janitza UMG 96RM-E por Modbus TCP. La interfaz usa React, Vite y Tailwind CSS; el backend usa FastAPI, pymodbus asíncrono, SQLite y WebSockets. No depende de CDN ni de servicios cloud. Una vez preparadas las dependencias, funciona sin Internet.

### Requisitos e inicio en Windows

1. Instala Node.js 20 o posterior y Python 3.11 o posterior.
2. Prepara las dependencias una vez con `setup.bat`. También puedes ejecutar `npm install`, `python -m pip install -r requirements.txt` y `npm run build`.
3. Arranca con `start.bat`.
4. Abre la URL `Local` desde el propio equipo o la URL `Network` impresa por `start.bat` desde otro ordenador de la LAN. Se usa el puerto 5555 o el siguiente disponible hasta 5565.

También hay una versión portable en Windows: extrae `release/Spitzenlast-Portable.zip` y ejecuta `Spitzenlast/Spitzenlast.exe`. No requiere instalar Python ni Node.js en el PC de destino; el archivo completo está en la carpeta `release`. La carpeta `data` se crea junto al ejecutable en el primer inicio. Para reconstruir el paquete desde el código fuente, ejecuta `build_portable.bat` en un equipo con Node.js, Python y PyInstaller. El mismo proceso genera `release/Spitzenlast-Patch.zip` para actualizar instalaciones portables existentes: extrae el parche junto a `Spitzenlast.exe` y ejecuta `apply_patch.bat`; `data` se conserva.

Para instalar una actualización en otro PC sin extraer manualmente el parche, compila `release/Spitzenlast-Update-Installer.exe` con `build_update_installer.bat`, copia ese único EXE al PC destino, ejecútalo y elige la carpeta portable de Spitzenlast. El instalador empaqueta el parche y conserva los datos locales.

La preparación inicial descarga paquetes. Para un entorno aislado, prepara los paquetes/ruedas en un equipo con acceso y cópialos al equipo de operación. El servicio escucha en todas las interfaces IPv4, empezando por el puerto **5555** (selecciona automáticamente el siguiente puerto libre hasta 5565 si está ocupado). Desde otros equipos usa la URL `Network` que imprime el script y permite ese puerto TCP entrante en el perfil privado del Firewall de Windows. No hay autenticación: limita el acceso a una LAN de confianza. Las conexiones Modbus salientes usan el puerto de cada contador (502 por defecto).

### Uso

- El modo de simulación se ha retirado: todas las lecturas proceden del polling Modbus TCP real. Si un dispositivo no responde, aparece offline y no se generan valores de muestra.
- Cambia el idioma de la interfaz entre alemán, inglés y español. La preferencia se conserva en el navegador y en el backend.
- Ajusta el sondeo entre 0,5 y 60 segundos.
- Carga un CSV de contadores y exporta la lista activa desde el menú.
- Sube un plano PNG, JPG o SVG. Usa el botón de ampliar para verlo a pantalla completa sin deformar su proporción. Al cargar un plano nuevo, las demás sesiones abiertas lo reciben automáticamente. Activa **Mover pines**, arrastra los contadores y suelta para guardar sus coordenadas en `data/devices_active.csv`.
- En el plano de ejemplo “Skizze Dashboard”, las líneas rojas muestran un flujo animado cuando el contador correspondiente está online.
- Abre o exporta el registro de picos y desconexiones desde el menú. Las cabeceras y estados del CSV siguen el idioma seleccionado.

### CSV de contadores y Modbus

El CSV debe estar codificado en UTF-8 y tener las columnas `id`, `name`, `ip`, `port`, `unit_id`, `pos_x`, `pos_y`. Se admite coma o punto y coma. El ejemplo completo está en [devices_sample.csv](devices_sample.csv); también se explica en [example.md](example.md) y [guia.md](guia.md). La configuración real de planta debe mantenerse local y fuera del control de versiones.

El colector lee tres Float32 IEEE-754 big-endian ABCD mediante Modbus FC03: L1 en 19012 (`0x4A44`), L2 en 19014 (`0x4A46`) y L3 en 19016 (`0x4A48`). Muestra el máximo instantáneo y su fase. Registra cambios de pico/fase y transiciones offline en `data/ems.sqlite3`. La aplicación solo lee registros; no escribe consignas ni controla salidas.

Los colores de carga son cian/azul por debajo de 250 A, violeta desde 250 A y rojo desde 280 A. El plano y los pines son visualización; no representan una función de control.

### Desarrollo

En una terminal ejecuta `npm run dev -- --host 0.0.0.0`; en otra, `python -m uvicorn server:app --reload --host 0.0.0.0 --port 5555`. Vite usa el puerto 5173 y reenvía API/WebSockets al backend en 5555.

## English

Local, self-hosted monitoring for Janitza UMG 96RM-E analyzers over Modbus TCP. The UI uses React, Vite, and Tailwind CSS; the backend uses FastAPI, asynchronous pymodbus, SQLite, and WebSockets. It has no CDN or cloud dependencies. After dependencies are prepared, it runs without Internet access.

### Requirements and Windows startup

1. Install Node.js 20 or later and Python 3.11 or later.
2. Prepare dependencies once with `setup.bat`. Alternatively, run `npm install`, `python -m pip install -r requirements.txt`, and `npm run build`.
3. Start the app with `start.bat`.
4. Open the `Local` URL on the server PC, or use the `Network` URL printed by `start.bat` from another LAN computer. It uses port 5555 or the next free port up to 5565.

A portable Windows package is also available at `release/Spitzenlast-Portable.zip`. Extract it and run `Spitzenlast/Spitzenlast.exe`; the target PC does not need Python or Node.js installed. The `data` folder is created next to the executable on first launch. To rebuild the package from source, run `build_portable.bat` on a development PC with Node.js, Python, and PyInstaller installed.

The same build creates `release/Spitzenlast-Patch.zip` for existing portable installs. Extract it next to `Spitzenlast.exe` and run `apply_patch.bat`; it waits for the app to close, updates only frontend files, preserves `data`, and restarts Spitzenlast.

To update a different PC without manually extracting the patch, run `build_update_installer.bat` and transfer the standalone `release/Spitzenlast-Update-Installer.exe`. It includes the patch, lets the user select the portable app folder, preserves local data, and restarts Spitzenlast after updating.

The console prints usable `Desde otro PC` URLs for LAN clients. If a client cannot connect, run `allow_firewall.bat` as administrator on the server PC, restart Spitzenlast, and use the printed URL. The firewall rule allows only this executable on TCP ports 5555–5565 and only on the Windows Private profile. Both PCs must share a LAN that permits client-to-client traffic; guest Wi-Fi may isolate devices.

Initial setup downloads packages. For an isolated environment, prepare the packages/wheels on a connected computer and copy them to the operations host. The service binds to all IPv4 interfaces, starting at port **5555** (it automatically picks the next free port up to 5565 if needed). From other PCs, use the `Network` URL printed by the script and allow that inbound TCP port in Windows Firewall on the Private profile. There is no authentication, so restrict access to a trusted LAN. Outbound Modbus connections use each meter's configured port (502 by default).

### Using the app

- Simulation mode has been removed: all readings come from real Modbus TCP polling. If a device does not respond, it is shown offline and no sample values are generated.
- Switch the UI between German, English, and Spanish. The preference is saved in the browser and backend.
- Set the polling interval from 0.5 to 60 seconds.
- Upload a meter CSV and export the active meter list from the menu.
- Upload a PNG, JPG, or SVG floor plan. Use the expand button to view it full screen without distorting its aspect ratio. Other open sessions receive a newly uploaded plan automatically. Enable **Move pins**, drag meters, and release to save their coordinates to `data/devices_active.csv`.
- On the “Skizze Dashboard” example plan, red feeder lines animate when their associated meter is online.
- View or export peak and offline events from the menu. CSV headers and event statuses use the selected language.

### Meter CSV and Modbus

The UTF-8 CSV must have columns `id`, `name`, `ip`, `port`, `unit_id`, `pos_x`, and `pos_y`. Comma and semicolon delimiters are supported. See [devices_sample.csv](devices_sample.csv), the walkthrough in [example.md](example.md), and [guia.md](guia.md). Keep site-specific configuration local and out of version control.

The collector reads three IEEE-754 big-endian ABCD Float32 values using Modbus FC03: L1 at 19012 (`0x4A44`), L2 at 19014 (`0x4A46`), and L3 at 19016 (`0x4A48`). It displays the highest instantaneous phase current and its phase. Peak/phase changes and offline transitions are stored in `data/ems.sqlite3`. The app only reads registers; it does not write setpoints or control outputs.

Load colors are cyan/blue below 250 A, violet from 250 A, and red from 280 A. The floor plan and pins are for visualization; they do not control equipment.

### Development

Run `npm run dev -- --host 0.0.0.0` in one terminal and `python -m uvicorn server:app --reload --host 0.0.0.0 --port 5555` in another. Vite uses port 5173 and proxies API/WebSocket traffic to the backend on 5555.
