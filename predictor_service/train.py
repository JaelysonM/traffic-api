#!/usr/bin/env python3

import os
import cv2
import numpy as np
import joblib
from tqdm import tqdm
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PowerTransformer
from sklearn.decomposition import PCA
from sklearn.utils import resample
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from skimage.feature import hog, local_binary_pattern

# --- CONFIGURAÇÕES ---
DATASET_DIR = "./data"
MODEL_DIR = "models"
IMG_SIZE = (128, 128)
CLASSES = ['nao_acidente', 'moderado', 'grave']

def extract_features(image_path):
    """
    Extração de features V3.0 - Focada em TEXTURA (LBP) e CAOS (Bordas).
    """
    try:
        img = cv2.imread(str(image_path))
        if img is None: return None
        img = cv2.resize(img, IMG_SIZE)
        
        features = []
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # ---------------------------------------------------------
        # 1. TEXTURA: LBP (Local Binary Patterns) - A ARMA SECRETA
        # ---------------------------------------------------------
        # Diferencia metal apenas "ondulado" (moderado) de metal "esmagado" (grave).
        # O LBP analisa a rugosidade da superfície.
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(gray, n_points, radius, method="uniform")
        (hist_lbp, _) = np.histogram(lbp.ravel(), 
                                   bins=np.arange(0, n_points + 3), 
                                   range=(0, n_points + 2))
        
        # Normaliza o histograma LBP (importante para invariância)
        hist_lbp = hist_lbp.astype("float")
        hist_lbp /= (hist_lbp.sum() + 1e-7)
        features.extend(hist_lbp * 5) # Peso 5x para dar destaque à textura

        # ---------------------------------------------------------
        # 2. CAOS: Densidade e Variância de Bordas
        # ---------------------------------------------------------
        edges = cv2.Canny(gray, 100, 200)
        edge_density = np.sum(edges > 0) / edges.size
        features.append(edge_density * 10) 
        
        # Variância do Laplaciano (Mede se a imagem tem muitos picos de frequência/quebra)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        features.append(laplacian_var / 1000.0) # Normalizando escala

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
        hist_h = cv2.calcHist([hsv], [0], None, [8], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [8], [0, 256])
        features.extend(hist_h.flatten())
        features.extend(hist_s.flatten())

        return np.array(features)
        
    except Exception as e:
        print(f"X - Erro em {image_path}: {e}")
        return None

def load_and_balance_data(data_dir):
    print("\n" + "="*60)
    print(f"CARREGANDO DATASET COM LBP (TEXTURA) + HOG...")
    print("="*60)
    
    data_by_class = {}
    
    # Leitura
    for label_idx, class_name in enumerate(CLASSES):
        class_path = os.path.join(data_dir, class_name)
        if not os.path.exists(class_path):
            print(f"ERRO: Pasta não encontrada: {class_path}")
            continue
            
        data_by_class[label_idx] = []
        files = [f for f in os.listdir(class_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        print(f"-> Classe '{class_name}': {len(files)} imagens.")
        
        for file in tqdm(files, desc=f"Lendo {class_name}"):
            img_path = os.path.join(class_path, file)
            feats = extract_features(img_path)
            if feats is not None:
                data_by_class[label_idx].append(feats)

    # Balanceamento
    counts = [len(v) for v in data_by_class.values()]
    if not counts: raise ValueError("Nenhuma imagem!")
    max_samples = max(counts)
    
    print(f"\nBalanceando todas as classes para {max_samples} amostras...")
    X_final, y_final = [], []

    for label_idx, features_list in data_by_class.items():
        if len(features_list) == 0: continue
        
        # Resample
        feats_resampled = resample(features_list, replace=True, n_samples=max_samples, random_state=42)
        X_final.extend(feats_resampled)
        y_final.extend([label_idx] * max_samples)

    return np.array(X_final), np.array(y_final)

def train_pipeline(X, y):
    print("\n" + "="*60)
    print("TREINANDO MODELO OTIMIZADO")
    print("="*60)

    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # 1. PowerTransformer (Melhor que StandardScaler para NB)
    print("1. Ajustando distribuição (PowerTransformer)...")
    scaler = PowerTransformer(method='yeo-johnson', standardize=True)
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 2. PCA
    print("2. Reduzindo ruído (PCA 95%)...")
    pca = PCA(n_components=0.95)
    X_train_pca = pca.fit_transform(X_train_scaled)
    X_test_pca = pca.transform(X_test_scaled)
    print(f"   Features: {X_train.shape[1]} -> {X_train_pca.shape[1]}")

    # 3. Gaussian Naive Bayes
    print("3. Treinando GaussianNB...")
    model = GaussianNB(var_smoothing=1e-9)
    model.fit(X_train_pca, y_train)

    # Avaliação
    y_pred = model.predict(X_test_pca)
    acc = accuracy_score(y_test, y_pred)
    
    print("\n" + "="*60)
    print(f"ACURÁCIA FINAL: {acc:.2%}")
    print("="*60)
    
    print("\nRelatório:")
    print(classification_report(y_test, y_pred, target_names=CLASSES))
    
    print("\nMatriz de Confusão (Linha=Real, Coluna=Previsto):")
    print(confusion_matrix(y_test, y_pred))

    return model, scaler, pca

def save_artifacts(model, scaler, pca):
    if not os.path.exists(MODEL_DIR): os.makedirs(MODEL_DIR)
    path = os.path.join(MODEL_DIR, "nb_accident_model_v3.pkl")
    
    joblib.dump({
        'model': model, 'scaler': scaler, 'pca': pca,
        'classes': CLASSES, 'img_size': IMG_SIZE
    }, path)
    print(f"\nSalvo em: {path}")

if __name__ == "__main__":
    X, y = load_and_balance_data(DATASET_DIR)
    if len(X) > 0:
        model, scaler, pca = train_pipeline(X, y)
        save_artifacts(model, scaler, pca)