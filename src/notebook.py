import json
import os

CARPETA_IMAGENES = "data/images"
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

# Ruta donde se guardará el archivo dentro del proyecto
RUTA_VOCAB = "data/vocab.json"

def cargar_vocabulario():
    """Lee el archivo JSON y devuelve la lista de palabras"""
    # Si el archivo no existe todavía, devolvemos una lista vacía
    if not os.path.exists(RUTA_VOCAB):
        return []
    
    try:
        with open(RUTA_VOCAB, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except:
        return []

def guardar_palabra(palabra, significado, ejemplo):
    """Añade una nueva palabra al archivo JSON sin borrar las anteriores"""
    # 1. Traemos las palabras que ya existían
    lista_vocab = cargar_vocabulario()
    
    # 2. Creamos la nueva ficha en formato de diccionario (Estructura de datos)
    nueva_ficha = {
        "word": palabra.strip(),
        "translation": significado.strip(),
        "example": ejemplo.strip()
    }
    
    # 3. La metemos en la lista
    lista_vocab.append(nueva_ficha)
    
    # 4. Aseguramos que la carpeta 'data' exista antes de guardar
    os.makedirs("data", exist_ok=True)
    
    # 5. Reescribimos el archivo JSON con la lista actualizada
    with open(RUTA_VOCAB, "w", encoding="utf-8") as archivo:
        json.dump(lista_vocab, archivo, indent=4, ensure_ascii=False)

def actualizar_palabra(palabra_objetivo, nuevo_significado, nuevo_ejemplo):
    """Busca una palabra existente en el JSON y actualiza sus datos"""
    lista_vocab = cargar_vocabulario()
    
    # Recorremos la lista buscando la palabra que queremos corregir
    for ficha in lista_vocab:
        if ficha["word"] == palabra_objetivo:
            # Reemplazamos los datos viejos por los nuevos corregidos
            ficha["translation"] = nuevo_significado.strip()
            ficha["example"] = nuevo_ejemplo.strip()
            break # Rompemos el ciclo porque ya la encontramos
            
    # Guardamos el archivo JSON actualizado
    with open(RUTA_VOCAB, "w", encoding="utf-8") as archivo:
        json.dump(lista_vocab, archivo, indent=4, ensure_ascii=False)

RUTA_APUNTES = "data/apuntes.json"

def obtener_ruta_nivel(nivel):
    """Genera de forma automática la ruta del archivo JSON según el nivel."""
    # Convertimos por ejemplo '🟢 Nivel Básico' -> 'basico'
    nombre_limpio = nivel.lower().replace("🟢", "").replace("🟡", "").replace("🔴", "").replace("nivel", "").strip()
    return f"data/apuntes_{nombre_limpio}.json"

def cargar_apuntes(nivel):
    """
    Lee el archivo de apuntes del nivel seleccionado. 
    Si no existe, crea un archivo limpio listo para recibir múltiples imágenes locales.
    """
    ruta = obtener_ruta_nivel(nivel)
    
    if not os.path.exists(ruta):
        # Creamos una estructura base vacía pero lista para el formato multi-imagen
        temas_base = {}
        
        # Si es el nivel básico, le podemos precargar tus dos temas de siempre
        if "básico" in nivel.lower() or "basico" in nivel.lower():
            temas_base = {
                "1️⃣ El Verbo To Be": {
                    "contenido": "🌟 **Afirmativo:** I am, You are, He/She/It is, We/They are.\n\n🚫 **Negativo:** Sujeto + Verbo To Be + NOT.\n\n❓ **Interrogativo:** Verbo To Be + Sujeto?",
                    "imagenes": [] # Lista vacía lista para tus fotos locales de la PC
                },
                "2️⃣ Uso de los Artículos (A / An)": {
                    "contenido": "🅰️ **Se usa 'A':** Antes de sonido de consonante (A car, A book).\n\n🍏 **Se usa 'An':** Antes de sonido de vocal (An apple, An hour).",
                    "imagenes": []
                }
            }
            
        os.makedirs("data", exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(temas_base, archivo, indent=4, ensure_ascii=False)
        return temas_base
    
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except:
        return {}

def guardar_nuevo_tema(nivel, titulo, contenido, lista_archivos_imagenes=None, lista_captions=None):
    """
    Guarda o actualiza un tema en el archivo correspondiente al nivel.
    Acepta exactamente 5 argumentos.
    """
    dicc_apuntes = cargar_apuntes(nivel) 
    ruta_json = obtener_ruta_nivel(nivel)
    
    titulo_limpio = titulo.strip()
    dicc_apuntes[titulo_limpio] = {
        "contenido": contenido.strip(),
        "imagenes": []
    }
    
    # ... resto del código que guarda las imágenes locales ...
    if lista_archivos_imagenes and lista_captions:
        for contador, (archivo, caption_texto) in enumerate(zip(lista_archivos_imagenes, lista_captions)):
            if archivo is not None:
                import time
                nombre_seguro = f"{int(time.time())}_{contador}_{archivo.name}"
                ruta_final = os.path.join(CARPETA_IMAGENES, nombre_seguro)
                with open(ruta_final, "wb") as f:
                    f.write(archivo.getbuffer())
                
                dicc_apuntes[titulo_limpio]["imagenes"].append({
                    "ruta": ruta_final,
                    "caption": caption_texto.strip() or f"Imagen {contador + 1}"
                })
                
    with open(ruta_json, "w", encoding="utf-8") as archivo:
        json.dump(dicc_apuntes, archivo, indent=4, ensure_ascii=False)