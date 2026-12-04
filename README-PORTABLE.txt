SPITZENLAST EMS - PORTABLE PARA WINDOWS

INICIO
1. Extrae y conserva junta toda la carpeta Spitzenlast.
2. Ejecuta Spitzenlast.exe. No necesitas instalar Python ni Node.js.
3. Se abrirá el navegador en la dirección local mostrada en la consola.
4. Cierra la ventana de consola para detener la aplicación.

La aplicación selecciona automáticamente un puerto libre entre 5555 y 5565.
Para conectarte desde otro ordenador, abre una de las direcciones "Desde otro
PC" mostradas por la consola (por ejemplo, http://10.62.0.12:5555). No uses
localhost ni 127.0.0.1 en el otro ordenador: esas direcciones apuntan al propio
equipo cliente.

Si la conexión falla, en el PC que ejecuta Spitzenlast haz clic derecho en
allow_firewall.bat y selecciona "Ejecutar como administrador". Esto permite
solo a Spitzenlast recibir TCP en los puertos 5555-5565 cuando la red de
Windows está marcada como Privada. Reinicia la aplicación y usa la URL de la
consola. Ambos PC deben estar en la misma LAN; redes Wi-Fi de invitados pueden
bloquear la comunicación entre dispositivos.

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

ACTUALIZAR UNA INSTALACIÓN PORTABLE EXISTENTE
Usa release/Spitzenlast-Patch.zip para actualizar solo la interfaz. Extrae su
contenido en la carpeta donde está Spitzenlast.exe y ejecuta apply_patch.bat.
El actualizador espera a que cierres la aplicación, reemplaza los archivos de
interfaz y vuelve a iniciarla. La carpeta data no se modifica.
