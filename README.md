# 🚚 Logistics Dashboard | Transportation & Logistics Analytics - Projeto Python

Dashboard interativo de **Business Intelligence para análise de operações de transporte e logística**, desenvolvido com Python, Streamlit, Plotly e SQLAlchemy, integrado a um banco de dados PostgreSQL hospedado no Supabase.

O projeto tem como objetivo transformar dados operacionais em informações estratégicas, permitindo acompanhar indicadores de desempenho (KPIs), analisar custos operacionais, monitorar incidentes e identificar oportunidades de melhoria na gestão de frotas e motoristas.

---

## 📊 Dashboard

O dashboard oferece uma visão gerencial das operações logísticas, reunindo indicadores e visualizações interativas para facilitar a análise de desempenho e apoiar a tomada de decisões.

<!-- Adicione aqui uma imagem do dashboard -->
<!-- ![Logistics Dashboard](images/dashboard.png) -->

## 🎯 Objetivos do Projeto

- Monitorar o desempenho operacional da frota.
- Analisar receitas e custos relacionados às operações de transporte.
- Acompanhar incidentes e ocorrências envolvendo motoristas e veículos.
- Identificar padrões de desempenho por motorista e rota.
- Avaliar indicadores relacionados à eficiência e utilização da frota.
- Disponibilizar informações de forma visual e interativa para apoiar decisões estratégicas.

## ⚙️ Funcionalidades

### 📈 Indicadores de Desempenho (KPIs)

- Faturamento total das operações.
- Consumo médio de combustível.
- Taxa de incidentes.
- Quantidade de caminhões ativos.
- Custos de manutenção.

### 🔎 Filtros Interativos

Permite segmentar os dados por diferentes dimensões:

- Motorista.
- Cidade de origem.
- Cidade de destino.
- Tipo de incidente.

### 📋 Análise Detalhada das Viagens

Tabela interativa com informações operacionais, incluindo:

- Dados das viagens.
- Distâncias percorridas.
- Custos de manutenção.
- Informações relacionadas às operações de transporte.

### 📊 Visualizações e Análises

| Visualização | Objetivo |
|---|---|
| Top 10 motoristas por viagens | Identificar os motoristas com maior volume de operações |
| Tendência de receita | Analisar a evolução do faturamento |
| Análise de incidentes | Monitorar ocorrências operacionais |
| Modalidade de contratação | Avaliar a distribuição dos tipos de contratação |
| Modelos de caminhões | Analisar a composição da frota |
| Incidentes por mês | Identificar tendências e sazonalidades |
| Experiência dos motoristas | Avaliar a distribuição da experiência profissional |
| Idade × Experiência | Investigar a relação entre idade e experiência |
| Mapa de destinos (EUA) | Visualizar a distribuição geográfica das entregas |
| Média de horas por rota | Comparar o tempo médio das operações |

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto |
| Streamlit | Desenvolvimento da aplicação web |
| Plotly | Construção de gráficos interativos |
| Pandas | Manipulação e análise de dados |
| SQLAlchemy | Conexão e consultas ao banco de dados |
| PostgreSQL | Armazenamento dos dados |
| Supabase | Hospedagem do banco de dados |
| Psycopg2 | Driver de conexão PostgreSQL |
| GeoNamesCache | Informações geográficas |
| Python Dotenv | Gerenciamento de variáveis de ambiente |
| UV | Gerenciamento do ambiente e dependências Python |

## 🏗️ Estrutura do Projeto

```text
logistica/
│
├── dataset/
│   ├── arquivos.csv
│   └── DATABASE_SCHEMA.txt
│
├── home.py
├── fundo2.gif
├── pyproject.toml
├── uv.lock
├── .env
├── .gitignore
└── README.md
```

**Principais arquivos:**

- `home.py`: aplicação principal desenvolvida com Streamlit.
- `dataset/`: arquivos CSV e documentação do esquema do banco de dados.
- `DATABASE_SCHEMA.txt`: documentação da estrutura das tabelas.
- `fundo2.gif`: recurso visual utilizado na interface do dashboard.
- `pyproject.toml`: configuração do projeto e dependências.

## 🚀 Instalação e Execução

### 1. Clone o repositório

```bash
git clone https://github.com/fernandachuerubim/logistica_python.git

cd logistica
```

### 2. Instale as dependências

Utilizando UV:

```bash
uv sync
```

Alternativamente:

```bash
pip install -e .
```

### 3. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
DATABASE_URL="postgresql+psycopg2://user:password@host:port/dbname"
```

Substitua os valores pelas credenciais de conexão do seu banco PostgreSQL/Supabase.

**Importante:** não compartilhe suas credenciais e não envie o arquivo `.env` para o GitHub.

### 4. Execute a aplicação

```bash
uv run streamlit run home.py
```

A aplicação estará disponível localmente no endereço:

```text
http://localhost:8501
```

## 🗄️ Banco de Dados

O projeto utiliza PostgreSQL, hospedado no Supabase, como fonte de dados para alimentar as análises e visualizações do dashboard.

A integração é realizada utilizando SQLAlchemy, permitindo executar consultas e recuperar os dados necessários para a construção dos indicadores.

## 💡 Principais Competências Demonstradas

Este projeto demonstra conhecimentos práticos em:

- **Data Analysis:** exploração, tratamento e análise de dados operacionais.
- **Python:** desenvolvimento de aplicações e manipulação de dados.
- **SQL:** consultas e integração com bancos de dados relacionais.
- **Data Visualization:** construção de dashboards e gráficos interativos.
- **Business Intelligence:** criação e acompanhamento de KPIs.
- **Database Integration:** conexão e gerenciamento de consultas utilizando SQLAlchemy.
- **Streamlit:** desenvolvimento de aplicações interativas para análise de dados.
- **Data Storytelling:** transformação de dados em informações relevantes para o negócio.

Observação: dados fictícios do site do Kaggle: https://www.kaggle.com/datasets/yogape/logistics-operations-database?select=delivery_events.csv
