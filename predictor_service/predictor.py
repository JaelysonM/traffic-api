import cv2
import numpy as np
import joblib
from pathlib import Path
from typing import Dict, Union
from skimage.feature import hog, local_binary_pattern

class AccidentPredictor:
    
    def __init__(self, model_dir: str = "models"):
        """Initialize predictor by loading model, scaler and PCA."""
        self.model_dir = Path(model_dir)
        
        # Atualizado para o nome do arquivo gerado no treino V3
        model_path = self.model_dir / "nb_accident_model_v3.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        data = joblib.load(model_path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.pca = data['pca']  # <--- NOVO: Necessário para o V3
        self.classes = data.get('classes', ['nao_acidente', 'moderado', 'grave'])
        self.img_size = data.get('img_size', (128, 128))
        
        # Mapeamento atualizado para as classes em português do treino
        self.class_descriptions = {
            'grave': 'Acidente Grave (Severe)',
            'moderado': 'Acidente Moderado (Moderate)',
            'nao_acidente': 'Não é Acidente (Not Accident)'
        }
    
    def extract_features(self, image_source: Union[str, np.ndarray]) -> np.ndarray:
        """Extract optimized features (LBP + HOG + Edge Density)."""
        
        # Suporta tanto path quanto imagem já carregada
        if isinstance(image_source, (str, Path)):
            img = cv2.imread(str(image_source))
            if img is None:
                raise ValueError(f"Failed to load image: {image_source}")
        else:
            img = image_source
        
        img = cv2.resize(img, self.img_size)
        features = []
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # ---------------------------------------------------------
        # 1. TEXTURA: LBP (Local Binary Patterns) - CRUCIAL V3
        # ---------------------------------------------------------
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(gray, n_points, radius, method="uniform")
        (hist_lbp, _) = np.histogram(lbp.ravel(), 
                                   bins=np.arange(0, n_points + 3), 
                                   range=(0, n_points + 2))
        
        hist_lbp = hist_lbp.astype("float")
        hist_lbp /= (hist_lbp.sum() + 1e-7)
        features.extend(hist_lbp * 5) # Peso aumentado para textura

        # ---------------------------------------------------------
        # 2. CAOS: Densidade de Bordas + Variância Laplaciana
        # ---------------------------------------------------------
        edges = cv2.Canny(gray, 100, 200)
        edge_density = np.sum(edges > 0) / edges.size
        features.append(edge_density * 10) 
        
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        features.append(laplacian_var / 1000.0)

        # ---------------------------------------------------------
        # 3. FORMA: HOG
        # ---------------------------------------------------------
        hog_features = hog(gray, orientations=9, pixels_per_cell=(16, 16),
                           cells_per_block=(2, 2), block_norm='L2-Hys', visualize=False)
        features.extend(hog_features)
        
        # ---------------------------------------------------------
        # 4. COR: HSV (Histograma Reduzido)
        # ---------------------------------------------------------
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        # Reduzido para 8 bins conforme treino V3
        hist_h = cv2.calcHist([hsv], [0], None, [8], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [8], [0, 256])
        features.extend(hist_h.flatten())
        features.extend(hist_s.flatten())
        
        return np.array(features)
    
    def predict(self, image_path: str) -> Dict:
        """Predict image class using Scaler -> PCA -> Model pipeline."""
        
        # 1. Extração
        features = self.extract_features(image_path)
        features = features.reshape(1, -1)
        
        # 2. Pipeline de Transformação (Scaler + PCA)
        # O modelo V3 exige que passemos pelo PCA antes de prever
        features_scaled = self.scaler.transform(features)
        features_pca = self.pca.transform(features_scaled)
        
        # 3. Predição
        prediction_idx = self.model.predict(features_pca)[0]
        probabilities = self.model.predict_proba(features_pca)[0]
        
        predicted_class = self.classes[prediction_idx]
        confidence = float(probabilities[prediction_idx])
        
        return {
            'classe': predicted_class,
            'descricao': self.class_descriptions.get(predicted_class, predicted_class),
            'confianca': confidence,
            'probabilidades': {
                self.classes[i]: float(probabilities[i]) 
                for i in range(len(self.classes))
            }
        }