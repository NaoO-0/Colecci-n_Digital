import os
import struct
from datetime import datetime

ARCHIVO_TXT = "catalogo.txt"
ARCHIVO_BIN = "catalogo.bin"
ARCHIVO_LOG = "errores.log"

FORMATO_BIN = "<3i"
TAM_REGISTRO = struct.calcsize(FORMATO_BIN)

catalogo = []  

def registrar_errores(mensaje):
    with open(ARCHIVO_LOG, "a", encoding="utf-8") as log:
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(f"[{fecha}] {mensaje}\n")

def pedir_texto(mensaje):
    valor = input(mensaje).strip()
    if valor == "":
        raise ValueError("La entrada no puede estar vacía.")
    if ";" in valor:
        raise ValueError("No se permite el símbolo ';' en el texto.")
    return valor

def pedir_entero(mensaje, minimo, maximo):
    valor = input(mensaje).strip()
    if valor == "":
        raise ValueError("La entrada no puede estar vacía.")
    try:
        numero = int(valor)
    except ValueError:
        raise ValueError(f"'{valor}' no es un número entero.")
    if numero < minimo or numero > maximo:
        raise ValueError(f"El valor debe estar entre {minimo} y {maximo}.")
    return numero

def pedir_decimal(mensaje, minimo, maximo):
    valor = input(mensaje).strip()
    if valor == "":
        raise ValueError("La entrada no puede estar vacía.")
    try:
        numero = float(valor)
    except ValueError:
        raise ValueError(f"'{valor}' no es un número válido.")
    if numero < minimo or numero > maximo:
        raise ValueError(f"El valor debe estar entre {minimo} y {maximo}.")
    return numero

def crear_archivos():
    for ruta, modo in ((ARCHIVO_TXT, "w"), (ARCHIVO_BIN, "wb")):
        if not os.path.exists(ruta):
            try:
                with open(ruta, modo):
                    pass
                print(f"Archivo '{ruta}' creado.")
            except OSError as e:
                registrar_errores(f"No se pudo crear {ruta}: {e}")
                print(f"No se pudo crear '{ruta}'.")

def cargar_catalogo():
    catalogo.clear()
    try:
        with open(ARCHIVO_TXT, "r", encoding="utf-8") as cat:
            for linea in cat:
                partes = linea.strip().split(";")
                if len(partes) != 6:
                    continue
                catalogo.append({
                    "id": int(partes[0]),
                    "titulo": partes[1],
                    "autor": partes[2],
                    "genero": partes[3],
                    "año": partes[4],
                    "calificacion": partes[5],
                })
    except FileNotFoundError:
        print("No existe el archivo de texto.")
        registrar_errores("no se encontró catalogo.txt")
    except ValueError as e:
        registrar_errores(f"ID dañado en catalogo.txt: {e}")
        print("Hay datos dañados en el archivo de texto.")

def siguiente_id():
    return max((libro["id"] for libro in catalogo), default=0) + 1

def escribir_binario(id_libro, paginas, popularidad):
    with open(ARCHIVO_BIN, "ab") as f:
        f.write(struct.pack(FORMATO_BIN, id_libro, paginas, popularidad))

def leer_binario():
    datos = {}
    try:
        with open(ARCHIVO_BIN, "rb") as f:
            while True:
                bloque = f.read(TAM_REGISTRO)
                if not bloque:
                    break
                if len(bloque) < TAM_REGISTRO:
                    raise struct.error("Registro binario incompleto.")
                id_libro, paginas, pop = struct.unpack(FORMATO_BIN, bloque)
                datos[id_libro] = (paginas, pop)
    except FileNotFoundError:
        print("No existe el archivo binario.")
        registrar_errores("No se encontró catalogo.bin")
    except struct.error as e:
        print("Se daño el archivo binario.")
        registrar_errores(f"Error al leer binario: {e}")
    except OSError as e:
        print("Error al abrir el archivo binario.")
        registrar_errores(f"Error al abrir binario: {e}")
    return datos

def agregar_libro():
    try:
        print("\n===== Agregar Libro =====")
        titulo = pedir_texto("Titulo: ")
        autor = pedir_texto("Autor: ")
        genero = pedir_texto("Genero: ")
        anio = pedir_entero("Año de Publicación: ", 1, 2100)
        calificacion = pedir_decimal("Calificación (0-10): ", 0, 10)
        paginas = pedir_entero("Número de páginas: ", 1, 10000)
        popularidad = pedir_entero("Popularidad (0-100): ", 0, 100)

        id_nuevo = siguiente_id()
        libro = {
            "id": id_nuevo, "titulo": titulo, "autor": autor,
            "genero": genero, "año": anio, "calificacion": calificacion,
        }
        with open(ARCHIVO_TXT, "a", encoding="utf-8") as cat:
            cat.write(f"{id_nuevo};{titulo};{autor};{genero};{anio};{calificacion}\n")
        escribir_binario(id_nuevo, paginas, popularidad)
        catalogo.append(libro)
        print("Registro agregado correctamente")
    except ValueError as e:
        registrar_errores(f"Dato inválido al agregar libro: {e}")
        print(f"Dato inválido: {e}")
    except OSError as e:
        registrar_errores(f"Error de archivo al agregar libro: {e}")
        print("Ocurrió un error con los archivos, revisa el archivo de logs\n")
    finally:
        print("Fin de la captura\n")

def mostrar_catalogo():
    print("\n===== Mostrar Catalogo =====")
    try:
        with open(ARCHIVO_TXT, "r", encoding="utf-8") as cat:
            contenido = cat.read()
    except FileNotFoundError:
        print("El archivo no existe\n")
        registrar_errores("Intento de leer catalogo.txt inexistente")
        return
    except OSError as e:
        print(f"Error al mostrar catalogo: {e}")
        registrar_errores(f"Error al mostrar catalogo: {e}")
        return

    if contenido.strip() == "":
        print("El archivo esta vacio\n")
        return

    cargar_catalogo()
    print(f"{'ID':<4}{'Titulo':<26}{'Autor':<20}{'Genero':<14}{'Año':<6}{'Cal.':<5}")
    print("-" * 75)
    for libro in catalogo:
        print(f"{libro['id']:<4}{libro['titulo']:<26}{libro['autor']:<20}"
              f"{libro['genero']:<14}{libro['año']:<6}{libro['calificacion']:<5}")
    print(f"\nTotal de libros: {len(catalogo)}\n")

def buscar_libro():
    try:
        print("\n===== Buscar Libro =====")
        titulo_buscar = pedir_texto("Titulo a buscar: ").lower()
        cargar_catalogo()
        binarios = leer_binario()
        encontrado = False

        for libro in catalogo:
            if titulo_buscar in libro["titulo"].lower():
                print("\nLibro Encontrado")
                print(f"ID: {libro['id']}")
                print(f"Titulo: {libro['titulo']}")
                print(f"Autor: {libro['autor']}")
                print(f"Genero: {libro['genero']}")
                print(f"Año: {libro['año']}")
                print(f"Calificación: {libro['calificacion']}")
                if libro["id"] in binarios:
                    paginas, pop = binarios[libro["id"]]
                    print(f"Páginas: {paginas} | Popularidad: {pop}")
                encontrado = True
        if not encontrado:
            print("El libro no existe")
    except ValueError as e:
        print(f"Dato inválido: {e}")
        registrar_errores(f"Búsqueda inválida: {e}")

def mostrar_binarios():
    print("\n===== Datos binarios =====")
    cargar_catalogo()
    binarios = leer_binario()
    if not binarios:
        print("No hay datos binarios para mostrar.\n")
        return
    titulos = {libro["id"]: libro["titulo"] for libro in catalogo}
    print(f"{'ID':<4}{'Titulo':<26}{'Páginas':<9}{'Popularidad'}")
    print("-" * 52)
    for id_libro, (paginas, pop) in binarios.items():
        titulo = titulos.get(id_libro, "(sin título)")
        print(f"{id_libro:<4}{titulo:<26}{paginas:<9}{pop}")
    print()

def main():
    crear_archivos()
    cargar_catalogo()
    while True:
        print("===== MI COLECCIÓN DE LIBROS DIGITAL =====")
        print("1. Agregar elemento")
        print("2. Mostrar colección completa")
        print("3. Buscar elemento por nombre")
        print("4. Mostrar datos binarios")
        print("5. Salir")

        op = input("Ingresa una opción: ").strip()
        if op == "1":
            agregar_libro()
        elif op == "2":
            mostrar_catalogo()
        elif op == "3":
            buscar_libro()
        elif op == "4":
            mostrar_binarios()
        elif op == "5":
            if len(catalogo) < 5:
                print(f"Debe haber 5 libros registrados; hay {len(catalogo)}.")
            print("Saliendo")
            break
        else:
            print("Opcion invalida, intenta de nuevo\n")

main()