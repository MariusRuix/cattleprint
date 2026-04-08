import argparse
from database import ImageDatabase
from image_utils import ImageComparator
import os

def main():
    parser = argparse.ArgumentParser(description='Compara imágenes con EfficientNet y MySQL.')
    parser.add_argument('action', choices=['add', 'compare'], help='Acción a realizar')
    parser.add_argument('--image', type=str, help='Ruta de la imagen a procesar')
    parser.add_argument('--threshold', type=float, default=0.85, help='Umbral de similitud')
    args = parser.parse_args()

    db = ImageDatabase()
    comparator = ImageComparator()

    if args.action == 'add':
        # Añadir imagen a la base de datos
        if not os.path.exists(args.image):
            print(f"Error: El archivo {args.image} no existe.")
            return
        
        features = comparator.extract_features(args.image)
        image_name = os.path.basename(args.image)
        if db.save_image_features(image_name, features):
            print(f"✅ Imagen '{image_name}' añadida a la base de datos.")
        else:
            print("❌ Error al guardar la imagen.")

    elif args.action == 'compare':
        # Comparar con imágenes en la base de datos
        if not os.path.exists(args.image):
            print(f"Error: El archivo {args.image} no existe.")
            return
        
        input_features = comparator.extract_features(args.image)
        images = db.get_all_images()

        print(f"\n🔍 Comparando con {len(images)} imágenes en la base de datos:")
        for img in images:
            is_similar, similarity = comparator.compare(input_features, img['features'], args.threshold)
            status = "✅" if is_similar else "❌"
            print(f"{status} {img['name']} - Similitud: {similarity:.4f}")

    db.close()

if __name__ == "__main__":
    main()