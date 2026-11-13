
import streamlit as st
import pandas as pd
import base64
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import os
import pandas as pd
from sqlalchemy.orm import sessionmaker

st.set_page_config(
    page_title="Dashboard de Transportation & Logistic",
    layout="wide"
)

# Carregar imagem de fundo
with open("fundo2.gif", "rb") as f:
    imagem = base64.b64encode(f.read()).decode()

# CSS personalizado
st.markdown(f"""
<style>
.stApp {{
    background:
        linear-gradient(
            rgba(240, 244, 250, 0.10),
            rgba(240, 244, 250, 0.10)
        ),
        url("data:image/gif;base64,{imagem}");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}

/* ALTERAÇÃO: Fonte preta nas informações da página */
.stApp,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp p,
.stApp span,
.stApp label {{
    color: #000000 !important;
}}

/* Fonte preta nos indicadores */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {{
    color: #000000 !important;
}}

[data-testid="stMetric"] {{
    background-color: rgba(255,255,255,0.90);
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    text-align: center;
}}

/* Centralizar o label */
[data-testid="stMetricLabel"] {{
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    width: 100%;
    text-align: center !important;
}}

/* Centralizar o texto interno do label */
[data-testid="stMetricLabel"] > div {{
    width: 100%;
    text-align: center !important;
    justify-content: center !important;
}}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
    /* Remove o cabeçalho superior */
    header[data-testid="stHeader"] {
        display: none;
    }

    /* Remove a margem superior */
    .block-container {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_data(table):
    load_dotenv()  # pegar as variaveis de ambiente no .env

    conn = create_engine(
        os.getenv('DATABASE_URL'),
        pool_pre_ping=True
    )

    tables = {
        'loads': 'select * from logistic.loads',
        'fuel_purchases': 'select * from logistic.fuel_purchases',
        'safety_incidents': 'select * from logistic.safety_incidents',
        'trucks': 'select * from logistic.trucks',
        'trips': 'select * from logistic.trips',
        'drivers': 'select * from logistic.drivers',
        'maintenance_records': 'select * from logistic.maintenance_records',
        'routes': 'select * from logistic.routes'
    }

    query = tables[table]

    df = pd.read_sql(sql=query, con=conn)

    return df


def incident_type(valor):
    if valor == 'Sem Incidente':
        return f"🟢 {valor}"
    return f"🔴 {valor}"


loads = load_data(table='loads')
fuel_purchases = load_data(table='fuel_purchases')
safety_incidents = load_data(table='safety_incidents')
trucks = load_data(table='trucks')
trips = load_data(table='trips')
drivers = load_data(table='drivers')
maintenance_records = load_data(table='maintenance_records')
routes = load_data(table='routes')


# Título com caminhão animado
st.markdown("""
<style>
.titulo-dashboard {
    display: flex;
    align-items: center;
    gap: 12px;
    white-space: nowrap;
    overflow: hidden;
}

.titulo-dashboard h1 {
    font-size: 40px;
    margin: 0;
    color: #000000 !important;
}

.caminhao-animado {
    display: inline-block;
    font-size: 45px;
    animation: moverCaminhao 3s ease-out forwards;
}

@keyframes moverCaminhao {
    from {
        transform: translateX(100vw);
    }
    to {
        transform: translateX(0);
    }
}
</style>

<div class="titulo-dashboard">
    <h1>📊 Dashboard de Transportation & Logistic</h1>
    <span class="caminhao-animado">🚚</span>
</div>
""", unsafe_allow_html=True)


faturamento = loads['revenue'].sum()

if faturamento > 1_000_000:
    faturamento = faturamento / 1_000_000
    faturamento = f'$ {faturamento:.0f} mi'

combustivel = fuel_purchases['total_cost'].mean()

incidents = (
    safety_incidents['incident_id'].count()
    / trips['trip_id'].count()
)

caminhao = trucks[
    trucks['status'] == 'Active'
]['status'].count()

manutencao = maintenance_records['total_cost'].sum()

if manutencao > 1_000_000:
    manutencao = manutencao / 1_000_000
    manutencao = f'$ {manutencao:.0f} mi'


# Indicadores
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Faturamento", faturamento)
col2.metric("Consumo Médio Combustível", f'$ {combustivel:.0f}')
col3.metric("Taxa de Incidentes", f'{incidents:.2%}')
col4.metric("Quantidade de Caminhões", caminhao)
col5.metric("Custo de Manutenção", manutencao)


maintenance_grouped = (
    maintenance_records[['truck_id', 'total_cost']]
    .groupby('truck_id', as_index=False)
    .sum()
)

tab1 = pd.merge(trips, loads, how='left', on='load_id')
tab2 = pd.merge(tab1, drivers, how='left', on='driver_id')
tab3 = pd.merge(tab2, trucks, how='left', on='truck_id')
tab4 = pd.merge(tab3, maintenance_grouped, how='left', on='truck_id')
tab5 = pd.merge(tab4, routes, how='left', on='route_id')
tab6 = pd.merge(
    tab5,
    safety_incidents,
    how='left',
    on='trip_id'
)

tab6['nome'] = tab6['first_name'] + ' ' + tab6['last_name']

columns = [
    'nome',
    'total_cost',
    'actual_distance_miles',
    'origin_city',
    'destination_city',
    'incident_type'
]

tab6['incident_type'] = tab6['incident_type'].fillna(
    'Sem Incidente'
)

tab6["incident_type"] = tab6["incident_type"].apply(
    incident_type
)

nome_columns = {
    'nome': 'Nome',
    'total_cost': 'Custo Total',
    'actual_distance_miles': 'Distância Total(milhas)',
    'origin_city': 'Origem',
    'destination_city': 'Destino',
    'incident_type': 'Tipo de Incidente'
}

config = {
    col: st.column_config.Column(
        label=nome_columns.get(col, col),
        alignment='left'
    )
    for col in columns
}


# Barra de Custo Total
config['total_cost'] = st.column_config.ProgressColumn(
    label='Custo Total',
    min_value=0,
    max_value=tab6['total_cost'].max(),
    format='%.2f'
)


# Barra de Distância
config['actual_distance_miles'] = st.column_config.ProgressColumn(
    label='Distância',
    min_value=0,
    max_value=int(tab6['actual_distance_miles'].max()),
    format='%.0f km'
)


st.dataframe(
    tab6[columns],
    use_container_width=True,
    column_config=config
)


# Dados
df = pd.DataFrame({
    "Vendedor": ["João", "Maria", "Pedro", "Ana"],
    "Vendas": [45000, 38000, 25000, 17000],
    "Meta": [50000, 40000, 50000, 30000]
})

df["Atingimento"] = (
    df["Vendas"] / df["Meta"] * 100
)


def status(valor):
    if valor >= 80:
        return "🟢"
    elif valor >= 50:
        return "🟡"
    return "🔴"


df["Status"] = df["Atingimento"].apply(status)


# Tabela
st.subheader("Desempenho por vendedor")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Vendas": st.column_config.NumberColumn(
            "Vendas",
            format="R$ %.2f"
        ),
        "Atingimento": st.column_config.ProgressColumn(
            "Atingimento",
            min_value=0,
            max_value=100,
            format="%.1f%%"
        )
    }
)
