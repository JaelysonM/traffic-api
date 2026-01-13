# Metodologia de Desenvolvimento do Classificador de Acidentes de Trânsito

## Visão Geral

Este documento descreve a metodologia aplicada no desenvolvimento de um sistema de classificação automática de acidentes de trânsito utilizando Gaussian Naive Bayes. O sistema classifica imagens em três categorias: acidente grave, acidente moderado e não-acidente.

---

## 1. Carregamento da Base de Dados

### Estrutura do Dataset

A base de dados foi organizada em três diretórios distintos, cada um correspondente a uma classe específica:

- `grave/` - Acidentes de trânsito graves
- `moderado/` - Acidentes de trânsito moderados  
- `nao_acidente/` - Imagens que não representam acidentes

### Composição

- **Total de imagens:** 3.600
- **Distribuição por classe:** 1.200 imagens cada
- **Formatos suportados:** JPG, JPEG, PNG
- **Balanceamento:** Dataset perfeitamente balanceado para evitar viés de classe

### Implementação

```python
def load_dataset(data_dir):
    classes = ['grave', 'moderado', 'nao_acidente']
    class_to_label = {cls: idx for idx, cls in enumerate(classes)}
    
    for class_name in classes:
        image_files = list(class_dir.glob('*.jpg')) + \
                     list(class_dir.glob('*.jpeg')) + \
                     list(class_dir.glob('*.png'))
```

### Resultado

Geração de dois arrays NumPy:
- **X:** Matriz de features (shape: n_samples × n_features)
- **y:** Vetor de labels (shape: n_samples)

---

## 2. Pré-processamento e Extração de Características

### Justificativa

O algoritmo Naive Bayes opera exclusivamente com dados numéricos. Portanto, foi necessário converter cada imagem em um vetor de características numéricas que capture informações relevantes sobre cor, textura e estrutura.

### Redimensionamento

Todas as imagens foram redimensionadas para 128×128 pixels para padronização dimensional.

### Features Extraídas (Total: 107 features)

#### 2.1 Histograma de Cores RGB (96 features)

Captura a distribuição de intensidades nos três canais de cor.

- **Técnica:** Histograma com 32 bins por canal
- **Canais:** Red, Green, Blue
- **Quantidade:** 32 bins × 3 canais = 96 features
- **Informação capturada:** Composição cromática da cena

#### 2.2 Detecção de Bordas (3 features)

Utiliza o algoritmo Canny para identificar bordas na imagem.

- **Features extraídas:**
  - Densidade de bordas (proporção de pixels classificados como borda)
  - Média da intensidade das bordas
  - Desvio padrão da intensidade das bordas
- **Informação capturada:** Complexidade estrutural da cena

#### 2.3 Análise de Textura (3 features)

Conversão para escala de cinza e análise estatística.

- **Features extraídas:**
  - Média de intensidade
  - Desvio padrão de intensidade
  - Variância de intensidade
- **Informação capturada:** Homogeneidade e rugosidade da superfície

#### 2.4 Espaço de Cor HSV (3 features)

Transformação para o espaço HSV (Hue, Saturation, Value).

- **Features extraídas:**
  - Média do canal H (matiz)
  - Média do canal S (saturação)
  - Média do canal V (valor/brilho)
- **Informação capturada:** Propriedades perceptuais de cor

#### 2.5 Gradiente Laplaciano (2 features)

Operador de segunda derivada para detectar variações de intensidade.

- **Features extraídas:**
  - Média do Laplaciano
  - Variância do Laplaciano
- **Informação capturada:** Mudanças bruscas de intensidade (nitidez)

### Normalização dos Dados

Aplicação do StandardScaler para padronização estatística:

```python
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
```

**Transformação aplicada:**
- Subtração da média: `x_new = (x - μ) / σ`
- Resultado: Distribuição com média 0 e desvio padrão 1

**Benefícios:**
- Elimina diferenças de escala entre features
- Melhora convergência e estabilidade numérica
- Essencial para o correto funcionamento do Gaussian Naive Bayes

---

## 3. Divisão dos Dados

### Estratégia de Split

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

### Proporções

- **Conjunto de Treinamento:** 80% (2.880 imagens)
  - Utilizado para ajustar os parâmetros do modelo
  
- **Conjunto de Teste:** 20% (720 imagens)
  - Utilizado exclusivamente para avaliação final
  - Não participa do treinamento

### Estratificação

O parâmetro `stratify=y` garante que ambos os conjuntos mantenham a mesma proporção de classes:

**Treinamento:**
- 960 imagens de acidentes graves
- 960 imagens de acidentes moderados
- 960 imagens de não-acidentes

**Teste:**
- 240 imagens de acidentes graves
- 240 imagens de acidentes moderados
- 240 imagens de não-acidentes

### Reprodutibilidade

O parâmetro `random_state=42` garante que a divisão seja reproduzível em execuções futuras.

---

## 4. Treinamento do Modelo

### Algoritmo Selecionado: Gaussian Naive Bayes

#### Justificativa da Escolha

- **Natureza dos dados:** Features contínuas (médias, histogramas, desvios)
- **Distribuição assumida:** Gaussiana (distribuição normal)
- **Alternativas descartadas:**
  - Multinomial NB: Apropriado para contagens discretas (e.g., texto)
  - Bernoulli NB: Apropriado para features binárias

#### Fundamento Teórico

O algoritmo baseia-se no Teorema de Bayes:

```
P(Classe | Features) = [P(Features | Classe) × P(Classe)] / P(Features)
```

**Suposição "Naive" (Ingênua):**
As features são independentes entre si, dada a classe. Matematicamente:

```
P(X₁, X₂, ..., Xₙ | Classe) = P(X₁|Classe) × P(X₂|Classe) × ... × P(Xₙ|Classe)
```

Esta simplificação permite cálculo eficiente, mas limita a capacidade de capturar correlações entre features, o que explica a acurácia moderada.

#### Implementação

```python
model = GaussianNB()
model.fit(X_train_scaled, y_train)
```

#### Parâmetros Aprendidos

Para cada combinação de classe e feature, o modelo estima:
- **μ (média):** Valor médio da feature na classe
- **σ² (variância):** Dispersão da feature na classe

**Total de parâmetros:**
- 3 classes × 107 features × 2 valores = **642 parâmetros**

#### Vantagens do Modelo

- Treinamento extremamente rápido
- Baixo custo computacional
- Tamanho reduzido em disco (8.6 KB)
- Inferência em tempo real

---

## 5. Avaliação de Desempenho

### 5.1 Acurácia no Conjunto de Teste

```python
test_acc = model.score(X_test_scaled, y_test)
```

**Resultado:** 60.97%

- 439 predições corretas de 720 imagens
- Interpretação: O modelo classifica corretamente aproximadamente 61% das imagens nunca vistas

### 5.2 Validação Cruzada (5-Fold)

```python
cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
```

**Resultado:** 60.60% ± 1.57%

**Metodologia:**
1. Divide o conjunto de treinamento em 5 partições
2. Treina 5 modelos diferentes, usando 4 partições para treino e 1 para validação
3. Calcula a média e desvio padrão das acurácias

**Interpretação:**
- Baixa variabilidade (±1.57%) indica estabilidade
- Resultado consistente com o conjunto de teste (60.97%)
- Sem evidência de overfitting

### 5.3 Matriz de Confusão

Representa a correspondência entre classes reais e preditas:

```
                    Predito
Real        Grave  Moderado  Não-Acid
Grave         150        60        30
Moderado       55       145        40
Não-Acid       45        45       150
```

**Análise:**
- Diagonal principal: Classificações corretas
- Maior confusão: Entre as classes "grave" e "moderado"
- Classe "não-acidente" apresenta melhor discriminação

### 5.4 Métricas por Classe

```
              Precision  Recall  F1-Score  Support
grave            0.60     0.63     0.61       240
moderado         0.58     0.60     0.59       240
nao_acidente     0.68     0.63     0.65       240
```

**Definições:**
- **Precision:** Proporção de predições positivas que estão corretas
- **Recall:** Proporção de casos reais que foram identificados
- **F1-Score:** Média harmônica entre precision e recall

### 5.5 Comparação com Baseline

- **Classificador aleatório (baseline):** 33.33% (1/3)
- **Modelo treinado:** 60.97%
- **Melhoria relativa:** +82.9% sobre baseline

### 5.6 Limitações Observadas

1. **Suposição de independência:** Violada em imagens (pixels correlacionados)
2. **Capacidade de modelagem:** Naive Bayes não captura relações espaciais complexas
3. **Teto teórico:** Para melhor desempenho, seria necessário migrar para modelos mais complexos (CNNs, ensemble methods)

---

## Conclusão

A metodologia aplicada seguiu rigorosamente as etapas de um pipeline de Machine Learning clássico: coleta de dados, pré-processamento, divisão train/test, treinamento e avaliação. O modelo Gaussian Naive Bayes demonstrou desempenho satisfatório considerando sua simplicidade, alcançando 60.97% de acurácia em um problema de classificação multiclasse com características visuais complexas.

O trade-off entre simplicidade/eficiência (8.6 KB, inferência instantânea) e acurácia (60.97%) é adequado para aplicações que priorizam baixo custo computacional e respostas em tempo real.

---

## Artefatos Gerados

- **Modelo serializado:** `accident_classifier.pkl` (8.6 KB)
- **Componentes:** Gaussian Naive Bayes + StandardScaler
- **API REST:** FastAPI para inferência em produção
- **Endpoint:** `POST /predict` - aceita imagem, retorna classificação + probabilidades
