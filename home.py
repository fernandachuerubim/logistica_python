import base64
import os
import plotly.express as px
import matplotlib.pyplot as plt

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine
import geonamescache


st.set_page_config(
    page_title="Dashboard de Transportation & Logistic", layout="wide"
)

# Carregar imagem de fundo
with open("fundo2.gif", "rb") as f:
    imagem = base64.b64encode(f.read()).decode()

# CSS personalizado
st.markdown(
    f"""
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

/* Label do Selectbox maior */
[data-testid="stSelectbox"] label,
[data-testid="stSelectbox"] label p {{
    font-size: 20px !important;
    font-weight: bold !important;
}}

</style>
""",
    unsafe_allow_html=True,
)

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

# Aplicar estilo

if 'filtro_nome' not in st.session_state:
    st.session_state['filtro_nome'] = 'Todos'

if 'filtro_origem_cidade' not in st.session_state:
    st.session_state['filtro_origem_cidade'] = 'Todos'

if 'filtro_destino_cidade' not in st.session_state:
    st.session_state['filtro_destino_cidade'] = 'Todos'

if 'filtro_tipo_incidente' not in st.session_state:
    st.session_state['filtro_tipo_incidente'] = 'Todos'

@st.cache_resource
def load_data(table):
    load_dotenv()
    conn = create_engine(os.getenv("DATABASE_URL"), pool_pre_ping=True)

    tables = {
        "loads": "select * from logistic.loads",
        "fuel_purchases": "select * from logistic.fuel_purchases",
        "safety_incidents": "select * from logistic.safety_incidents",
        "trucks": "select * from logistic.trucks",
        "trips": "select * from logistic.trips",
        "drivers": "select * from logistic.drivers",
        "maintenance_records": "select * from logistic.maintenance_records",
        "routes": "select * from logistic.routes",
    }

    query = tables[table]

    df = pd.read_sql(sql=query, con=conn)

    return df


def incident_type(valor):
    if valor == "Sem Incidente":
        return f"🟢 {valor}"
    return f"🔴 {valor}"


loads = load_data(table="loads")
fuel_purchases = load_data(table="fuel_purchases")
safety_incidents = load_data(table="safety_incidents")
trucks = load_data(table="trucks")
trips = load_data(table="trips")
drivers = load_data(table="drivers")
maintenance_records = load_data(table="maintenance_records")
routes = load_data(table="routes")

# Título com caminhão animado
st.markdown(
    """
<style>
.titulo-dashboard {
    display: flex;
    align-items: center;
    gap: 12px;
    white-space: nowrap;
    overflow: hidden;
}

/* Aproximar o título do topo da página */
.block-container {
    padding-top: 0rem !important;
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
""",
    unsafe_allow_html=True,
)

# Espaçamento entre métricas e dataframe
st.markdown("<div style='margin-bottom: 370px;'></div>", unsafe_allow_html=True)

maintenance_grouped = (
    maintenance_records[["truck_id", "total_cost"]]
    .groupby("truck_id", as_index=False)
    .sum()
)
fuel_purchases_grouped = (
    fuel_purchases[['trip_id', 'total_cost']]
    .groupby('trip_id', as_index=False)
    .sum()
)

tab1 = pd.merge(trips, loads, how="left", on="load_id")
tab2 = pd.merge(tab1, drivers, how="left", on="driver_id")
tab3 = pd.merge(tab2, trucks, how="left", on="truck_id")
tab4 = pd.merge(tab3, maintenance_grouped, how="left", on="truck_id")
tab5 = pd.merge(tab4, routes, how="left", on="route_id")
tab6 = pd.merge(tab5, safety_incidents, how="left", on='trip_id')
tab7 = pd.merge(tab6, fuel_purchases_grouped, how="left", on='trip_id', suffixes=("_mainteance", "_purchases"))

tab7["incident_type"] = tab7["incident_type"].fillna("Sem Incidente")

tab7["incident_type"] = tab7["incident_type"].apply(incident_type)

tab7 = tab7.rename(columns={
    'location_city_mainteance': 'location_city_safety',
    'location_state_mainteance': 'location_state_safety'
})

tab7["nome"] = tab7["first_name"] + " " + tab7["last_name"]

col1,col2, col3, col4 = st.columns(4)

nome = col1.selectbox(label='Nome', options=["Todos"] + sorted(tab7['nome'].unique().tolist()), key='filtro_nome' )

if nome != "Todos":
    tab7 = tab7[tab7['nome'].isin([nome])]


origem_cidade = col2.selectbox('Origem', options=["Todos"] + sorted(tab7['origin_city'].unique().tolist()), key='filtro_origem_cidade')

if origem_cidade != 'Todos':
    tab7 = tab7[tab7['origin_city'].isin([origem_cidade])]

destino_cidade = col3.selectbox("Destino", options=["Todos"] + sorted(tab7['destination_city'].unique().tolist()), key='filtro_destino_cidade')  

if destino_cidade != 'Todos':
    tab7 = tab7[tab7['destination_city'].isin([destino_cidade])]

tipo_incidente = col4.selectbox("Incidente", options=["Todos"] + sorted(tab7["incident_type"].unique().tolist(), reverse=True), key='filtro_incidente')

if tipo_incidente != 'Todos':
    tab7 = tab7[tab7['incident_type'].isin([tipo_incidente])]

faturamento = tab7["revenue"].sum()

if faturamento > 1_000_000:
    faturamento = faturamento / 1_000_000
    faturamento = f"$ {faturamento:.0f} mi"
elif faturamento > 1_000:
    faturamento = faturamento / 1_000
    faturamento = f"$ {faturamento:.0f} mil"
else:
    faturamento = f"$ {faturamento:.0f}"


combustivel = tab7["total_cost_purchases"].mean()

if combustivel > 1_000_000:
    combustivel = combustivel / 1_000_000
    combustivel = f"$ {combustivel:.0f} mi"
elif combustivel > 1_000:
    combustivel = combustivel / 1_000
    combustivel = f"$ {combustivel:.1f} mil"
else:
    combustivel = f"$ {combustivel:.0f}"

caminhao = tab7[tab7["status"] == "Active"]["truck_id_x"].nunique()

incidents = tab7["incident_id"].count() / tab7["trip_id"].count()

manutencao = (
    tab7[["truck_id_x", "total_cost_mainteance"]]
    .drop_duplicates(subset=["truck_id_x", "total_cost_mainteance"])
    ["total_cost_mainteance"]
    .sum()
)

if manutencao > 1_000_000:
    manutencao = manutencao / 1_000_000
    manutencao = f"$ {manutencao:.0f} mi"
elif manutencao > 1_000:
    manutencao = manutencao / 1_000
    manutencao = f"$ {manutencao:.1f} mil"
else:
    manutencao = f"$ {manutencao:.0f}"

# Indicadores
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Faturamento", faturamento)
col2.metric("Consumo Médio Combustivel", combustivel)
col3.metric("Taxa de Incidentes", f"{incidents:.2%}")
col4.metric("Quantidade Caminhões", caminhao)
col5.metric("Custo de Manutenção", manutencao)


columns = [
    "nome",
    "total_cost_mainteance",
    "actual_distance_miles",
    "origin_city",
    "destination_city",
    "incident_type",
]

nome_columns = {
    "nome": "Nome",
    "total_cost_mainteance": "Custo de Manutenção",
    "actual_distance_miles": "Distância (Milhas)",
    "origin_city": "Origem",
    "destination_city": "Destino",
    "incident_type": "Tipo de Incidente",
}

config = {
    col: st.column_config.Column(
        label=nome_columns.get(col, col), alignment="left"
    )
    for col in columns
}

# Barra de Custo de Manutenção
config["total_cost_mainteance"] = st.column_config.ProgressColumn(
    label="Custo de Manutenção",
    min_value=0,
    max_value=tab7["total_cost_mainteance"].max(),
    format="%.2f",
)

# Barra de Distância
config["actual_distance_miles"] = st.column_config.ProgressColumn(
    label="Distância",
    min_value=0,
    max_value=int(tab7["actual_distance_miles"].max()),
    format="%.0f km",
)

st.dataframe(
    tab7[columns],
    use_container_width=True,
    column_config=config
    )


aux = (
    tab7[['nome', 'trip_id']]
    .groupby('nome')
    .count()
    .reset_index()
    .sort_values(by='trip_id', ascending=False)
    .head(10)
)

fig = px.bar(
    data_frame=aux,
    x='nome',
    y='trip_id',
    title='Top 10 Motoristas com Mais Viagens',
    labels={
        'nome': 'Motorista',
        'trip_id': 'Quantidade de Viagens'
    },
    text='trip_id'
)

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

fig.update_traces(
    textfont=dict(color='#000000'),
    textposition='inside',
    insidetextfont=dict(color='#000000'),
    outsidetextfont=dict(color='#000000')
)

st.plotly_chart(fig, use_container_width=True)

tab7['load_date'] = pd.to_datetime(tab7['load_date'])

tab7_agrupado = tab7.groupby(tab7['load_date'].dt.to_period('M'))['revenue'].sum().reset_index()

tab7_agrupado['load_date'] = tab7_agrupado['load_date'].dt.to_timestamp()

tab7_agrupado['rotulo'] = tab7_agrupado['revenue'].apply(
    lambda x: f'{x/1_000_000:.1f} M'
)

fig = px.line(
    data_frame=tab7_agrupado,
    x='load_date',
    y='revenue',
    text='rotulo',
    title='Análise de tendência da Receita',
    labels={
        'load_date': 'Data',
        'revenue': 'Receita'
    }
)

fig.update_xaxes(range=[
    tab7_agrupado['load_date'].min() - pd.Timedelta(days=15),
    tab7_agrupado['load_date'].max() + pd.Timedelta(days=15)
])

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

st.plotly_chart(fig)

aux = tab7['incident_type'].value_counts().reset_index(name='Quantidade')

aux = aux[aux['incident_type'] != '🟢 Sem Incidente']

fig = px.bar(
    data_frame=aux,
    x='incident_type',
    y='Quantidade',
    title='Quantidade de Incidentes',
    labels={
        'incident_type': 'Incidentes'
    },
    text='Quantidade',
    color_discrete_sequence=['gray']
)

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

with col1:

    fig = px.pie(
        data_frame=tab7['booking_type'],
        names='booking_type',
        title='Modalidades de Contratação de Motoristas',
        color_discrete_sequence=["#7AA3A3E8", "#3D9CC2A8", "#6678BD"]
    )

    fig.update_traces(
        textposition='inside',
        textinfo='label+percent'
    )

    fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
    )

    st.plotly_chart(fig)

with col2:

    aux = tab7[['make', 'truck_id_x']].groupby('make').nunique().sort_values(by='truck_id_x').reset_index()

    fig = px.bar(
        data_frame=aux,
        x='make',
        y='truck_id_x',
        title='Modelos de Caminhões',
        labels={'make': 'Modelo', 'truck_id_x': 'Quantidade'},
        text='truck_id_x',
        color_discrete_sequence=['cornflowerblue']
    )

    fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
    )

    st.plotly_chart(fig)

tab7['incident_date'] = pd.to_datetime(tab7['incident_date'])

aux = tab7[tab7['incident_type'] != '🟢 Sem Incidente'] #removendo a linha sem incidente_type

aux_agrupado = aux.groupby(aux['incident_date'].dt.to_period('M'))['incident_id'].count().reset_index()

aux_agrupado['incident_date'] = aux_agrupado['incident_date'].dt.to_timestamp()

fig = px.line(
    data_frame=aux_agrupado,
    x='incident_date',
    y='incident_id',
    title='Quantidade de Incidentes por mês/ano',
    labels={'incident_date': 'Data', 'incident_id': 'Quantidade'},
    text='incident_id',
    color_discrete_sequence=['gray']
)

fig.update_xaxes(range=[
    tab7_agrupado['load_date'].min() - pd.Timedelta(days=15),
    tab7_agrupado['load_date'].max() + pd.Timedelta(days=15)
])

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

fig.update_traces(
    textposition='top center',
    mode='lines+markers+text'
)

st.plotly_chart(fig)

aux = tab7[['nome', 'years_experience']].groupby('nome').first().head(15).sort_values(by='years_experience').reset_index()

fig = px.bar(
    data_frame=aux,
    x='years_experience',
    y='nome',
    title='Anos de Experiência dos Motoristas',
    barmode='relative',
    orientation='h',
    text='years_experience',
    labels={'nome': 'Motoristas', 'years_experience': 'Anos de Experiência'},
    color_discrete_sequence=['#8B8580']
)

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

fig.update_traces(
        textposition='outside'
    )

st.plotly_chart(fig)

aux = tab7.copy()

aux['date_of_birth'] = pd.to_datetime(aux['date_of_birth']) #converte pra data

today = pd.Timestamp.today() #pega a data de hoje

aux['age'] = today.year - aux['date_of_birth'].dt.year

aux = (aux[['incident_id', 'years_experience', 'driver_id_x', 'age']]
                    .dropna(subset=['incident_id'])
                    .drop_duplicates(subset=['driver_id_x'])
                    .replace('INC', '', regex=True)
                    .astype({'incident_id': 'int32',
                             'years_experience': 'int32',
                             'age': 'int32'})
)

fig = px.scatter(
    data_frame=aux,
    x='age',
    y='years_experience',
    title='Gráfico de Dispersão - Idade x Anos de Experiência',
    labels={'age': 'Idade', 'years_experience': 'Anos de Experiência'}
)

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

st.plotly_chart(fig)

# Carregar base de cidades
gc = geonamescache.GeonamesCache()
cidades = pd.DataFrame(gc.get_cities().values())

# Filtrar cidades dos Estados Unidos
cidades = cidades[cidades['countrycode'] == 'US'].copy()

# Padronizar nomes das cidades
cidades['name'] = cidades['name'].str.strip().str.lower()

# Priorizar cidades mais populosas
cidades = cidades.sort_values('population', ascending=False)

# Relacionar cidades com estados
dic_estados = cidades.drop_duplicates('name').set_index(
    'name'
)['admin1code'].to_dict()

# Criar DataFrame do mapa
df_mapa = tab7.copy()

# Identificar estado de destino
df_mapa['estado'] = (
    df_mapa['destination_city']
    .str.strip() #remove os espaços nos nomes dos estados
    .str.lower() #coloca letra minuscula
    .map(dic_estados)
)

# Agrupar quantidade de viagens por estado
df_mapa = df_mapa.groupby('estado').agg(
    total_viagens=('trip_id', 'nunique')
).reset_index()

# Criar mapa dos Estados Unidos
fig = px.choropleth(
    df_mapa,
    locations='estado',
    locationmode='USA-states',
    color='total_viagens',
    color_continuous_scale='Blues',
    scope='usa'
)

# Adicionar siglas dos estados
estados = pd.DataFrame(gc.get_us_states().values())

fig.add_scattergeo(
    locations=estados['code'],
    locationmode='USA-states',
    text=estados['code'],
    mode='text',
    textfont=dict(size=10, color='#333333'),
    showlegend=False
)

# Remover popup
fig.update_traces(
    hoverinfo='skip',
    hovertemplate=None
)

# Configurar aparência
fig.update_geos(
    showland=True,
    landcolor='#E5E7EB',
    showsubunits=True,
    subunitcolor='#999999',
    #bgcolor='rgba(0,0,0,0)'
)

# Configurar layout
fig.update_layout(
    title=dict(
        text='Mapa dos Estados Unidos - Destinos das Viagens',
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    height=500,
    margin=dict(l=0, r=0, t=60, b=0),
    coloraxis_colorbar=dict(
        title=dict(
            text='Viagens',
            font=dict(
                color='#000000',
                family='Arial',
                size=14
            )
        ),
        tickfont=dict(
            color='#000000',
            family='Arial'
        )
    ),
    hovermode=False,

    font=dict(
        color='#000000',
        family='Arial'
    ),

    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

# Exibir mapa
st.plotly_chart(fig, use_container_width=True)

tab7['city'] = tab7['origin_city'] + "-" + tab7['destination_city']

aux = (tab7[['actual_duration_hours', 'city']]
        .groupby('city')
        .mean()
        .reset_index()
        .round(0)
        .sort_values(by='actual_duration_hours')
        .tail(15)
        )

fig = px.bar(
    data_frame=aux,
    x='actual_duration_hours',
    y='city',
    orientation='h',
    text='actual_duration_hours',
    labels={'actual_duration_hours': 'Horas', 'city': 'Cidade'},
    title='Média de Horas das Viagens por Cidades',
    color_discrete_sequence=['#78958C']
)

fig.update_layout(
    font=dict(
        color='#000000',
        family='Arial'
    ),
    title=dict(
        x=0.5,
        xanchor='center',
        font=dict(
            size=21,
            color='#000000',
            family='Arial'
        )
    ),
    xaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    ),
    yaxis=dict(
        tickfont=dict(color='#000000'),
        title_font=dict(color='#000000')
    )
)

fig.update_traces(
        textposition='outside'
    )

st.plotly_chart(fig)
