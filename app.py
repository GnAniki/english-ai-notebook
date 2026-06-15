import streamlit as st
from src.ai_logic import comprobar_ollama, conversar_con_profesor
import os

from src.notebook import cargar_vocabulario, guardar_palabra, actualizar_palabra, cargar_apuntes, guardar_nuevo_tema

# 1. Configuración de pantalla
st.set_page_config(page_title="My English AI Notebook", page_icon="🇬🇧", layout="wide")

# 2. Comprobar estado de la IA al iniciar
ia_activa = comprobar_ollama()

# cargar el volacubario globalmente
datos_guardados = cargar_vocabulario()

# --- BARRA LATERAL (SIDEBAR) ---
with st.sidebar:
    st.title("🇬🇧 English Notebook")
    
    # Indicador de estado (Online / Offline)
    if ia_activa:
        st.success("🟢 Modo Online (IA Activa)")
    else:
        st.warning("📴 Modo Offline (Apuntes)")

    st.divider()
    
    # Sistema de navegación por niveles
    seccion = st.radio(
        "📚 Ir a la sección:",
        ["🏠 Inicio", "🟢 Nivel Básico", "🟡 Nivel Intermedio", "🔴 Nivel Avanzado", "📖 Mi Vocabulario"]
    )
    
    st.divider()
    st.info("Creado por Elías para dominar el inglés 🚀")

# --- CONTENIDO PRINCIPAL ---
if seccion == "🏠 Inicio":
    st.title("🤖 Tu Profesor de Inglés Inteligente")
    st.write("Practica tu inglés hablando libremente. ¡Esta IA recuerda todo lo que dices en la sesión!")

    # 1. INICIALIZAR LA MEMORIA: Si es la primera vez que abre la app, creamos el historial vacío
    if "historial_chat" not in st.session_state:
        st.session_state.historial_chat = [
            # instruccion a la ia de como actuara
            {"role": "system", "content": "Eres un profesor de inglés empático, nativo y paciente. Corriges los errores gramaticales de forma amable y motivadora, explicando el porqué en español."}
        ]

    # 2. MOSTRAR LA CONVERSACIÓN: Dibujamos en pantalla las burbujas de chat estilo ChatGPT
    for mensaje in st.session_state.historial_chat:
        if mensaje["role"] != "system": # Ocultamos las instrucciones secretas del sistema
            with st.chat_message(mensaje["role"]):
                st.write(mensaje["content"])

    # 3. ENTRADA DEL USUARIO: La barra inferior para escribir
    if prompt := st.chat_input("Escribe tu mensaje en inglés o hazle una pregunta a tu profesor..."):
            
        # Mostramos tu mensaje de inmediato en la pantalla
        with st.chat_message("user"):
            st.write(prompt)
                
        # Guardamos tu mensaje en la memoria del historial
        st.session_state.historial_chat.append({"role": "user", "content": prompt})

        # 4. LLAMADA A LA IA PASÁNDOLE TODA LA MEMORIA
        with st.chat_message("assistant"):
            with st.spinner("Tu profesor está revisando el historial..."):
                try:
                    # columna respuesta
                    respuesta_ia = conversar_con_profesor(st.session_state.historial_chat)
                    st.write(respuesta_ia)
                    st.session_state.historial_chat.append({"role": "assistant", "content": respuesta_ia})
                    
                except Exception as e:
                    st.error(f"Hubo un problema al conectar con el profesor de IA: {e}")

    # 5. BOTÓN DE LIMPIEZA
    st.write("")
    if st.button("🧹 Borrar memoria (Reiniciar conversación)"):
        del st.session_state.historial_chat
        st.success("¡Memoria limpia! El profesor está listo para empezar desde cero.")
        st.rerun()

# ==========================================
# 🟢 NIVEL BÁSICO
# ==========================================
elif seccion == "🟢 Nivel Básico":
    st.title("🟢 Nivel Básico: Fundamentos del Inglés")
    
    dicc_apuntes = cargar_apuntes("Nivel Básico")
    
    lista_para_seleccionar = ["🔍 Selecciona un tema..."] + list(dicc_apuntes.keys())
    tema_seleccionado = st.selectbox("📖 Elige un tema de estudio:", lista_para_seleccionar, key="sb_basico_main")
    st.divider()
    
    # --- VISOR DE CONTENIDO (DOS COLUMNAS) ---
    if tema_seleccionado != "🔍 Selecciona un tema...":
        info_tema = dicc_apuntes[tema_seleccionado]
        col_texto, col_imagen = st.columns([0.7, 0.3])
        
        with col_texto:
            st.header(f"🗂️ {tema_seleccionado}")
            st.markdown(info_tema["contenido"])
            st.divider()
            
        with col_imagen:
            st.write("")
            lista_imagenes = info_tema.get("imagenes", [])
            if lista_imagenes:
                for i, img_info in enumerate(lista_imagenes):
                    st.subheader(f"🖼️ {img_info['caption']}")
                    if os.path.exists(img_info['ruta']):
                        st.image(img_info['ruta'], use_container_width=True)
            else:
                st.caption("👈 No hay imágenes para esta lección.")
    else:
        st.info("👈 Selecciona un tema de gramática básica para empezar.")

    st.write("")
    
    # ➕ PANEL 1: CREADOR DE TEMAS NUEVOS
    with st.expander("➕ Crear Nuevo Tema Personalizado"):
        st.subheader("Añadir una Lección desde Cero")
        nuevo_titulo = st.text_input("Título del nuevo tema (Ej: 3️⃣ Present Simple):", key="nuevo_tit_bas")
        nuevo_contenido = st.text_area("Escribe los apuntes de la lección aquí:", height=150, key="nuevo_cont_bas")
        
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            file_nuevo = st.file_uploader("Sube una foto de tu PC", type=['png', 'jpg', 'jpeg'], key="up_nuevo_bas")
        with col_b2:
            cap_nuevo = st.text_input("Título o descripción de la imagen:", key="cap_nuevo_bas")
            
        if st.button("Publicar Nuevo Tema 🚀", key="btn_nuevo_bas"):
            if nuevo_titulo and nuevo_contenido:
                guardar_nuevo_tema("Nivel Básico", nuevo_titulo, nuevo_contenido, [file_nuevo], [cap_nuevo])
                st.success(f"¡El tema '{nuevo_titulo}' ha sido creado con éxito!")
                st.rerun()
            else:
                st.warning("Por favor, completa el título y el contenido.")

    # ✏️ PANEL 2: MODIFICADOR / CORREGIDOR DE TEMAS EXISTENTES
    with st.expander("✏️ Agregar, Corregir o Modificar Tema Existente"):
        st.subheader("Editor de Lecciones Creadas")
        
        # Filtramos para que solo muestre los temas reales en el editor
        lista_editar = [t for t in dicc_apuntes.keys()]
        if lista_editar:
            tema_a_editar = st.selectbox("Selecciona qué tema deseas corregir o modificar:", lista_editar, key="sb_edit_bas")
            
            # corregir - ya se mostrara lo escrito para eliminar y corregir
            contenido_viejo = dicc_apuntes[tema_a_editar]["contenido"]
            contenido_modificado = st.text_area("Edita o amplía los apuntes:", value=contenido_viejo, height=150, key="area_edit_bas")
            
            col_e1, col_e2, col_e3 = st.columns(3)
            with col_e1:
                file_e1 = st.file_uploader("Subir primera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_bas_1")
                cap_e1 = st.text_input("Nuevo título de imagen 1:", key="cap_edit_bas_1")
            with col_e2:
                file_e2 = st.file_uploader("Subir segunda imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_bas_2")
                cap_e2 = st.text_input("Nuevo título de imagen 2:", key="cap_edit_bas_2")
            with col_e3:
                file_e3 = st.file_uploader("Subir tercera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_bas_3")
                cap_e3 = st.text_input("Nuevo título de imagen 3:", key="cap_edit_bas_3")
                
            if st.button("Guardar Cambios y Actualizar 💾", key="btn_edit_bas"):
                # Verificamos si subieron al menos una foto en cualquiera de los 3 selectores
                if file_e1 or file_e2 or file_e3:
                    imagenes_enviar = [file_e1, file_e2, file_e3]
                    captions_enviar = [cap_e1, cap_e2, cap_e3]
                else:
                    # Si lo dejaron vacío, el motor conserva las fotos que ya tenía guardadas
                    imagenes_enviar = None
                    captions_enviar = None

                # Guardamos directamente en la base de datos de básico
                guardar_nuevo_tema("Nivel Básico", tema_a_editar, contenido_modificado, imagenes_enviar, captions_enviar)
                st.success("¡Lección actualizada correctamente!")
                st.rerun()
        else:
            st.caption("Aún no tienes temas creados en este nivel para modificar.")
    # final tel nivel basico


# ==========================================
# 🟡 NIVEL INTERMEDIO
# ==========================================
elif seccion == "🟡 Nivel Intermedio":
    st.title("🟡 Nivel Intermedio: Gramática y Fluidez")
    
    dicc_apuntes = cargar_apuntes("Nivel Intermedio")
    
    lista_para_seleccionar = ["🔍 Selecciona un tema..."] + list(dicc_apuntes.keys())
    tema_seleccionado = st.selectbox("📖 Elige un tema de estudio:", lista_para_seleccionar, key="sb_intermedio_main")
    st.divider()
    
    # --- VISOR DE CONTENIDO (DOS COLUMNAS) ---
    if tema_seleccionado != "🔍 Selecciona un tema...":
        info_tema = dicc_apuntes[tema_seleccionado]
        col_texto, col_imagen = st.columns([0.7, 0.3])
        
        with col_texto:
            st.header(f"🗂️ {tema_seleccionado}")
            st.markdown(info_tema["contenido"])
            st.divider()
            
        with col_imagen:
            st.write("")
            lista_imagenes = info_tema.get("imagenes", [])
            if lista_imagenes:
                for i, img_info in enumerate(lista_imagenes):
                    st.subheader(f"🖼️ {img_info['caption']}")
                    if os.path.exists(img_info['ruta']):
                        st.image(img_info['ruta'], use_container_width=True)
            else:
                st.caption("👈 No hay imágenes para esta lección.")
    else:
        st.info("👈 Selecciona un tema de gramática intermedia para empezar.")

    st.write("")
    
    # ➕ PANEL 1: CREADOR DE TEMAS NUEVOS
    with st.expander("➕ Crear Nuevo Tema Personalizado"):
        st.subheader("Añadir una Lección desde Cero")
        nuevo_titulo = st.text_input("Título del nuevo tema (Ej: 3️⃣ Passive Voice):", key="nuevo_tit_inter")
        nuevo_contenido = st.text_area("Escribe los apuntes de la lección aquí:", height=150, key="nuevo_cont_inter")
        
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            file_nuevo = st.file_uploader("Sube una foto de tu PC", type=['png', 'jpg', 'jpeg'], key="up_nuevo_inter")
        with col_b2:
            cap_nuevo = st.text_input("Título o descripción de la imagen:", key="cap_nuevo_inter")
            
        if st.button("Publicar Nuevo Tema 🚀", key="btn_nuevo_inter"):
            if nuevo_titulo and nuevo_contenido:
                guardar_nuevo_tema("Nivel Intermedio", nuevo_titulo, nuevo_contenido, [file_nuevo], [cap_nuevo])
                st.success(f"¡El tema '{nuevo_titulo}' ha sido creado con éxito!")
                st.rerun()
            else:
                st.warning("Por favor, completa el título y el contenido.")

    # ✏️ PANEL 2: MODIFICADOR / CORREGIDOR DE TEMAS EXISTENTES
    with st.expander("✏️ Agregar, Corregir o Modificar Tema Existente"):
        st.subheader("Editor de Lecciones Creadas")
        
        lista_editar = [t for t in dicc_apuntes.keys()]
        if lista_editar:
            tema_a_editar = st.selectbox("Selecciona qué tema deseas corregir o modificar:", lista_editar, key="sb_edit_inter")
            
            contenido_viejo = dicc_apuntes[tema_a_editar]["contenido"]
            contenido_modificado = st.text_area("Edita o amplía los apuntes:", value=contenido_viejo, height=150, key="area_edit_inter")
            
            col_e1, col_e2, col_e3 = st.columns(3)
            with col_e1:
                file_e1 = st.file_uploader("Subir primera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_inter_1")
                cap_e1 = st.text_input("Nuevo título de imagen 1:", key="cap_edit_inter_1")
            with col_e2:
                file_e2 = st.file_uploader("Subir segunda imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_inter_2")
                cap_e2 = st.text_input("Nuevo título de imagen 2:", key="cap_edit_inter_2")
            with col_e3:
                file_e3 = st.file_uploader("Subir tercera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_inter_3")
                cap_e3 = st.text_input("Nuevo título de imagen 3:", key="cap_edit_inter_3")
                
            if st.button("Guardar Cambios y Actualizar 💾", key="btn_edit_inter"):
                if file_e1 or file_e2 or file_e3:
                    imagenes_enviar = [file_e1, file_e2, file_e3]
                    captions_enviar = [cap_e1, cap_e2, cap_e3]
                else:
                    imagenes_enviar = None
                    captions_enviar = None
                    
                guardar_nuevo_tema("Nivel Intermedio", tema_a_editar, contenido_modificado, imagenes_enviar, captions_enviar)
                st.success("¡Lección actualizada correctamente!")
                st.rerun()
        else:
            st.caption("Aún no tienes temas creados en este nivel para modificar.")
# ==========================================
# ==========================================
# 🔴 NIVEL AVANZADO
# ==========================================
elif seccion == "🔴 Nivel Avanzado":
    st.title("🔴 Nivel Avanzado: Perfeccionamiento y C1-C2")
    
    dicc_apuntes = cargar_apuntes("Nivel Avanzado")
    
    lista_para_seleccionar = ["🔍 Selecciona un tema..."] + list(dicc_apuntes.keys())
    tema_seleccionado = st.selectbox("📖 Elige un tema de estudio:", lista_para_seleccionar, key="sb_avanzado_main")
    st.divider()
    
    # --- VISOR DE CONTENIDO (DOS COLUMNAS) ---
    if tema_seleccionado != "🔍 Selecciona un tema...":
        info_tema = dicc_apuntes[tema_seleccionado]
        col_texto, col_imagen = st.columns([0.7, 0.3])
        
        with col_texto:
            st.header(f"🗂️ {tema_seleccionado}")
            st.markdown(info_tema["contenido"])
            st.divider()
            
        with col_imagen:
            st.write("")
            lista_imagenes = info_tema.get("imagenes", [])
            if lista_imagenes:
                for i, img_info in enumerate(lista_imagenes):
                    st.subheader(f"🖼️ {img_info['caption']}")
                    if os.path.exists(img_info['ruta']):
                        st.image(img_info['ruta'], use_container_width=True)
            else:
                st.caption("👈 No hay imágenes para esta lección.")
    else:
        st.info("👈 Selecciona un tema de gramática avanzada para empezar.")

    st.write("")
    
    # ➕ PANEL 1: CREADOR DE TEMAS NUEVOS
    with st.expander("➕ Crear Nuevo Tema Personalizado"):
        st.subheader("Añadir una Lección desde Cero")
        nuevo_titulo = st.text_input("Título del nuevo tema (Ej: 3️⃣ Inversion in English):", key="nuevo_tit_avan")
        nuevo_contenido = st.text_area("Escribe los apuntes de la lección aquí:", height=150, key="nuevo_cont_avan")
        
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            file_nuevo = st.file_uploader("Sube una foto de tu PC", type=['png', 'jpg', 'jpeg'], key="up_nuevo_avan")
        with col_b2:
            cap_nuevo = st.text_input("Título o descripción de la imagen:", key="cap_nuevo_avan")
            
        if st.button("Publicar Nuevo Tema 🚀", key="btn_nuevo_avan"):
            if nuevo_titulo and nuevo_contenido:
                guardar_nuevo_tema("Nivel Avanzado", nuevo_titulo, nuevo_contenido, [file_nuevo], [cap_nuevo])
                st.success(f"¡El tema '{nuevo_titulo}' ha sido creado con éxito!")
                st.rerun()
            else:
                st.warning("Por favor, completa el título y el contenido.")

    # ✏️ PANEL 2: MODIFICADOR / CORREGIDOR DE TEMAS EXISTENTES
    with st.expander("✏️ Agregar, Corregir o Modificar Tema Existente"):
        st.subheader("Editor de Lecciones Creadas")
        
        lista_editar = [t for t in dicc_apuntes.keys()]
        if lista_editar:
            tema_a_editar = st.selectbox("Selecciona qué tema deseas corregir o modificar:", lista_editar, key="sb_edit_avan")
            
            contenido_viejo = dicc_apuntes[tema_a_editar]["contenido"]
            contenido_modificado = st.text_area("Edita o amplía los apuntes:", value=contenido_viejo, height=150, key="area_edit_avan")
            
            col_e1, col_e2, col_e3 = st.columns(3)
            with col_e1:
                file_e1 = st.file_uploader("Subir primera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_avan_1")
                cap_e1 = st.text_input("Nuevo título de imagen 1:", key="cap_edit_avan_1")
            with col_e2:
                file_e2 = st.file_uploader("Subir segunda imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_avan_2")
                cap_e2 = st.text_input("Nuevo título de imagen 2:", key="cap_edit_avan_2")
            with col_e3:
                file_e3 = st.file_uploader("Subir tercera imagen 🖼️", type=['png', 'jpg', 'jpeg'], key="up_edit_avan_3")
                cap_e3 = st.text_input("Nuevo título de imagen 3:", key="cap_edit_avan_3")
                
            if st.button("Guardar Cambios y Actualizar 💾", key="btn_edit_avan"):
                if file_e1 or file_e2 or file_e3:
                    imagenes_enviar = [file_e1, file_e2, file_e3]
                    captions_enviar = [cap_e1, cap_e2, cap_e3]
                else:
                    imagenes_enviar = None
                    captions_enviar = None
                    
                guardar_nuevo_tema("Nivel Avanzado", tema_a_editar, contenido_modificado, imagenes_enviar, captions_enviar)
                st.success("¡Lección avanzada actualizada correctamente!")
                st.rerun()
        else:
            st.caption("Aún no tienes temas creados en este nivel para modificar.")
# ==========================================

elif seccion == "📖 Mi Vocabulario":
    st.title("🗂️ Mi Diccionario Personal")
    st.write("Alimenta tu propia base de datos con las palabras que vayas aprendiendo.")
    
    # --- FORMULARIO PARA AGREGAR PALABRAS ---
    st.subheader("➕ Agregar nueva palabra")
    
# Creación de CUATRO columnas para que queden ordenadas de lado a lado
    # 🌟 CAMBIADO A 4 COLUMNAS:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        nueva_palabra = st.text_input("Palabra en Inglés (Word):", key="new_word")
    with c2:
        nueva_pronunciacion = st.text_input("Pronunciación (Ej: /biútiful/):", key="new_pron") # 🌟 NUEVA CAJA
    with c3:
        nueva_significado = st.text_input("Significado en Español:", key="new_trans")
    with c4:
        nueva_ejemplo = st.text_input("Ejemplo de uso (Opcional):", key="new_ex")
        
    if st.button("Guardar en mi cuaderno 💾"):
        if nueva_palabra and nueva_significado:
            # 🌟 Le pasamos los 4 argumentos a tu función lógica modificada
            guardar_palabra(nueva_palabra, nueva_significado, nueva_ejemplo, nueva_pronunciacion)
            st.success(f"¡'{nueva_palabra}' guardada con éxito!")
            st.rerun()
        else:
            st.error("Por favor, llena al menos los campos de Palabra y Significado.")

    st.divider()
    
    # --- TABLA DE VISUALIZACIÓN ---
    st.subheader("📚 Mis Palabras Guardadas")
    
    if datos_guardados:
        # Streamlit dibujará automáticamente la tabla incluyendo la columna "pronunciation"
        st.dataframe(datos_guardados, use_container_width=True)
        
        # --- PANEL DE EDICIÓN Y CORRECCIÓN ---
        st.write("")
        with st.expander("✏️ ¿Te equivocaste en alguna palabra? Corrígela aquí"):
            nombres_palabras = [ficha["word"] for ficha in datos_guardados]
            palabra_a_editar = st.selectbox("Selecciona la palabra que quieres arreglar:", nombres_palabras)
            
            if palabra_a_editar:
                ficha_seleccionada = next(f for f in datos_guardados if f["word"] == palabra_a_editar)
                
                # 🌟 COLUMNAS DE CORRECCIÓN (Cambiado a 3 columnas para incluir la pronunciación)
                ce1, ce2, ce3 = st.columns(3)
                with ce1:
                    pron_corregida = st.text_input("Corregir Pronunciación:", value=ficha_seleccionada.get("pronunciation", ""))
                with ce2:
                    significado_corregido = st.text_input("Corregir Significado:", value=ficha_seleccionada["translation"])
                with ce3:
                    ejemplo_corregido = st.text_input("Corregir Ejemplo:", value=ficha_seleccionada["example"])
                
                if st.button("Aplicar corrección ✔️", key="btn_update"):
                    # Mandamos los 4 parámetros actualizados
                    actualizar_palabra(palabra_a_editar, significado_corregido, ejemplo_corregido, pron_corregida)
                    st.success(f"¡'{palabra_a_editar}' corregida correctamente!")
                    st.rerun()
    else:
        st.info("Tu diccionario está vacío. ¡Empieza a agregar tus primeras palabras arriba!")
        

# fin vocabulario
    
# continuacion vocabulario interfaz de quiz
    st.divider()
    st.subheader("🧠 Quiz de Evaluación Interactiva")
        
    if datos_guardados:
        import random
        
        # 1. Inicializar las variables del juego asegurando que existan las tres juntas
        if "palabra_quiz" not in st.session_state or "evaluado" not in st.session_state:
            st.session_state.palabra_quiz = random.choice(datos_guardados)
            st.session_state.evaluado = False
            st.session_state.resultado = ""

        # Este botón va al mismo nivel alineado que el 'if' de inicialización
        if st.button("🔄 Siguiente palabra aleatoria"):
            st.session_state.palabra_quiz = random.choice(datos_guardados)
            st.session_state.evaluado = False
            st.session_state.resultado = ""
            st.rerun()

        # Extraemos la ficha actual elegida
        ficha_actual = st.session_state.palabra_quiz
        
        # 2. Diseñar la tarjeta visual del Quiz
        with st.container(border=True):
            st.markdown(f"### 🤔 Escribe la traducción correcta:")
            st.markdown(f"<h1 style='text-align: center; color: #4A90E2;'>{ficha_actual['word']}</h1>", unsafe_allow_html=True)
                
            st.write("") # Espacio en blanco
                
            # La barra de escritura para el usuario
            tu_respuesta = st.text_input("Tu traducción en español:", key=f"ans_{ficha_actual['word']}")
                
            # Botón para comprobar (dentro del contenedor)
            if st.button("Comprobar respuesta ✔️"):
                if tu_respuesta:
                    st.session_state.evaluado = True
                    
                    # LÓGICA DETECTIVE: Convertimos ambos a minúsculas
                    resp_usuario = tu_respuesta.lower().strip()
                    resp_correcta = ficha_actual['translation'].lower().strip()
                    
                    # Verificamos si hay coincidencia
                    if resp_usuario in resp_correcta or resp_correcta in resp_usuario:
                        st.session_state.resultado = "correcto"
                    else:
                        st.session_state.resultado = "incorrecto"
                else:
                    st.warning("Escribe algo en la barra antes de comprobar.")
                
            # 3. Mostrar el veredicto y revelar la ficha técnica abajo
            if st.session_state.evaluado:
                st.divider()
                
                if st.session_state.resultado == "correcto":
                    st.balloons() # ¡Efecto de globos festivos en pantalla!
                    st.success("🎉 ¡Excelente! Tu respuesta es CORRECTA.")
                else:
                    st.error("❌ Respuesta INCORRECTA. ¡Sigue PRACTICANDO!")
                
                # Revelamos los datos oficiales del cuaderno
                st.markdown(f"**📖 Significado oficial en tu cuaderno:** {ficha_actual['translation']}")
                if ficha_actual['example']:
                    st.markdown(f"**💡 Ejemplo de uso guardado:** *{ficha_actual['example']}*")
                else:
                    st.caption("No guardaste un ejemplo para esta palabra.")
    else:
        st.info("Agrega al menos una palabra arriba para poder jugar al Quiz de evaluación.")