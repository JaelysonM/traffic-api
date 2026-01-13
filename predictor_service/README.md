# 🚗 Predictor Service - API de Classificação de Acidentes

API REST para classificar imagens de acidentes de trânsito em três categorias:
- **Grave**: Acidentes com danos severos
- **Moderado**: Acidentes com danos médios
- **Não Acidente**: Situações de trânsito normal ou objetos na via

## 🎯 Modelo

- **Algoritmo**: Gaussian Naive Bayes
- **Features**: HOG, LBP, Histogramas de Cor, Bordas, Textura
- **Acurácia**: ~60% (3 classes)
- **Redução Dimensional**: PCA (150 componentes)

## 📦 Instalação

```bash
make install
```

Ou manualmente:
```bash
pip install -r requirements.txt
```

## 🚀 Uso

### 1. Treinar o Modelo

```bash
make train
```

### 2. Iniciar a API

```bash
make run
```

A API estará disponível em: `http://localhost:8000`

### 3. Fazer Predição

**Via cURL:**
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@imagem.jpg"
```

**Via Python:**
```python
import requests

url = "http://localhost:8000/predict"
files = {"file": open("imagem.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**Resposta:**
```json
{
  "success": true,
  "filename": "imagem.jpg",
  "resultado": {
    "classe": "grave",
    "descricao": "Acidente de Trânsito GRAVE",
    "confianca": 0.67,
    "probabilidades": {
      "grave": 0.67,
      "moderado": 0.25,
      "nao_acidente": 0.08
    }
  }
}
```

## 📋 Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Informações da API |
| GET | `/health` | Status da API e modelo |
| POST | `/predict` | Classificar imagem |

## 🧪 Testar

```bash
make test
```

## 🧹 Limpar

```bash
make clean
```

## 📊 Datasets Utilizados

O modelo foi treinado com imagens dos seguintes datasets:

1. **Severity Accident Detection (Finalized)**
   - Usado para classificar acidentes severos e moderados
   - Fonte: https://universe.roboflow.com/razan-sendi/severity-accident-detection--finalized

2. **Accident Detection Dataset**
   - Usado para classificar situações de não-acidente
   - Fonte: https://universe.roboflow.com/vyshnavprojects/accident-detection-uaotj

## 📁 Estrutura

```
predictor_service/
├── app.py              # API FastAPI
├── predictor.py        # Classe de predição
├── requirements.txt    # Dependências
├── Makefile           # Comandos úteis
└── README.md          # Esta documentação
```

## ⚙️ Requisitos

- Python 3.8+
- Modelo treinado em `../models/accident_classifier_advanced.pkl`
- Scaler em `../models/scaler_advanced.pkl`
- PCA em `../models/pca_advanced.pkl`

## 🔧 Configuração

A API usa configurações padrão:
- Host: `0.0.0.0`
- Port: `8000`
- Reload: `true` (desenvolvimento)

Para produção, use:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📝 Logs

A API registra automaticamente:
- Carregamento do modelo
- Requisições recebidas
- Erros de processamento

## 🐛 Troubleshooting

**Erro: Modelo não carregado**
```bash
# Execute o treinamento primeiro
make train
```

**Erro: Porta 8000 em uso**
```bash
# Use outra porta
uvicorn app:app --port 8001
```

## 📄 Licença

Projeto acadêmico - Universidade Federal
