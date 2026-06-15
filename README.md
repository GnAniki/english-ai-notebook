# 📘 English AI Notebook

A digital notebook designed to help you learn English your way. Create and organize notes, store content in your personal repository, build your own vocabulary list, and practice with a mini-game. It also includes a local AI assistant to support your learning and answer questions.

Un cuaderno digital e interactivo desarrollado en **Python** y **Streamlit** para la gestión y estudio del idioma inglés en tres niveles: Básico, Intermedio y Avanzado.

## 🚀 Características principales
* **Arquitectura Modular:** Separación de datos por niveles mediante archivos JSON independientes.
* **Sistema Multi-imagen Offline:** Permite cargar hasta 3 imágenes desde la PC local con títulos personalizados para cada lección.
* **Editor Inteligente:** Panel doble para la creación de temas desde cero y modificación/corrección en tiempo real de lecciones existentes con precarga de datos.
* **Diseño Premium:** Interfaz de usuario limpia en dos columnas (70% contenido, 30% material visual).

## 🛠️ Tecnologías utilizadas
* Python 3
* Streamlit (Interfaz de usuario)
* JSON (Persistencia de datos local)
## 🛠️ Requisitos e Instalación

Para correr este proyecto necesitas tener instalado **Python** y **Ollama** en tu sistema.

1. **Instalar Ollama:** Descárgalo desde [ollama.com](https://ollama.com) e instálalo en tu PC.

2. **Descargar el modelo de IA:**
   Abre tu terminal y descarga el modelo que utiliza este cuaderno ejecutando:
   ```bash
   ollama pull llama3
3. instalar las librerias ded python
pip install -r requirements.txt
4. iniciar el proyecto
streamlit run app.py