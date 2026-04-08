import argparse
from image_comparison import compare_images
from image_comparison import compare_hash

def main():
    parser = argparse.ArgumentParser(description='Compara dos imágenes usando EfficientNet.')
    parser.add_argument('imagen1', type=str, help='Ruta de la primera imagen')
    parser.add_argument('imagen2', type=str, help='Ruta de la segunda imagen')
    parser.add_argument('--threshold', type=float, default=0.85, help='Umbral de similitud (0.0 a 1.0)')
    args = parser.parse_args()

    son_similares, similitud = compare_images(args.imagen1, args.imagen2, args.threshold)

    '''son_similares, similitud = compare_hash(args.imagen1, args.imagen2, args.threshold)'''
    
    print(f"\nResultado:")
    print(f" - Imagen 1: {args.imagen1}")
    print(f" - Imagen 2: {args.imagen2}")
    print(f" - Similitud: {similitud:.4f}")
    print(f" - ¿Son similares? {'✅ Sí' if son_similares else '❌ No'} (threshold={args.threshold})")

if __name__ == "__main__":
    main()