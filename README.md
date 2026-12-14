# Gestor de gastos (CLI, CUP)

Programa de consola en Python para registrar gastos personales, consultarlos,
filtrarlos, eliminarlos, ver totales por categoría y exportarlos a CSV. Los
importes se expresan en pesos cubanos (CUP). No usa librerías externas: solo la
librería estándar.

## Requisitos

- Python 3.8 o superior (`python3 --version`).
- Una terminal. En VS Code: `Ctrl + ñ` (o menú Terminal > Nueva terminal).

## Estructura del proyecto

```
gestor-gastos/
├── gastos.py             # programa completo
├── gastos.ejemplo.json   # 4 gastos de ejemplo para probar
├── gastos.json           # tus datos reales (ignorado por git)
├── export.csv            # exportación generada (ignorada por git)
├── LICENSE               # licencia MIT
└── README.md             # este archivo
```

`gastos.json` y `export.csv` están en `.gitignore`: son datos tuyos y no se
suben al repositorio. El repo solo incluye `gastos.ejemplo.json`.

## Cómo ejecutarlo

Clona el repositorio y entra en la carpeta:

```bash
git clone https://github.com/hectiking/gestor-gastos.git
cd gestor-gastos
python3 gastos.py
```

Si quieres arrancar con los datos de ejemplo:

```bash
cp gastos.ejemplo.json gastos.json
```

El programa crea `gastos.json` automáticamente la primera vez que guardes un
gasto, así que también puedes empezar con la lista vacía.

## Menú

| Opción | Acción |
|--------|--------|
| 1 | Añadir un gasto (fecha, categoría, descripción, importe) |
| 2 | Listar todos los gastos y el total |
| 3 | Ver el total por categoría con porcentajes |
| 4 | Filtrar los gastos de un mes (`AAAA-MM`) |
| 5 | Filtrar los gastos de una categoría |
| 6 | Ver un gráfico de barras por categoría |
| 7 | Exportar todos los gastos a `export.csv` |
| 8 | Eliminar un gasto por número |
| 9 | Eliminar todos los gastos (con confirmación) |
| 0 | Guardar y salir |

## Ejemplo de uso

Con los datos de `gastos.ejemplo.json`, la opción 2 muestra:

```text
--- Gastos (4) ---
FECHA       CATEGORÍA         DESCRIPCIÓN                     IMPORTE (CUP)
---------------------------------------------------------------------------
2026-12-10  Comida            Restaurante                         32.40 CUP
2026-12-05  Transporte        Metro                               20.00 CUP
2026-12-01  Comida            Supermercado                        45.90 CUP
2026-11-20  Ocio              Cine                                12.50 CUP
---------------------------------------------------------------------------
TOTAL                                                            110.80 CUP
```

La opción 3 agrupa por categoría:

```text
--- Total por categoría ---
Comida                    78.30 CUP  ( 70.7 %)
Transporte                20.00 CUP  ( 18.1 %)
Ocio                      12.50 CUP  ( 11.3 %)
----------------------------------------------
TOTAL                    110.80 CUP
```

Y la opción 6 dibuja las barras:

```text
--- Gráfico por categoría ---
Comida             ######################################## 78.30 CUP
Transporte         ########## 20.00 CUP
Ocio               ###### 12.50 CUP
```

## Formato de los datos

`gastos.json` contiene una lista de objetos:

```json
[
  {
    "fecha": "2026-12-01",
    "categoria": "comida",
    "descripcion": "Supermercado",
    "importe": 45.9
  }
]
```

- `fecha`: siempre `AAAA-MM-DD`.
- `categoria`: se guarda en minúsculas y sin tildes para agrupar bien.
- `descripcion`: texto libre.
- `importe`: número decimal en pesos cubanos (CUP).

El archivo `gastos.ejemplo.json` tiene este mismo formato y sirve para probar la
aplicación sin crear datos a mano. Tus datos reales van en `gastos.json`, que no
se sube al repositorio.

No conviene editar el JSON a mano: el programa reescribe el archivo completo
cada vez que añades un gasto o sales con la opción 0.

## Validaciones

- La opción del menú debe ser un número del 0 al 9.
- La fecha debe existir y llevar dos dígitos en mes y día (`2026-01-05`, no
  `2026-1-5`). Se rechazan cosas como `2026-02-30`.
- El mes del filtro debe ser `AAAA-MM` con dos dígitos.
- El importe en CUP debe ser un número mayor que cero. Se acepta coma o punto
  (`12,50` o `12.50`) y se redondea a dos decimales.
- Categoría y descripción no pueden estar vacías.
- Las categorías se normalizan: mayúsculas, tildes y espacios sobrantes no
  afectan. `"  Comida  "` se guarda como `comida`.

## Cómo está organizado el código

| Bloque | Funciones | Responsabilidad |
|--------|-----------|-----------------|
| Persistencia | `cargar_gastos`, `guardar_gastos` | Leer y escribir `gastos.json` |
| Validación | `pedir_texto`, `pedir_fecha`, `pedir_importe`, `pedir_mes`, `normalizar_categoria`, `pedir_categoria`, `confirmar` | Pedir datos y confirmaciones hasta que sean válidos |
| Gestión | `agregar_gasto`, `listar_gastos`, `formatear_gasto`, `eliminar_gasto`, `eliminar_todos_los_gastos`, `totales_por_categoria`, `mostrar_totales`, `filtrar_por_mes`, `filtrar_por_categoria` | Crear, mostrar, borrar y agrupar gastos |
| Extras | `mostrar_grafico`, `exportar_csv` | Gráfico de barras y exportación |
| Interfaz | `mostrar_menu`, `pedir_opcion`, `main`, `menu_filtrar_por_mes`, `menu_filtrar_por_categoria` | Menú y flujo del programa |

Flujo general:

1. `main()` llama una vez a `cargar_gastos()` y guarda la lista en memoria.
2. El menú se repite hasta que eliges 0.
3. Al añadir un gasto se modifica la lista y se llama a `guardar_gastos()`.
4. Al borrar uno o todos se modifica la lista y se guarda inmediatamente.
5. Al salir con 0 se vuelve a guardar por seguridad.

## Gráfico de barras

La categoría con más gasto ocupa 40 `#`; el resto se escala proporcionalmente
(`total / máximo * 40`). Cada categoría siempre muestra al menos una barra.

## Exportación a CSV

La opción 7 escribe `export.csv` con cabecera
`fecha,categoria,descripcion,importe`, ordenado por fecha ascendente y en UTF-8.
Se puede abrir con LibreOffice Calc, Excel o cualquier editor de texto. Los
importes están en CUP y usan punto decimal en el CSV.

## Eliminar gastos

La opción 8 muestra los gastos numerados en el mismo orden que el listado, pide
un número (`0` cancela), pide confirmación `s/N` y borra el gasto elegido. La
opción 9 vacía toda la lista, también con confirmación. En ambos casos el cambio
se guarda inmediatamente en `gastos.json` y no se puede deshacer.

El borrado usa la identidad del diccionario elegido, no su posición en la lista
original. Así se evita borrar otro gasto cuando la lista mostrada está ordenada
por fecha y la lista guardada está en orden de inserción.

## Pruebas manuales realizadas

| # | Caso | Cómo probarlo | Resultado esperado | Estado |
|---|------|---------------|--------------------|--------|
| 1 | Arranque sin datos | Borrar `gastos.json` o dejarlo como `[]` y ejecutar | `Gastos cargados: 0` y menú | ✅ |
| 2 | Alta válida | Opción 1 con `2026-12-01`, `Comida`, `Supermercado`, `45,90` | Se añade y aparece en el listado como `45.90 CUP` | ✅ |
| 3 | Fecha imposible | Opción 1 con `2026-13-01` | `Fecha no válida` y vuelve a pedir | ✅ |
| 4 | Fecha sin cero | Opción 1 con `2026-1-5` | Aviso de dos dígitos y vuelve a pedir | ✅ |
| 5 | Categoría vacía | Opción 1 dejando la categoría en blanco | `El campo no puede estar vacío` | ✅ |
| 6 | Importe no numérico | Opción 1 con `abc` | `Importe no válido` y vuelve a pedir | ✅ |
| 7 | Importe cero o negativo | Opción 1 con `0` y `-5` | `El importe debe ser un número mayor que cero` | ✅ |
| 8 | Coma decimal | Opción 1 con `12,345` | Se guarda como `12.35` | ✅ |
| 9 | Normalizar categoría | Opción 1 con `  Comida  ` | Se guarda como `comida` y se muestra `Comida` | ✅ |
| 10 | Listar y total | Opción 2 con 4 gastos | Tabla ordenada por fecha y total `110.80 CUP` | ✅ |
| 11 | Total por categoría | Opción 3 | `Comida 78.30 CUP (70.7 %)`, `Transporte 20.00 CUP`, `Ocio 12.50 CUP` | ✅ |
| 12 | Filtrar por mes | Opción 4 con `2026-12` | 3 gastos y total `98.30 CUP` | ✅ |
| 13 | Mes sin gastos | Opción 4 con `2026-10` | `Gastos de 2026-10: no hay gastos que mostrar` | ✅ |
| 14 | Mes con formato malo | Opción 4 con `2026-1` | Aviso de dos dígitos y vuelve a pedir | ✅ |
| 15 | Filtrar por categoría | Opción 5 con `Comida` | 2 gastos y total `78.30 CUP` | ✅ |
| 16 | Categoría sin gastos | Opción 5 con `Viajes` | `Gastos de Viajes: no hay gastos que mostrar` | ✅ |
| 17 | Gráfico | Opción 6 | Barras proporcionales; Comida con 40 `#` | ✅ |
| 18 | Exportar CSV | Opción 7 con gastos | `Exportados 4 gastos a export.csv` y archivo con cabecera + 4 filas | ✅ |
| 19 | Exportar sin gastos | Opción 7 con lista vacía | `No hay gastos que exportar` | ✅ |
| 20 | JSON corrupto | Escribir `{esto no es json` en `gastos.json` y ejecutar | Aviso y arranque con lista vacía | ✅ |
| 21 | JSON que no es lista | Escribir `{"a": 1}` en `gastos.json` y ejecutar | Aviso y arranque con lista vacía | ✅ |
| 22 | Opción de menú inválida | Escribir `10` o `hola` | `Opción no válida` y vuelve a pedir | ✅ |
| 23 | Salida forzada | `Ctrl + C` o cerrar la entrada (`python3 gastos.py </dev/null`) | `Saliendo del gestor de gastos` sin traceback | ✅ |
| 24 | Eliminar un gasto | Opción 8, elegir `2` y confirmar `s` | Se elimina Metro y el total baja a `90.80 CUP` | ✅ |
| 25 | Cancelar selección | Opción 8 y escribir `0` | `Operación cancelada` sin cambios | ✅ |
| 26 | Número inválido al borrar | Opción 8 con `abc` y `99` | Mensajes y vuelve a pedir | ✅ |
| 27 | Cancelar borrado | Opción 8, elegir `2` y responder `n` | No se elimina nada | ✅ |
| 28 | Eliminar todos | Opción 9 y confirmar `s` | Lista vacía y JSON con `[]` | ✅ |
| 29 | Cancelar borrar todos | Opción 9 y responder `n` | No se elimina nada | ✅ |
| 30 | Borrar sin gastos | Opción 8 o 9 con lista vacía | `No hay gastos que eliminar` | ✅ |

## Reiniciar los datos

Para empezar de cero, borra `gastos.json` (se creará al guardar) o déjalo con
`[]`. Para recuperar los cuatro gastos de ejemplo:

```bash
cp gastos.ejemplo.json gastos.json
```

Si borras `export.csv`, se volverá a crear en la siguiente exportación.

## Limitaciones y siguientes pasos

- Los importes se guardan como `float`; para contabilidad exacta convendría
  usar `Decimal` o céntimos enteros.
- No hay edición de gastos; el borrado es por número y no se puede deshacer.
- La moneda está fija en pesos cubanos (CUP).
- Ideas para ampliar: `id` por gasto, editar gastos, presupuesto mensual,
  `argparse` para uso no interactivo, `sqlite3` y tests con `pytest`.

## Licencia

Distribuido bajo la licencia MIT. Consulta el archivo `LICENSE`.
