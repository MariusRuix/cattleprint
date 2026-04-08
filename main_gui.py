import sys
import os
import numpy as np
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem, 
    QLineEdit, QHeaderView, QMessageBox, QFrame, QAbstractItemView,
    QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QIcon, QFont, QColor
import shutil
from database import ImageDatabase
from image_utils import ImageComparator

# --- Custom Dialog for Details ---
class HerrajeDetailDialog(QDialog):
    def __init__(self, name, tags, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Detalles de {name}")
        self.setFixedWidth(350)
        
        layout = QVBoxLayout(self)
        
        # Image Section
        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setFixedSize(320, 320)
        self.img_label.setStyleSheet("border: 1px solid #dcdde1; border-radius: 5px; background-color: #f1f2f6;")
        
        img_path = os.path.join("images", name)
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            self.img_label.setPixmap(pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.img_label.setText("No se encontró la imagen")
            
        layout.addWidget(self.img_label)
        
        # Tags Section (Rich Text / HTML)
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        html_content = f"""
            <div style='margin-top: 10px;'>
                <h3 style='color: #2f3640; margin-bottom: 5px;'>{name}</h3>
                <p style='color: #7f8fa6;'><b>Metadatos:</b></p>
                <p style='background-color: #f5f6fa; padding: 10px; border-radius: 5px; border-left: 4px solid #0097e6;'>
                    {tags if tags else '<i>Sin etiquetas registradas</i>'}
                </p>
            </div>
        """
        self.info_label.setText(html_content)
        layout.addWidget(self.info_label)
        
        # Close Button
        btn_close = QPushButton("Cerrar")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)

# --- Worker for Threading ---
class Worker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, action, image_path=None, tags=None, comparator=None, db=None):
        super().__init__()
        self.action = action
        self.image_path = image_path
        self.tags = tags
        self.comparator = comparator
        self.db = db

    def run(self):
        try:
            if self.action == "compare":
                self.progress.emit("Extrayendo características...")
                input_features = self.comparator.extract_features(self.image_path)
                
                self.progress.emit("Consultando base de datos...")
                db_images = self.db.get_all_images()
                
                results = []
                for img in db_images:
                    is_similar, similarity = self.comparator.compare(input_features, img['features'])
                    results.append({
                        'name': img['name'],
                        'similarity': similarity * 100,
                        'tags': img['tags']
                    })
                
                # Sort by similarity
                results.sort(key=lambda x: x['similarity'], reverse=True)
                self.finished.emit(results)

            elif self.action == "add":
                self.progress.emit("Procesando imagen para guardar...")
                features = self.comparator.extract_features(self.image_path)
                image_name = os.path.basename(self.image_path)
                
                # Crear carpeta 'images' si no existe
                if not os.path.exists("images"):
                    os.makedirs("images")
                
                # Copiar imagen a la carpeta local
                dest_path = os.path.join("images", image_name)
                if not os.path.exists(dest_path):
                    shutil.copy2(self.image_path, dest_path)
                
                success = self.db.save_image_features(image_name, features, self.tags)
                if success:
                    self.finished.emit(f"✅ Herraje '{image_name}' guardado correctamente.")
                else:
                    self.error.emit("Error al guardar en la base de datos.")

        except Exception as e:
            self.error.emit(str(e))

# --- Main Window ---
class MarcasGanadoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Reconocimiento de Herrajes - Marcas Ganado")
        self.setMinimumSize(1000, 700)
        
        # Singleton-like instantiation
        self.db = ImageDatabase()
        self.comparator = ImageComparator()
        
        self.current_image_path = None
        self.init_ui()
        self.apply_styles()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # --- Sidebar (Controls & Controls) ---
        sidebar = QFrame()
        sidebar.setFixedWidth(350)
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)

        title = QLabel("RECONOCIMIENTO")
        title.setObjectName("sidebar-title")
        sidebar_layout.addWidget(title)

        # Image Preview
        self.image_label = QLabel("Seleccione una imagen")
        self.image_label.setObjectName("image-preview")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setFixedSize(320, 240)
        sidebar_layout.addWidget(self.image_label)

        # Buttons
        btn_select = QPushButton("📁 Cargar Herraje")
        btn_select.clicked.connect(self.select_image)
        sidebar_layout.addWidget(btn_select)

        # Tags Section
        sidebar_layout.addSpacing(20)
        sidebar_layout.addWidget(QLabel("Metadatos (Tags):"))
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("Ej: Raza Angus, Rancho El Oro, Color Rojo")
        sidebar_layout.addWidget(self.tags_input)

        sidebar_layout.addSpacing(10)
        btn_compare = QPushButton("🔍 Buscar Similares")
        btn_compare.setObjectName("btn-compare")
        btn_compare.clicked.connect(self.start_comparison)
        sidebar_layout.addWidget(btn_compare)

        btn_add = QPushButton("📥 Registrar en Base de Datos")
        btn_add.setObjectName("btn-add")
        btn_add.clicked.connect(self.start_addition)
        sidebar_layout.addWidget(btn_add)

        sidebar_layout.addStretch()
        
        self.status_label = QLabel("Listo")
        self.status_label.setObjectName("status-bar")
        sidebar_layout.addWidget(self.status_label)

        # --- Main Area (Results) ---
        results_area = QVBoxLayout()
        results_title = QLabel("Resultados de Similitud")
        results_title.setObjectName("results-title")
        results_area.addWidget(results_title)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Nombre", "Similitud %", "Tags", "Acciones"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        results_area.addWidget(self.table)

        main_layout.addWidget(sidebar)
        main_layout.addLayout(results_area)

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f6fa;
            }
            #sidebar {
                background-color: #2f3640;
                border-radius: 10px;
                padding: 10px;
            }
            #sidebar-title {
                color: #ffffff;
                font-size: 20px;
                font-weight: bold;
                margin-bottom: 20px;
            }
            QLabel {
                color: #2f3640;
                font-family: 'Segoe UI', Arial;
            }
            #image-preview {
                background-color: #353b48;
                border: 2px dashed #7f8fa6;
                border-radius: 8px;
                color: #dcdde1;
            }
            QPushButton {
                background-color: #7f8fa6;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #718093;
            }
            #btn-compare {
                background-color: #0097e6;
                font-weight: bold;
            }
            #btn-compare:hover {
                background-color: #00a8ff;
            }
            #btn-add {
                background-color: #44bd32;
                font-weight: bold;
            }
            #btn-add:hover {
                background-color: #4cd137;
            }
            QLineEdit {
                padding: 8px;
                border-radius: 5px;
                border: 1px solid #dcdde1;
                background-color: #ffffff;
            }
            QTableWidget {
                background-color: #ffffff;
                border-radius: 10px;
                gridline-color: #f1f2f6;
            }
            QHeaderView::section {
                background-color: #dcdde1;
                padding: 5px;
                border: 1px solid #f1f2f6;
                font-weight: bold;
            }
            #results-title {
                font-size: 24px;
                font-weight: bold;
                color: #2f3640;
                margin-bottom: 10px;
            }
            #status-bar {
                color: #7f8fa6;
                font-style: italic;
            }
        """)

    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Herraje", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            self.current_image_path = file_path
            pixmap = QPixmap(file_path)
            self.image_label.setPixmap(pixmap.scaled(
                self.image_label.size(), 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            ))
            self.status_label.setText(f"Imagen cargada: {os.path.basename(file_path)}")

    def start_comparison(self):
        if not self.current_image_path:
            QMessageBox.Warning(self, "Error", "Por favor seleccione una imagen primero.")
            return

        self.table.setRowCount(0)
        self.btn_action_toggle(False)
        
        self.worker = Worker(
            action="compare", 
            image_path=self.current_image_path,
            comparator=self.comparator,
            db=self.db
        )
        self.worker.progress.connect(self.status_label.setText)
        self.worker.finished.connect(self.show_results)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def start_addition(self):
        if not self.current_image_path:
            QMessageBox.warning(self, "Error", "Por favor seleccione una imagen primero.")
            return

        tags = self.tags_input.text()
        self.btn_action_toggle(False)
        
        self.worker = Worker(
            action="add", 
            image_path=self.current_image_path,
            tags=tags,
            comparator=self.comparator,
            db=self.db
        )
        self.worker.progress.connect(self.status_label.setText)
        self.worker.finished.connect(self.on_addition_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def show_results(self, results):
        self.table.setRowCount(len(results))
        for i, res in enumerate(results):
            self.table.setItem(i, 0, QTableWidgetItem(res['name']))
            
            # Formato de similitud
            sim_item = QTableWidgetItem(f"{res['similarity']:.2f}%")
            if res['similarity'] > 90:
                sim_item.setForeground(QColor("#44bd32"))
            elif res['similarity'] > 70:
                sim_item.setForeground(QColor("#e1b12c"))
            else:
                sim_item.setForeground(QColor("#c23616"))
            
            self.table.setItem(i, 1, sim_item)
            self.table.setItem(i, 2, QTableWidgetItem(res['tags'] or "Sin etiquetas"))
            
            # Button Details
            btn_details = QPushButton("Ver Detalle")
            btn_details.setObjectName("btn-details")
            btn_details.setFixedSize(100, 30)
            btn_details.clicked.connect(lambda _, n=res['name'], t=res['tags']: self.view_details(n, t))
            
            # Nest button in a widget for centering
            container = QWidget()
            layout = QHBoxLayout(container)
            layout.addWidget(btn_details)
            layout.setContentsMargins(0, 2, 0, 2)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setCellWidget(i, 3, container)

        self.btn_action_toggle(True)
        self.status_label.setText("Comparación finalizada.")

    def view_details(self, name, tags):
        dialog = HerrajeDetailDialog(name, tags, self)
        dialog.exec()

    def on_addition_success(self, message):
        QMessageBox.information(self, "Éxito", message)
        self.btn_action_toggle(True)
        self.status_label.setText("Registro completado.")
        self.tags_input.clear()

    def on_error(self, error_msg):
        QMessageBox.critical(self, "Error", f"Ha ocurrido un error: {error_msg}")
        self.btn_action_toggle(True)
        self.status_label.setText("Error en la operación.")

    def btn_action_toggle(self, enabled):
        self.centralWidget().setEnabled(enabled)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MarcasGanadoApp()
    window.show()
    sys.exit(app.exec())
