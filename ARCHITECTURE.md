# Arquitetura do Backend - Traffic API

## 📋 Visão Geral

API desenvolvida com **FastAPI** seguindo os princípios da **Arquitetura Hexagonal (Ports and Adapters)**, garantindo alta manutenibilidade, testabilidade e separação de responsabilidades.

## 🛠️ Stack Tecnológica

### Core Framework
- **FastAPI** `0.110.0` - Framework web moderno e de alta performance
- **Python** `3.9` - Linguagem de programação

### Banco de Dados
- **SQLAlchemy** `1.4.35` - ORM com mapeamento imperativo
- **PostgreSQL** - Banco de dados relacional (via psycopg2-binary)
- **Alembic** - Gerenciamento de migrações

### Machine Learning
- **OpenCV Headless** `4.8.1.78` - Processamento de imagens
- **scikit-learn** `1.5.2` - Modelo de classificação de acidentes
- **NumPy** `1.26.4` - Operações numéricas
- **joblib** `1.4.2` - Serialização de modelos
- **Pillow** `10.4.0` - Manipulação de imagens

### Autenticação & Segurança
- **python-jose** - JWT token generation
- **passlib** com **bcrypt** `4.0.1` - Hash de senhas
- **HTTPBearer** - Esquema de autenticação

### Injeção de Dependências
- **dependency-injector** - Container IoC para gerenciamento de dependências

### Storage
- **boto3** `1.33.0` - Integração com S3/MinIO para armazenamento de arquivos

### Notificações
- **fastapi-mail** `1.2.5` - Envio de emails
- **Jinja2** `3.1.2` - Templates de email

### GraphQL (Opcional)
- **strawberry-graphql** `0.114.0` - API GraphQL

### Servidor
- **Uvicorn** `0.17.6` - Servidor ASGI de alta performance

### Desenvolvimento
- **pytest** `7.1.2` - Framework de testes
- **pytest-cov** `3.0.0` - Cobertura de testes
- **black** `23.3.0` - Formatação de código
- **flake8** - Linter
- **pre-commit** `2.18.1` - Git hooks

## 🏗️ Arquitetura Hexagonal

### Estrutura de Pastas

```
src/trafficapi/
├── domain/                    # Camada de Domínio (Core)
│   ├── entities/             # Entidades do domínio
│   ├── dtos/                 # Data Transfer Objects
│   ├── ports/                # Interfaces (Portas)
│   │   ├── repositories/     # Interfaces de repositórios
│   │   ├── services/         # Interfaces de serviços
│   │   └── use_cases/        # Interfaces de casos de uso
│   └── shared/               # Utilitários compartilhados
│
├── adapters/                  # Camada de Adaptadores
│   ├── db/                   # Adaptadores de banco de dados
│   │   ├── models/           # Modelos SQLAlchemy
│   │   └── orm.py            # Mapeamento ORM
│   ├── entrypoints/          # Pontos de entrada
│   │   └── api/              # Endpoints HTTP
│   │       └── v1/           # Versão 1 da API
│   ├── repositories/         # Implementações de repositórios
│   ├── services/             # Implementações de serviços externos
│   ├── unit_of_works/        # Implementações de UoW
│   └── use_cases/            # Implementações de casos de uso
│
└── config/                    # Configurações
    ├── containers.py         # Container de injeção de dependências
    └── settings.py           # Configurações da aplicação
```

### Camadas da Arquitetura

#### 1. Domain (Domínio)
- **Entities**: Modelos de domínio puros (dataclasses)
- **DTOs**: Objetos de transferência de dados (Pydantic models)
- **Ports**: Interfaces que definem contratos
- **Shared**: Validadores, utilitários, hasher, security

#### 2. Adapters (Adaptadores)
- **DB**: Tabelas SQLAlchemy e mapeamento ORM imperativo
- **Repositories**: Implementações de acesso a dados
- **Use Cases**: Lógica de negócio
- **Services**: Serviços externos (storage, predictor, email)
- **Entrypoints**: Controllers FastAPI

#### 3. Config (Configuração)
- **Containers**: Injeção de dependências (Singleton/Factory)
- **Settings**: Variáveis de ambiente

## 📡 API Endpoints

### Base URL
```
http://localhost:8000/v1
```

### 🔐 Autenticação (`/v1/auth`)

| Método | Endpoint | Descrição | Autenticação |
|--------|----------|-----------|--------------|
| `POST` | `/login` | Login de usuário | Não |
| `GET` | `/me` | Dados do usuário autenticado | Bearer Token |
| `PUT` | `/me` | Atualizar dados do usuário | Bearer Token |
| `POST` | `/refresh` | Renovar access token | Refresh Token |
| `POST` | `/forgot-password` | Solicitar recuperação de senha | Não |
| `PUT` | `/recover-password` | Redefinir senha | Token de recuperação |

### 👥 Usuários (`/v1/users`)

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `POST` | `/` | Criar usuário | `create_user` ou Admin |
| `GET` | `/` | Listar usuários (paginado) | `read_user` ou Admin |
| `GET` | `/{id}` | Buscar usuário por ID | `read_user` ou Admin |
| `PUT` | `/{id}` | Atualizar usuário | `edit_user` ou Admin |
| `DELETE` | `/{id}` | Desativar usuário (soft delete) | `delete_user` ou Admin |
| `POST` | `/{id}/activate` | Reativar usuário | `edit_user` ou Admin |

### 👤 Grupos (`/v1/groups`)

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `GET` | `/` | Listar grupos | `read_group` ou Admin |
| `POST` | `/` | Criar grupo | `create_group` ou Admin |
| `PUT` | `/{id}` | Atualizar grupo | `edit_group` ou Admin |

### 🔑 Permissões (`/v1/permissions`)

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `GET` | `/` | Listar permissões | Autenticado |

### 🚦 Processamento de Acidentes (`/v1/accident-processings`)

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `POST` | `/process` | Processar imagem de acidente | `create_accident_processing` ou Admin |
| `GET` | `/` | Listar processamentos (paginado) | `read_accident_processing` ou Admin |
| `GET` | `/{id}` | Buscar processamento por ID | `read_accident_processing` ou Admin |

#### Detalhes do Endpoint de Processamento

**POST `/v1/accident-processings/process`**

```http
Content-Type: multipart/form-data
Authorization: Bearer {token}

image: file (jpg/png)
```

**Response:**
```json
{
  "message": "Imagem processada com sucesso",
  "code": "image_processed",
  "success": true,
  "status_code": 200,
  "details": {
    "classe": "grave|moderado|nao_acidente",
    "confianca": 0.95,
    "probabilidades": {
      "grave": 0.95,
      "moderado": 0.03,
      "nao_acidente": 0.02
    }
  }
}
```

### 🚀 Rate Limit (`/v1/rate-limit`)

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `GET` | `/` | Status do rate limiter | Admin |
| `POST` | `/clear` | Limpar rate limit de um usuário | Admin |
| `GET` | `/stats` | Estatísticas de uso | Admin |

## 🔒 Sistema de Autenticação

### JWT Tokens
- **Access Token**: Válido por tempo limitado
- **Refresh Token**: Armazenado no banco de dados
- **Bearer Authentication**: Header `Authorization: Bearer {token}`

### Middleware de Autenticação
- `BearerTokenAuthBackend`: Valida tokens JWT
- `AuthenticationMiddleware`: Injeta usuário autenticado

### Sistema de Permissões
- **IsAuthenticated**: Valida se usuário está autenticado
- **IsAdministrator**: Valida se usuário é admin
- **HasObjectPermission**: Valida permissão específica
- **And/Or**: Combinação de múltiplas permissões

## 🤖 Machine Learning - Classificador de Acidentes

### Modelo
- **Algoritmo**: Gaussian Naive Bayes (scikit-learn)
- **Features**: Histogramas de cores, detecção de bordas, estatísticas de imagem
- **Classes**: 
  - `grave` - Acidente grave
  - `moderado` - Acidente moderado
  - `nao_acidente` - Não é acidente

### Pipeline de Processamento
1. Upload da imagem via API
2. Extração de features (cv2):
   - Histogramas RGB (32 bins por canal)
   - Canny edge detection
   - Estatísticas grayscale (média, desvio, variância)
   - HSV color space features
   - Laplacian variance
3. Normalização com StandardScaler
4. Predição com modelo treinado
5. Retorno de classe, confiança e probabilidades

### Carregamento do Modelo
- **Lazy Loading**: Modelo carregado no startup da aplicação
- **Singleton**: Uma única instância em memória
- **Path**: `predictor_service/models/accident_classifier.pkl`

## 💾 Banco de Dados

### Principais Tabelas

#### users
- `id` (BIGINT, PK)
- `first_name`, `last_name`, `email`
- `password` (bcrypt hash)
- `is_active`, `is_super_user`
- `created_at`, `updated_at`, `deleted_at`, `last_login`

#### groups
- `id` (BIGINT, PK)
- `name`, `description`
- `created_at`, `updated_at`

#### permissions
- `id` (BIGINT, PK)
- `name`, `code`
- `created_at`, `updated_at`

#### tokens
- `id` (BIGINT, PK)
- `type` (refresh, change_password)
- `token`, `expiration`
- `reference` (user_id)

#### accident_processings
- `id` (BIGINT, PK)
- `image_path` (VARCHAR 500)
- `result` (VARCHAR 50) - classe prevista
- `confidence` (FLOAT) - confiança da predição
- `user_id` (FK → users)
- `created_at`

### Migrações
- **Alembic**: Versionamento do schema
- Comando: `alembic revision --autogenerate -m "message"`
- Apply: `alembic upgrade head`

## 📦 Storage de Arquivos

### Providers Suportados
- **AWS S3**: Armazenamento em nuvem
- **MinIO**: S3-compatible storage local/on-premise

### Configuração
```env
STORAGE_PROVIDER=s3|minio
STORAGE_ENDPOINT_URL=https://s3.amazonaws.com
STORAGE_ACCESS_KEY=your_access_key
STORAGE_SECRET_KEY=your_secret_key
STORAGE_BUCKET=your_bucket
```

## 📧 Sistema de Notificações

### Email
- **Provider**: SMTP via fastapi-mail
- **Templates**: Jinja2
- **Use Cases**:
  - Recuperação de senha
  - Notificações de sistema

## 🔄 Unit of Work Pattern

Garante transações atômicas e consistência de dados:

```python
with self.uow:
    entity = self.uow.repository.create(data)
    self.uow.commit()  # Ou rollback em caso de erro
```

## 🧪 Testes

### Estrutura
```
tests/
├── integration/
├── unit/
└── fixtures/
```

### Cobertura
- Comando: `pytest --cov=src`
- Relatório HTML: `pytest --cov=src --cov-report=html`

## 🚀 Executando o Projeto

### Instalação
```bash
# Instalar dependências
pipenv install

# Ativar ambiente virtual
pipenv shell
```

### Migrações
```bash
# Criar migração
alembic revision --autogenerate -m "description"

# Aplicar migrações
alembic upgrade head
```

### Executar
```bash
# Desenvolvimento (com reload)
make run

# Produção
uvicorn src.trafficapi.adapters.entrypoints.application:app --host 0.0.0.0 --port 8000
```

### Testes
```bash
# Rodar testes
make test

# Com cobertura
pytest --cov=src
```

### Linting/Formatação
```bash
# Formatar código
make format

# Verificar linting
make lint
```

## 🔐 Variáveis de Ambiente

Criar arquivo `.env` na raiz:

```env
# Database
DB_HOST=localhost
DB_USER=postgres
DB_NAME=traffic_db
DB_PASS=your_password
DB_PORT=5432

# Security
SECRET_KEY=your-secret-key-here

# Admin
SUPERUSER_EMAIL=admin@example.com
SUPERUSER_PASSWORD=admin123

# Storage
STORAGE_PROVIDER=s3
STORAGE_ENDPOINT_URL=https://s3.amazonaws.com
STORAGE_ACCESS_KEY=your_access_key
STORAGE_SECRET_KEY=your_secret_key
STORAGE_BUCKET=traffic-images

# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=your_email@gmail.com
MAIL_PASSWORD=your_password
MAIL_FROM=noreply@example.com
MAIL_FROM_NAME=Traffic API

# URLs
API_BASE_URL=http://localhost:8000
WEB_APP_BASE_URL=http://localhost:3000

# CORS
ALLOW_ORIGINS=http://localhost:3000,http://localhost:8000

# Rate Limiting (Opcional)
RATE_LIMITING_ENABLED=true
RATE_LIMITING_BACKEND=memory
REDIS_URL=redis://localhost:6379
```

## 📊 Fluxo de Requisição

```
Cliente → FastAPI Endpoint → Middleware Auth → Permissions Check
    ↓
Use Case (Business Logic) → Unit of Work → Repository
    ↓
SQLAlchemy ORM → PostgreSQL
    ↓
Response (DTO) → Cliente
```

## 🎯 Princípios Seguidos

- **SOLID**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **Clean Architecture**: Separação de camadas e dependências
- **Hexagonal Architecture**: Portas e adaptadores
- **Dependency Injection**: Container IoC para gerenciar dependências
- **Repository Pattern**: Abstração de acesso a dados
- **Unit of Work**: Gerenciamento de transações
- **Factory Pattern**: Criação de entidades
- **DTO Pattern**: Transferência de dados entre camadas

## 📝 Convenções de Código

- **Nomenclatura**:
  - Classes: PascalCase
  - Funções/variáveis: snake_case
  - Constantes: UPPER_SNAKE_CASE
  
- **Estrutura de Métodos de Use Case**:
  - Métodos públicos chamam métodos privados com `_` prefix
  - Ex: `process_image()` → `_process_image()`

- **Type Hints**: Obrigatório em todas as funções

- **Docstrings**: Quando necessário para lógica complexa

## 🔄 Versionamento

- **API Versioning**: Através de path `/v1/`, `/v2/`
- **Git**: Controle de versão do código
- **Alembic**: Controle de versão do schema do banco

---

**Desenvolvido com FastAPI, Python 3.9 e Arquitetura Hexagonal**
