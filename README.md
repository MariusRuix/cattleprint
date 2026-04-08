# 🐂 MarcasGanado - Sistema de Reconocimiento de Herrajes

[![Python](https://img.shields.io/badge/Python-3.9+-yellow.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.10+-orange.svg)](https://tensorflow.org/)
[![PyQt6](https://img.shields.io/badge/PyQt-6.4+-blue.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-blue.svg)](https://www.mysql.com/)

**MarcasGanado** es una aplicación profesional de escritorio diseñada para la identificación, comparación y gestión de herrajes de ganado mediante Inteligencia Artificial (Deep Learning) y bases de datos relacionales.

---

## ✨ Características Principales

-   **🧠 Reconocimiento con IA:** Utiliza el modelo **EfficientNetB0** (vía TensorFlow) para extraer vectores de características (embeddings) únicos de cada herraje, permitiendo comparaciones precisas basadas en forma y estructura.
-   **🔍 Comparación de Similitud:** Emplea **Similitud del Coseno** para encontrar coincidencias entre un herraje cargado y la base de datos histórica.
-   **💾 Persistencia en MySQL:** Almacenamiento seguro de vectores de características junto con metadatos personalizados (Raza, Rancho, Color, etc.).
-   **🧵 Procesamiento Multi-hilo:** Implementación de `QThread` para garantizar que la interfaz gráfica nunca se congele durante la extracción de características o consultas a la base de datos.
-   **🖼️ Visor de Detalles:** Interfaz profesional para visualizar herrajes con previsualización de imagen y formato HTML para la descripción.
-   **📂 Gestión de Archivos:** Automatización de la copia de imágenes a un directorio local seguro (`images/`) para facilitar el acceso rápido.

---

## 🛠️ Tecnologías Utilizadas

-   **Lenguaje:** Python 3.9+
-   **Interfaz Gráfica:** PyQt6 (con estilos modernos QSS)
-   **Modelo de IA:** Google EfficientNetB0 (ImageNet)
-   **Matemáticas:** NumPy, Scikit-learn (Cosine Similarity)
-   **Base de Datos:** MySQL (con `mysql-connector-python`)

---

## 🚀 Instalación y Uso

### 1. Requisitos Previos
-   Tener instalado **Python 3.9+**.
-   Contar con un servidor **MySQL** activo (puede ser vía Laragon, XAMPP o estándar).

### 2. Clonar e Instalar dependencias
```powershell
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación
Para lanzar la interfaz gráfica:
```powershell
python main_gui.py
```
*Nota: La aplicación creará automáticamente la base de datos `marcas_ganado` y la tabla `herrajes` en tu primer inicio.*

---

## 📂 Estructura del Proyecto

-   `main_gui.py`: Punto de entrada principal y lógica de la interfaz.
-   `database.py`: Gestión de conexiones y operaciones CRUD con MySQL.
-   `image_utils.py`: Lógica de extracción de características con IA.
-   `images/`: Carpeta local donde se almacenan las copias de los herrajes registrados.
-   `database.sql`: Script de referencia para la estructura de la base de datos.

---

## ⚖️ Licencia
Este proyecto es de uso privado y educativo para la gestión de marcas ganaderas.
