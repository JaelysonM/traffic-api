#!/usr/bin/env python3

import cv2
import numpy as np
from pathlib import Path
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
from tqdm import tqdm


def extract_features(image_path):
    """Extract optimized features from image."""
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


def load_dataset(data_dir):
    """Load dataset from grave/, moderado/, nao_acidente/ folders."""
    data_path = Path(data_dir)
    
    classes = ['grave', 'moderado', 'nao_acidente']
    class_to_label = {cls: idx for idx, cls in enumerate(classes)}
    
    X_list = []
    y_list = []
    
    print("\nLoading dataset...")
    print("-" * 70)
    
    for class_name in classes:
        class_dir = data_path / class_name
        if not class_dir.exists():
            print(f"Warning: Directory not found: {class_dir}")
            continue
        
        image_files = list(class_dir.glob('*.jpg')) + \
                     list(class_dir.glob('*.jpeg')) + \
                     list(class_dir.glob('*.png'))
        
        print(f"\n{class_name}: {len(image_files)} images")
        
        for img_path in tqdm(image_files, desc=f"Processing {class_name}"):
            try:
                features = extract_features(img_path)
                X_list.append(features)
                y_list.append(class_to_label[class_name])
            except Exception as e:
                print(f"\nError processing {img_path.name}: {e}")
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    print(f"\nDataset loaded: {len(X)} images, {X.shape[1]} features")
    
    for class_name, label in class_to_label.items():
        count = np.sum(y == label)
        print(f"  {class_name}: {count} images")
    
    return X, y, classes


def train_model(X, y, classes):
    """Train Gaussian Naive Bayes model."""
    print("\n" + "="*70)
    print("Training Gaussian Naive Bayes")
    print("="*70)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nData split: {len(X_train)} train / {len(X_test)} test")
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = GaussianNB()
    model.fit(X_train_scaled, y_train)
    
    train_acc = model.score(X_train_scaled, y_train)
    test_acc = model.score(X_test_scaled, y_test)
    
    print(f"\nTrain accuracy: {train_acc:.2%}")
    print(f"Test accuracy:  {test_acc:.2%}")
    
    print(f"\nCross-validation (5-fold)...")
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
    print(f"Mean: {cv_scores.mean():.2%} (+/- {cv_scores.std():.2%})")
    
    y_pred = model.predict(X_test_scaled)
    
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=classes))
    
    print(f"\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    
    return model, scaler, test_acc


def save_model(model, scaler, classes, output_dir='models'):
    """Save model, scaler and classes in a single file."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    model_path = f"{output_dir}/accident_classifier.pkl"
    
    joblib.dump({
        'model': model,
        'scaler': scaler,
        'classes': classes
    }, model_path)
    
    print(f"\nModel saved: {model_path}")


def main():
    print("\n" + "="*70)
    print("Traffic Accident Classifier Training")
    print("Gaussian Naive Bayes")
    print("="*70)
    
    X, y, classes = load_dataset('data')
    
    model, scaler, test_acc = train_model(X, y, classes)
    
    save_model(model, scaler, classes, 'models')
    
    print("\n" + "="*70)
    print("Training complete")
    print("="*70)
    print(f"\nFinal test accuracy: {test_acc:.2%}")
    
    if test_acc >= 0.80:
        print("Target accuracy of 80% achieved")
    elif test_acc >= 0.70:
        print("Good performance, close to 80% target")
    else:
        print(f"Target: 80% | Achieved: {test_acc:.2%}")
        print("Note: Consider balancing classes or adding more training data")
    
    print("\nUsage:")
    print("  from predictor import AccidentPredictor")
    print("  predictor = AccidentPredictor('models')")
    print("  result = predictor.predict('image.jpg')")
    print()


if __name__ == "__main__":
    main()
