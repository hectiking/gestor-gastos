"""Gestor de gastos por línea de comandos.

Ejecuta este archivo con:  python3 gastos.py
Los datos se guardan en gastos.json, en la misma carpeta que este script.
"""

import csv
import json
import math
import unicodedata
from datetime import datetime
from pathlib import Path

RUTA_DATOS = Path(__file__).parent / "gastos.json"
RUTA_EXPORT = Path(__file__).parent / "export.csv"

# Colores ANSI para categorías
COLOR_CATEGORIAS = {
    "comida": "\033[32m",    # Verde
    "transporte": "\033[34m", # Azul
    "servicios": "\033[33m",  # Amarillo
    "educacion": "\033[35m",  # Magenta
    "salud": "\033[36m",      # Cyan
    "entretenimiento": "\033[31m", # Rojo
}

RESET = "\033[0m"
BOLD = "\033[1m"
ANCHO_BARRA = 40


# ---------------------------------------------------------------------------
# Entrada y validación de datos
# ---------------------------------------------------------------------------

def pedir_texto(mensaje):
    """Pide un texto no vacío hasta que el usuario escriba algo."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("El campo no puede estar vacío.")


def pedir_fecha():
    """Pide una fecha en formato AAAA-MM-DD y comprueba que exista."""
    while True:
        texto = input("Fecha (AAAA-MM-DD): ").strip()
        try:
            fecha = datetime.strptime(texto, "%Y-%m-%d")
        except ValueError:
            print("Fecha no válida. Usa el formato AAAA-MM-DD, por ejemplo 2026-12-14.")
            continue

        if fecha.strftime("%Y-%m-%d") != texto:
            print("Usa dos dígitos para el mes y el día, por ejemplo 2026-01-05.")
            continue

        return texto


def pedir_importe():
    """Pide un importe mayor que cero. Acepta coma o punto como decimal."""
    while True:
        texto = input("Importe en CUP (ej. 12,50): ").strip().replace(",", ".")
        try:
            importe = float(texto)
        except ValueError:
            print("Importe no válido. Escribe un número, por ejemplo 12.50.")
            continue

        if not math.isfinite(importe) or importe <= 0:
            print("El importe debe ser un número mayor que cero.")
            continue

        return round(importe, 2)


def normalizar_categoria(texto):
    """Pasa a minúsculas y quita tildes para agrupar categorías iguales.

    Así "Comida", "comida" y "COMIDA" cuentan como la misma categoría.
    """
    sin_tildes = "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )
    return " ".join(sin_tildes.lower().split())


def pedir_categoria():
    """Pide una categoría y la devuelve normalizada."""
    return normalizar_categoria(pedir_texto("Categoría: "))


def pedir_mes():
    """Pide un mes en formato AAAA-MM y comprueba que sea válido."""
    while True:
        texto = input("Mes (AAAA-MM, ej. 2026-12): ").strip()
        try:
            fecha = datetime.strptime(texto, "%Y-%m")
        except ValueError:
            print("Mes no válido. Usa el formato AAAA-MM, por ejemplo 2026-12.")
            continue

        if fecha.strftime("%Y-%m") != texto:
            print("Usa dos dígitos para el mes, por ejemplo 2026-01.")
            continue

        return texto


def confirmar(mensaje):
    """Pide confirmación s/N y devuelve True solo si la respuesta es 's'."""
    return input(f"{mensaje} (s/N): ").strip().lower() == "s"


# ---------------------------------------------------------------------------
# Persistencia
# ---------------------------------------------------------------------------

def cargar_gastos():
    """Devuelve la lista de gastos guardada en gastos.json.

    Si el archivo no existe, está corrupto o no contiene una lista JSON,
    devuelve una lista vacía para que el programa pueda arrancar.
    """
    if not RUTA_DATOS.exists():
        return []

    try:
        with open(RUTA_DATOS, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except json.JSONDecodeError:
        print("Aviso: gastos.json no tiene un JSON válido. Empezamos sin gastos.")
        return []

    if not isinstance(datos, list):
        print("Aviso: gastos.json no contiene una lista. Empezamos sin gastos.")
        return []

    return datos


def guardar_gastos(gastos):
    """Escribe la lista de gastos en gastos.json."""
    with open(RUTA_DATOS, "w", encoding="utf-8") as archivo:
        json.dump(gastos, archivo, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Colores y formato
# ---------------------------------------------------------------------------

def color_categoria(categoria):
    """Devuelve el texto de la categoría con color ANSI correspondiente."""
    color = COLOR_CATEGORIAS.get(categoria, RESET)
    return f"{color}{categoria.capitalize()}{RESET}"


def formatear_gasto(gasto):
    """Devuelve una línea de tabla alineada para un gasto."""
    categoria_color = color_categoria(gasto["categoria"])
    return (
        f"{gasto['fecha']:<10}  "
        f"{categoria_color:<16}  "
        f"{gasto['descripcion'][:30]:<30}  "
        f"{gasto['importe']:>9.2f} CUP"
    )


# ---------------------------------------------------------------------------
# Operaciones con gastos
# ---------------------------------------------------------------------------

def agregar_gasto(gastos):
    """Pide los datos de un gasto, lo añade a la lista y guarda el archivo."""
    print("\n--- Nuevo gasto ---")
    fecha = pedir_fecha()
    categoria = pedir_categoria()
    descripcion = pedir_texto("Descripción: ")
    importe = pedir_importe()

    gasto = {
        "fecha": fecha,
        "categoria": categoria,
        "descripcion": descripcion,
        "importe": importe,
    }
    gastos.append(gasto)
    guardar_gastos(gastos)
    print(f"✓ Gasto añadido: {descripcion} ({importe:.2f} CUP) en {categoria.capitalize()}.")


def listar_gastos(gastos, titulo="Gastos"):
    """Imprime una tabla con los gastos ordenados por fecha y su total."""
    if not gastos:
        print(f"\n{titulo}: no hay gastos que mostrar.")
        return

    ordenados = sorted(gastos, key=lambda gasto: gasto["fecha"], reverse=True)
    print(f"\n--- {titulo} ({len(ordenados)}) ---")
    print(f"{'FECHA':<10}  {'CATEGORÍA':<16}  {'DESCRIPCIÓN':<30}  {'IMPORTE (CUP)':>13}")
    print("-" * 75)
    for gasto in ordenados:
        print(formatear_gasto(gasto))
    print("-" * 75)
    total = sum(gasto["importe"] for gasto in ordenados)
    # Total en negrita y verde
    print(f"{BOLD}{'TOTAL':<62}{total:>9.2f} CUP{RESET}")


def eliminar_gasto(gastos):
    """Muestra los gastos numerados y elimina el elegido tras confirmar."""
    if not gastos:
        print("\nNo hay gastos que eliminar.")
        return

    ordenados = sorted(gastos, key=lambda gasto: gasto["fecha"], reverse=True)
    print("\n--- Eliminar un gasto ---")
    for numero, gasto in enumerate(ordenados, start=1):
        categoria_color = color_categoria(gasto["categoria"])
        print(f"{numero:>2}. {formatear_gasto(gasto)}")

    while True:
        texto = input("Número del gasto a eliminar (0 para cancelar): ").strip()
        if texto == "0":
            print("Operación cancelada.")
            return
        try:
            numero = int(texto)
        except ValueError:
            print("Escribe un número válido.")
            continue
        if 1 <= numero <= len(ordenados):
            break
        print(f"Escribe un número entre 1 y {len(ordenados)}.")

    gasto = ordenados[numero - 1]
    if not confirmar(
        f"¿Eliminar '{gasto['descripcion']}' ({gasto['importe']:.2f} CUP)?"
    ):
        print("Operación cancelada.")
        return

    for indice, original in enumerate(gastos):
        if original is gasto:
            del gastos[indice]
            break

    guardar_gastos(gastos)
    print(f"✓ Gasto eliminado: {gasto['descripcion']}.")


def eliminar_todos_los_gastos(gastos):
    """Borra todos los gastos si el usuario lo confirma."""
    if not gastos:
        print("\nNo hay gastos que eliminar.")
        return

    if not confirmar(f"¿Seguro que quieres eliminar los {len(gastos)} gastos?"):
        print("Operación cancelada.")
        return

    gastos.clear()
    guardar_gastos(gastos)
    print("✓ Todos los gastos han sido eliminados.")


def totales_por_categoria(gastos):
    """Devuelve un diccionario {categoria: total} ordenado de mayor a menor."""
    totales = {}
    for gasto in gastos:
        categoria = gasto["categoria"]
        totales[categoria] = totales.get(categoria, 0) + gasto["importe"]
    return dict(sorted(totales.items(), key=lambda par: par[1], reverse=True))


def mostrar_totales(gastos):
    """Imprime cuánto se ha gastado en cada categoría y el total general."""
    totales = totales_por_categoria(gastos)
    if not totales:
        print("\nNo hay gastos registrados.")
        return

    total_general = sum(totales.values())
    print("\n--- Total por categoría ---")
    for categoria, total in totales.items():
        porcentaje = total / total_general * 100
        # Categoría con color
        cat_color = color_categoria(categoria)
        print(f"{cat_color:<20} {total:>10.2f} CUP  ({porcentaje:>5.1f} %)")
    print("-" * 46)
    # Total general en negrita
    print(f"{BOLD}{'TOTAL':<20} {total_general:>10.2f} CUP{RESET}")


def filtrar_por_mes(gastos, mes):
    """Devuelve los gastos de un mes concreto (formato AAAA-MM)."""
    return [gasto for gasto in gastos if gasto["fecha"].startswith(mes)]


def filtrar_por_categoria(gastos, categoria):
    """Devuelve los gastos de una categoría ya normalizada."""
    return [gasto for gasto in gastos if gasto["categoria"] == categoria]


def mostrar_grafico(gastos):
    """Dibuja barras horizontales con # para el total de cada categoría."""
    totales = totales_por_categoria(gastos)
    if not totales:
        print("\nNo hay gastos para graficar.")
        return

    maximo = max(totales.values())
    print("\n--- Gráfico por categoría ---")
    for categoria, total in totales.items():
        # Usar color para el nombre de la categoría
        cat_color = color_categoria(categoria)
        largo = max(1, round(total / maximo * ANCHO_BARRA))
        barra = "#" * largo
        # Barra vacía para el resto
        barra_vacia = " " * (ANCHO_BARRA - largo)
        print(f"{cat_color:<18} [{barra}{barra_vacia}] {total:.2f} CUP")


def exportar_csv(gastos):
    """Exporta los gastos a export.csv y devuelve el número de filas escritas."""
    if not gastos:
        print("\nNo hay gastos que exportar.")
        return 0

    with open(RUTA_EXPORT, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["fecha", "categoria", "descripcion", "importe"])
        for gasto in sorted(gastos, key=lambda gasto: gasto["fecha"]):
            escritor.writerow(
                [
                    gasto["fecha"],
                    gasto["categoria"],
                    gasto["descripcion"],
                    gasto["importe"],
                ]
            )

    print(f"\nExportados {len(gastos)} gastos a {RUTA_EXPORT.name}.")
    return len(gastos)


# ---------------------------------------------------------------------------
# Menú principal
# ---------------------------------------------------------------------------

def mostrar_menu():
    """Imprime las opciones disponibles."""
    print(
        """
========== GESTOR DE GASTOS ==========
1. Añadir gasto
2. Listar todos los gastos
3. Ver total por categoría
4. Filtrar por mes
5. Filtrar por categoría
6. Ver gráfico por categoría
7. Exportar a CSV
8. Eliminar un gasto
9. Eliminar todos los gastos
0. Salir
===================================="""
    )


def pedir_opcion():
    """Pide una opción del menú y comprueba que esté entre 0 y 9."""
    while True:
        opcion = input("Elige una opción: ").strip()
        if opcion in {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}:
            return opcion
        print("Opción no válida. Escribe un número del 0 al 9.")


def main():
    """Carga los datos y ejecuta el bucle del menú hasta que el usuario salga."""
    gastos = cargar_gastos()
    print(f"Gastos cargados: {len(gastos)}.")

    while True:
        mostrar_menu()
        opcion = pedir_opcion()

        if opcion == "1":
            agregar_gasto(gastos)
        elif opcion == "2":
            listar_gastos(gastos)
        elif opcion == "3":
            mostrar_totales(gastos)
        elif opcion == "4":
            menu_filtrar_por_mes(gastos)
        elif opcion == "5":
            menu_filtrar_por_categoria(gastos)
        elif opcion == "6":
            mostrar_grafico(gastos)
        elif opcion == "7":
            exportar_csv(gastos)
        elif opcion == "8":
            eliminar_gasto(gastos)
        elif opcion == "9":
            eliminar_todos_los_gastos(gastos)
        else:
            guardar_gastos(gastos)
            print("Datos guardados. ¡Hasta pronto!")
            break

        # Removido input("\nPulsa Enter para volver al menú...") para fluidez continua


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSaliendo del gestor de gastos.")