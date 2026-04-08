import mysql.connector
import numpy as np
from mysql.connector import Error

class ImageDatabase:
    def __init__(self):
        try:
            # First connect without database to ensure it exists
            self.connection = mysql.connector.connect(
                host='localhost',
                user='root',
                password=''
            )
            cursor = self.connection.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS marcas_ganado")
            cursor.execute("USE marcas_ganado")
            
            # Ensure table exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS herrajes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    features BLOB NOT NULL,
                    tags TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.connection.commit()
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise
    
    def save_image_features(self, name, features, tags=""):
        """Guarda los vectores de características y tags en la base de datos."""
        try:
            cursor = self.connection.cursor()
            features_blob = features.tobytes()
            cursor.execute(
                "INSERT INTO herrajes (name, features, tags) VALUES (%s, %s, %s)",
                (name, features_blob, tags)
            )
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error al guardar en la base de datos: {e}")
            return False
    
    def get_all_images(self):
        """Obtiene todas las imágenes y sus características."""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT id, name, features, tags FROM herrajes")
            results = cursor.fetchall()
            
            images = []
            for row in results:
                features = np.frombuffer(row['features'], dtype=np.float32)
                images.append({
                    'id': row['id'],
                    'name': row['name'],
                    'features': features,
                    'tags': row['tags']
                })
            return images
        except Error as e:
            print(f"Error al obtener datos: {e}")
            return []
    
    def close(self):
        if self.connection.is_connected():
            self.connection.close()