import cv2
import numpy as np
import joblib
from pathlib import Path
from typing import Dict
from skimage.feature import hog, local_binary_pattern
from src.trafficapi.domain.ports.services.predictor import (
    PredictorServiceInterface,
)


class AccidentPredictorService(PredictorServiceInterface):
    def __init__(self):
        self.model_dir = Path("predictor_service/models")
        model_path = self.model_dir / "nb_accident_model_v3.pkl"

        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")

        data = joblib.load(model_path)
        self.model = data["model"]
        self.scaler = data["scaler"]
        self.pca = data["pca"]

        self.classes = ["not_accident", "moderate", "severe"]
        self.img_size = data.get("img_size", (128, 128))

    def _extract_features(self, image_path: str) -> np.ndarray:
        img = cv2.imread(str(image_path))
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")

        img = cv2.resize(img, self.img_size)
        features = []
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(gray, n_points, radius, method="uniform")
        (hist_lbp, _) = np.histogram(
            lbp.ravel(),
            bins=np.arange(0, n_points + 3),
            range=(0, n_points + 2),
        )
        hist_lbp = hist_lbp.astype("float")
        hist_lbp /= (hist_lbp.sum() + 1e-7)
        features.extend(hist_lbp * 5)

        edges = cv2.Canny(gray, 100, 200)
        edge_density = np.sum(edges > 0) / edges.size
        features.append(edge_density * 10)

        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        features.append(laplacian_var / 1000.0)

        hog_features = hog(
            gray,
            orientations=9,
            pixels_per_cell=(16, 16),
            cells_per_block=(2, 2),
            block_norm="L2-Hys",
            visualize=False,
        )
        features.extend(hog_features)

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hist_h = cv2.calcHist([hsv], [0], None, [8], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [8], [0, 256])
        features.extend(hist_h.flatten())
        features.extend(hist_s.flatten())

        return np.array(features)

    def predict(self, image_path: str) -> Dict:
        features = self._extract_features(image_path)
        features = features.reshape(1, -1)

        features_scaled = self.scaler.transform(features)
        features_pca = self.pca.transform(features_scaled)

        prediction = self.model.predict(features_pca)[0]
    
        probabilities = self.model.predict_proba(features_pca)[0]

        predicted_class = self.classes[prediction]
        confidence = float(probabilities[prediction])

        return {
            "class": predicted_class,
            "confidence": confidence,
            "probabilities": {
                self.classes[i]: float(probabilities[i])
                for i in range(len(self.classes))
            },
        }