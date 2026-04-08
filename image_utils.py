import numpy as np
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.models import Model
from sklearn.metrics.pairwise import cosine_similarity

class ImageComparator:
    def __init__(self):
        self.model = EfficientNetB0(weights='imagenet', include_top=False, pooling='avg')
    
    def extract_features(self, img_path):
        """Extrae características de una imagen."""
        img = image.load_img(img_path, target_size=(224, 224))
        x = image.img_to_array(img)
        x = preprocess_input(x)
        x = np.expand_dims(x, axis=0)
        features = self.model.predict(x)
        return features.flatten()
    
    def compare(self, features1, features2, threshold=0.85):
        """Compara dos vectores de características."""
        similarity = cosine_similarity(
            features1.reshape(1, -1),
            features2.reshape(1, -1)
        )[0][0]
        return similarity >= threshold, similarity