SPITZENLAST EMS - PORTABLE PARA WINDOWS

INICIO
1. Extrae y conserva junta toda la carpeta Spitzenlast.
2. Ejecuta Spitzenlast.exe. No necesitas instalar Python ni Node.js.
3. Se abrirá el navegador en la dirección local mostrada en la consola.
4. Cierra la ventana de consola para detener la aplicación.

La aplicación selecciona automáticamente un puerto libre entre 5555 y 5565.
Para conectarte desde otro ordenador de la red, usa la IP de este PC y el
puerto mostrado. Puede ser necesario permitir Spitzenlast en el Firewall de
Windows para redes privadas.

CONFIGURACIÓN
El primer inicio crea la carpeta data junto al ejecutable. Sube tu CSV de
contadores desde el menú o edita data/devices_active.csv después del primer
inicio. La carpeta data guarda la configuración, el historial SQLite y los
planos cargados. Haz una copia de esa carpeta para respaldar la instalación.
devices_sample.csv solo contiene direcciones de ejemplo.

La aplicación lee los contadores mediante Modbus TCP. No incluye simulador.
Para el acceso desde la LAN, limita el uso a una red de confianza.

COMPILACIÓN
El paquete fue generado con build_portable.bat. La compilación requiere
Node.js, Python y PyInstaller en el ordenador de desarrollo; el PC de destino
no necesita esas herramientas.
