# Guía de despliegue y operación

## Español

### Preparación

1. Instala Node.js 20+ y Python 3.11+.
2. Ejecuta `setup.bat` una vez para instalar dependencias y compilar la interfaz. Para un host sin Internet, prepara previamente los paquetes en un equipo conectado.
3. Configura los contadores en un CSV local con cabecera `id;name;ip;port;unit_id;pos_x;pos_y`. `devices_sample.csv` contiene solo direcciones de ejemplo; no lo uses como configuración de planta.
4. Inicia con `start.bat`. El script compila, escoge un puerto disponible entre 5555 y 5565, muestra las URL local y de red, y arranca FastAPI en todas las interfaces IPv4.
5. En otros ordenadores de la LAN, abre una URL `Network` impresa por el script. Permite el puerto TCP seleccionado en el perfil privado del Firewall de Windows.

### Lecturas y alarmas

El colector lee por Modbus TCP FC03 tres Float32 IEEE-754 big-endian ABCD desde 19012, 19014 y 19016. El dashboard indica el mayor valor de fase y la fase correspondiente. A partir de 250 A se marca aviso; desde 280 A se marca crítico. Si no hay respuesta Modbus, el equipo se muestra offline. No se generan valores simulados ni se escriben registros en el UMG.

### Plano y sesiones de navegador

Sube el plano desde el menú. La vista ampliada conserva su proporción y usa casi toda la ventana. Las posiciones de los pines se guardan localmente; al arrastrarlos se actualiza `data/devices_active.csv`. Las sesiones conectadas reciben automáticamente los planos nuevos. El plano “Skizze Dashboard” tiene trazos animados en sus líneas rojas cuando el contador asociado está online.

### Datos locales y publicación

SQLite, CSV de planta, ajustes, planos y caché se guardan bajo `data/`, que está excluido de Git. También se excluyen los CSV, imágenes y archivos de entorno locales. Solo `devices_sample.csv` se incluye como plantilla de ejemplo. Revisa siempre `git status` antes de publicar.

El servicio LAN no tiene autenticación. Úsalo en una red de confianza y limita el puerto a la subred autorizada mediante el Firewall de Windows.

## English

### Setup

1. Install Node.js 20+ and Python 3.11+.
2. Run `setup.bat` once to install dependencies and build the UI. For an offline host, prepare packages on a connected machine first.
3. Configure meters in a local CSV with header `id;name;ip;port;unit_id;pos_x;pos_y`. `devices_sample.csv` contains example addresses only; do not use it as a plant configuration.
4. Start with `start.bat`. It builds the UI, selects an available port from 5555 through 5565, prints local and LAN URLs, and runs FastAPI on all IPv4 interfaces.
5. From other LAN computers, open a printed `Network` URL. Allow the selected TCP port in the Windows Firewall Private profile.

### Readings and alerts

The collector reads three IEEE-754 big-endian ABCD Float32 values over Modbus TCP FC03 at 19012, 19014, and 19016. The dashboard shows the highest phase current and its phase. Values from 250 A raise a warning; values from 280 A are critical. A meter without a Modbus response appears offline. No simulated values are generated and no UMG registers are written.

### Floor plan and browser sessions

Upload the plan from the menu. The expanded view preserves its aspect ratio and uses nearly the entire window. Pin positions are stored locally; dragging a pin updates `data/devices_active.csv`. Connected browser sessions receive new plans automatically. The “Skizze Dashboard” plan animates its red feeder traces when the associated meter is online.

### Local data and publishing

SQLite, plant CSVs, settings, floor plans, and cache files live under `data/`, which is ignored by Git. Local CSVs, images, and environment files are also ignored. Only `devices_sample.csv` is included as an example template. Always review `git status` before publishing.

The LAN service has no authentication. Run it on a trusted network and restrict the port to the authorized subnet in Windows Firewall.
