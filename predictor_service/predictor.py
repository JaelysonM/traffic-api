import cv2
import numpy as np
import joblib
from pathlib import Path
from typing import Dict


class AccidentPredictor:
    
    def __init__(self, model_dir: str = "models"):
        """Initialize predictor by loading model and scaler."""
        self.model_dir = Path(model_dir)
        
        model_path = self.model_dir / "accident_classifier.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        data = joblib.load(model_path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.classes = data.get('classes', ['severe', 'moderate', 'not_accident'])
        
        self.class_descriptions = {
            'severe': 'Severe Traffic Accident',
            'moderate': 'Moderate Traffic Accident',
            'not_accident': 'Not an Accident'
        }
    
    def extract_features(self, image_path: str) -> np.ndarray:
        """Extract features from image."""
        img = cv2.imread(str(image_path))
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        img = cv2.resize(img, (128, 128))
        
        features = []
        
        for channel in range(3):
            hist = cv2.calcHist([img], [channel], None, [32], [0, 256])
            features.extend(hist.flatten())
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        edge_mean = np.mean(edges)
        edge_std = np.std(edges)
        features.extend([edge_density, edge_mean, edge_std])
        
        features.extend([np.mean(gray), np.std(gray), np.var(gray)])
        
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        features.extend([np.mean(hsv[:,:,0]), np.mean(hsv[:,:,1]), np.mean(hsv[:,:,2])])
        
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        features.extend([np.mean(laplacian), np.var(laplacian)])
        
        return np.array(features)
    
    def predict(self, image_path: str) -> Dict:
        """Predict image class."""
        features = self.extract_features(image_path)
        features = features.reshape(1, -1)
        
        features_scaled = self.scaler.transform(features)
        
        prediction = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]
        
        predicted_class = self.classes[prediction]
        confidence = float(probabilities[prediction])
        
        return {
            'classe': predicted_class,
            'descricao': self.class_descriptions[predicted_class],
            'confianca': confidence,
            'probabilidades': {
                self.classes[i]: float(probabilities[i]) 
                for i in range(len(self.classes))
            }
        }
