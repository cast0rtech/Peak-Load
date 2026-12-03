# Ejemplo de puesta en marcha / Quick start example

## Español

### 1. Preparar y arrancar

En Windows, abre una terminal en la carpeta del proyecto y prepara dependencias una vez:

```bat
setup.bat
```

Después arranca la aplicación:

```bat
start.bat
```

Abre la URL `Local` que imprime `start.bat`, o la URL `Network` desde otro equipo de la LAN. Todas las lecturas son TCP Modbus real. Si un contador no responde, aparecerá offline; no se muestran valores simulados.

### 2. Importar los contadores

El archivo `devices_sample.csv` incluido usa punto y coma. El mismo parser acepta también un CSV separado por comas.

```csv
id;name;ip;port;unit_id;pos_x;pos_y
1;Schiene 11;192.168.1.101;502;1;20;30
2;Schiene 12;192.168.1.102;502;1;45;30
3;Schiene 13;192.168.1.103;502;1;70;30
4;Schiene 14;192.168.1.104;502;1;20;70
5;Schiene 15;192.168.1.105;502;1;45;70
6;Schiene 16;192.168.1.106;502;1;70;70
7;Schiene 18;192.168.1.108;502;1;85;50
```

En el menú, elige **Zähler-CSV laden / Cargar CSV de contadores**. Al finalizar la importación, la lista activa se guarda en `data/devices_active.csv`.

### 3. Probar el plano y cambiar a TCP real

Sube un plano desde el menú. Activa **Mover pines**, arrastra un marcador y suelta: `pos_x` y `pos_y` se actualizan en el CSV activo. El sistema siempre lee los equipos por Modbus TCP real. Comprueba antes las IP, el puerto, el Unit ID y la ruta de red del host.

Cada lectura contiene tres Float32 big-endian ABCD consecutivos desde el registro 19012. La interfaz muestra el valor máximo de L1/L2/L3 y la fase correspondiente. Cambia DE/EN/ES en el menú para probar los textos y la exportación del registro en los tres idiomas.

## English

### 1. Set up and start

On Windows, open a terminal in the project folder and prepare dependencies once:

```bat
setup.bat
```

Then start the app:

```bat
start.bat
```

Open the `Local` URL printed by `start.bat`, or use its `Network` URL from another LAN computer. All readings use real Modbus TCP. If a meter does not respond, it is shown offline; no simulated values are displayed.

### 2. Import meters

The included `devices_sample.csv` uses semicolons. The same parser also accepts comma-delimited CSV files.

```csv
id;name;ip;port;unit_id;pos_x;pos_y
1;Schiene 11;192.168.1.101;502;1;20;30
2;Schiene 12;192.168.1.102;502;1;45;30
3;Schiene 13;192.168.1.103;502;1;70;30
4;Schiene 14;192.168.1.104;502;1;20;70
5;Schiene 15;192.168.1.105;502;1;45;70
6;Schiene 16;192.168.1.106;502;1;70;70
7;Schiene 18;192.168.1.108;502;1;85;50
```

From the menu, choose **Load meter CSV**. After import, the active list is stored in `data/devices_active.csv`.

### 3. Try the floor plan and switch to live TCP

Upload a floor plan from the menu. Enable **Move pins**, drag a marker, and release it: `pos_x` and `pos_y` are updated in the active CSV. The system always reads meters over real Modbus TCP. Check each IP address, port, Unit ID, and the host's network route first.

Each read contains three consecutive big-endian ABCD Float32 values starting at register 19012. The UI displays the maximum of L1/L2/L3 and its phase. Switch DE/EN/ES in the menu to try the interface and event-log export in all three languages.
