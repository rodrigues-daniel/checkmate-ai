# CheckMate AI - Sistema de Estudo Reverso para Concursos

Sistema completo para auxiliar no estudo reverso para concursos no modelo Cebraspe (CESPE/UnB).

## 🚀 Tecnologias

- **Backend**: Python + FastAPI
- **Banco de dados**: PostgreSQL (asyncpg)
- **IA Local**: Ollama (llama3.2:3b)
- **Frontend**: HTML5 + CSS + JavaScript (puro)
- **Gerenciador de pacotes**: uv

## 📁 Estrutura do Projeto

```
checkmate-ai/
├── backend/
│   ├── main.py              # Aplicação FastAPI
│   ├── database/
│   │   ├── connection.py   # Conexão asyncpg
│   │   └── queries.py       # Queries SQL
│   ├── routes/
│   │   ├── questions.py     # Endpoints de questões
│   │   ├── simulations.py   # Endpoints de simulado
│   │   └── review.py        # Endpoints de revisão
│   └── services/
│       ├── ollama_service.py      # Integração IA
│       ├── error_pattern_service.py
│       ├── simulation_service.py
│       ├── probability_service.py
│       └── review_service.py
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── api.js
│       └── app.js
├── sql/
│   └── schema.sql           # Schema do banco
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## ⚙️ Pré-requisitos

1. **Python 3.11+** instalado
2. **uv** instalado (`pip install uv`)
3. **PostgreSQL** (via Docker)
4. **Ollama** instalado e rodando localmente (`ollama serve`)

## 📦 Instalação

### 1. Clone o projeto e instale as dependências

```bash
cd checkmate-ai
uv sync
```

### 2. Inicie o PostgreSQL

```bash
docker-compose up -d
```

### 3. Inicie o Ollama (se não estiver rodando)

```bash
ollama serve
# Em outro terminal:
ollama pull llama3.2:3b
```

### 4. Inicie o backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### 5. Inicie o frontend

Você pode usar qualquer servidor HTTP simples:

```bash
# Com Python
cd frontend
python -m http.server 3000
```

Ou usar a extensão "Live Server" no VS Code.

## 📱 Acesso

- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:3000
- **Documentação API**: http://localhost:8000/docs

## 🔄 Funcionalidades

### 1. Cadastro e Resolução de Questões
- `POST /api/questions` - Criar questão
- `GET /api/questions` - Listar questões
- `POST /api/answers` - Responder questão

### 2. Análise de Erros com IA
- Quando errar, a IA analisa o padrão da pegadinha
- `GET /api/error-patterns` - Listar padrões de erro
- `GET /api/error-patterns/frequent` - Padrões mais frequentes

### 3. Massificação (Dias 1-3)
- Resolver 100 questões por dia
- Filtrar por disciplina
- Exibir taxa de acerto

### 4. Simulado (Dias 4-5)
- 120 questões
- Marcar "tenho certeza" ou "tenho dúvida"
- `POST /api/simulations` - Iniciar simulado
- `POST /api/simulations/{id}/complete` - Finalizar

### 5. Sistema de Probabilidade
- `GET /api/simulations/{id}/probability` - Sugestão de marcação
- Equilíbrio de gabarito baseado nas respostas com dúvida

### 6. Revisão de Véspera (Dia 6)
- `GET /api/review/keywords` - Palavras-chave importantes
- `POST /api/review/search` - Buscar por palavra-chave

## 📊 Rotina de Estudo (6 dias)

| Dia | Foco | Funcionalidade |
|-----|------|----------------|
| 1-3 | Massificação | 100 questões/dia |
| 4-5 | Simulado | 120 questões com confiança |
| 6 | Revisão | Filtro por palavras-chave |

## 🐳 Comandos Docker

```bash
# Iniciar PostgreSQL
docker-compose up -d

# Ver logs
docker-compose logs -f postgres

# Parar
docker-compose down
```

## 📝 Exemplos de Uso

### Criar uma questão
```bash
curl -X POST http://localhost:8000/api/questions \
  -H "Content-Type: application/json" \
  -d '{
    "statement": "segundo o tribunal de contas da união",
    "alternatives": {"A": "correto", "B": "errado"},
    "correct_answer": "A",
    "discipline_id": 1
  }'
```

### Ver estatísticas
```bash
curl http://localhost:8000/api/statistics
```

## ⚠️ Observações

- O Ollama deve estar rodando em `localhost:11434`
- O banco precisa ter questões cadastradas para funcionar
- A conexão com o banco está configurada em `backend/database/connection.py`

## 📄 Licença

MIT