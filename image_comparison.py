import numpy as np
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.models import Model
from sklearn.metrics.pairwise import cosine_similarity

import imagehash
from PIL import Image

def load_model():
    """Carga el modelo EfficientNet."""
    return EfficientNetB0(weights='imagenet', include_top=False, pooling='avg')

def extract_features(img_path, model):
    """Extrae características de una imagen."""
    img = image.load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = preprocess_input(x)
    x = np.expand_dims(x, axis=0)
    features = model.predict(x)
    return features.flatten()

def compare_images(img1_path, img2_path, threshold=0.85):
    """Compara dos imágenes y devuelve similitud."""
    model = load_model()
    features1 = extract_features(img1_path, model).reshape(1, -1)
    features2 = extract_features(img2_path, model).reshape(1, -1)
    similarity = cosine_similarity(features1, features2)[0][0]
    return similarity >= threshold, similarity

def compare_hash(img1_path, img2_path, threshold=0.85):
    hash1 = imagehash.average_hash(Image.open(img1_path))
    hash2 = imagehash.average_hash(Image.open(img2_path))
    return hash1 - hash2 < threshold, hash1 - hash2