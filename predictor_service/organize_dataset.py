import os
import shutil
from pathlib import Path
from collections import defaultdict

dataset_path = Path("dataset")
new_dataset_path = Path("new_data")

class_mapping = {
    0: 0,
    1: 1,
    2: 1,
    3: 2,
    4: 2
}

class_names = {
    0: "nao_acidente",
    1: "moderado",
    2: "grave"
}

def process_labels_and_images(split):
    labels_dir = dataset_path / "labels" / split
    images_dir = dataset_path / "images" / split
    
    if not labels_dir.exists() or not images_dir.exists():
        print(f"Diretório {split} não encontrado. Pulando...")
        return
    
    stats = defaultdict(int)
    
    for label_file in labels_dir.glob("*.txt"):
        label_name = label_file.stem
        
        img_extensions = [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]
        image_file = None
        for ext in img_extensions:
            potential_img = images_dir / f"{label_name}{ext}"
            if potential_img.exists():
                image_file = potential_img
                break
        
        if not image_file:
            print(f"Imagem não encontrada para {label_name}, pulando...")
            continue
        
        with open(label_file, 'r') as f:
            lines = f.readlines()
        
        if not lines:
            print(f"Arquivo {label_file.name} está vazio, pulando...")
            continue
        
        all_classes = []
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 5:
                try:
                    class_id = int(parts[0])
                    if class_id in class_mapping:
                        all_classes.append(class_id)
                except ValueError:
                    continue
        
        if not all_classes:
            print(f"Nenhuma classe válida em {label_file.name}, pulando...")
            continue
        
        old_class = max(all_classes)
        new_class = class_mapping[old_class]
        class_name = class_names[new_class]
        
        new_images_dir = new_dataset_path / class_name
        new_images_dir.mkdir(parents=True, exist_ok=True)
        
        new_image_path = new_images_dir / image_file.name
        shutil.copy2(image_file, new_image_path)
        
        stats[class_name] += 1
    
    print(f"\n{split.upper()} - Estatísticas:")
    for class_name, count in sorted(stats.items()):
        print(f"  {class_name}: {count} imagens")

def main():
    if new_dataset_path.exists():
        print(f"Removendo dataset antigo em {new_dataset_path}...")
        shutil.rmtree(new_dataset_path)
    
    print("Iniciando organização do dataset...\n")
    
    print("Mapeamento de classes:")
    print("  0 (No Accident) -> 0 (nao_acidente)")
    print("  1 (Minor ~30%) -> 1 (moderado)")
    print("  2 (Moderate ~50%) -> 1 (moderado)")
    print("  3 (Severe ~70%) -> 2 (severo)")
    print("  4 (Totaled ~100%) -> 2 (severo)\n")
    
    for split in ["train", "val"]:
        print(f"\nProcessando {split}...")
        process_labels_and_images(split)
    
    print("\n" + "="*50)
    print("Organização concluída!")
    print(f"Dataset reorganizado salvo em: {new_dataset_path.absolute()}")
    print("="*50)

if __name__ == "__main__":
    main()
