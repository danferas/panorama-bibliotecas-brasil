
import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página
st.set_page_config(
    page_title="Panorama das Bibliotecas no Brasil",
    page_icon="📚",
    layout="wide"
)

# Carregando dados
@st.cache_data
def carregar_dados():
    return pd.read_csv(
        "bibliotecas_dashboard.csv",
        encoding="utf-8-sig"
    )

df = carregar_dados()

# CABEÇALHO

st.title("Panorama das Bibliotecas no Brasil")

st.markdown(
    "Análise exploratória da distribuição geográfica "
    "das bibliotecas públicas e comunitárias cadastradas."
)

st.caption(
    "Sistema Nacional de Bibliotecas Públicas | "
    "Dados de referência: 2025–2026"
)

st.divider()

# Filtros laterais
st.sidebar.header("🔎 Explore os dados")

st.sidebar.caption(
    "Personalize sua análise selecionando os filtros."
)

# Filtro por região
regiao = st.sidebar.selectbox(
    "🌎 Região",
    ["Todas"] + sorted(df["regiao"].unique())
)

if regiao == "Todas":
    df_regiao = df.copy()
else:
    df_regiao = df[df["regiao"] == regiao]

# Filtro por estado
estado = st.sidebar.selectbox(
    "📍 Estado",
    ["Todos"] + sorted(df_regiao["uf"].unique())
)

if estado == "Todos":
    df_estado = df_regiao.copy()
else:
    df_estado = df_regiao[df_regiao["uf"] == estado]

# Filtro por tipo de biblioteca
tipo = st.sidebar.selectbox(
    "📚 Tipo de biblioteca",
    ["Todos"] + sorted(
        df_estado["tipo_biblioteca"].unique()
    )
)

if tipo == "Todos":
    df_filtrado = df_estado.copy()
else:
    df_filtrado = df_estado[
        df_estado["tipo_biblioteca"] == tipo
    ]

st.sidebar.divider()

st.sidebar.info(
    f"📊 {len(df_filtrado):,} registros encontrados"
)

# Indicadores principais
total = len(df_filtrado)

publicas = (
    df_filtrado["tipo_biblioteca"] == "PÚBLICA"
).sum()

comunitarias = (
    df_filtrado["tipo_biblioteca"] == "COMUNITÁRIA"
).sum()

municipios = (
    df_filtrado[["uf", "municipio"]]
    .drop_duplicates()
    .shape[0]
)

st.subheader("📊 Indicadores Gerais")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="📚 Bibliotecas cadastradas",
        value=f"{total:,}",
        border=True
    )

with col2:
    st.metric(
        label="🏛️ Bibliotecas públicas",
        value=f"{publicas:,}",
        border=True
    )

with col3:
    st.metric(
        label="🤝 Bibliotecas comunitárias",
        value=f"{comunitarias:,}",
        border=True
    )

with col4:
    st.metric(
        label="📍 Municípios cadastrados",
        value=f"{municipios:,}",
        border=True
    )

st.divider()

# ==========================================
# NAVEGAÇÃO DO DASHBOARD
# ==========================================

aba1, aba2, aba3, aba4 = st.tabs([
    "Visão Geral",
    "Distribuição Geográfica",
    "Análises Comparativas",
    "Insights"
])


# ==========================================
# ABA 1 - VISÃO GERAL
# ==========================================

with aba1:

    st.header("Panorama Geral")

    st.write(
        "Visão geral da distribuição das bibliotecas "
        "públicas e comunitárias cadastradas no Brasil."
    )

    st.subheader("Bibliotecas por Região")

    dados_regiao = (
        df_filtrado["regiao"]
        .value_counts()
        .reset_index()
    )

    dados_regiao.columns = [
        "Região",
        "Quantidade"
    ]

    fig_regiao = px.bar(
        dados_regiao,
        x="Região",
        y="Quantidade",
        color="Região",
        text="Quantidade",
        title="Distribuição Regional das Bibliotecas",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_regiao.update_layout(
        template="plotly_dark",
        showlegend=False
    )

    st.plotly_chart(
        fig_regiao,
        width="stretch"
    )

    st.subheader("Tipos de Bibliotecas")

    dados_tipo = (
        df_filtrado["tipo_biblioteca"]
        .value_counts()
        .reset_index()
    )

    dados_tipo.columns = [
        "Tipo",
        "Quantidade"
    ]

    fig_tipo = px.pie(
        dados_tipo,
        names="Tipo",
        values="Quantidade",
        hole=0.55,
        title="Composição das Bibliotecas Cadastradas",
        color_discrete_map={
            "PÚBLICA": "#38BDF8",
            "COMUNITÁRIA": "#FBBF24"
        },
        color="Tipo"
    )

    fig_tipo.update_traces(
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig_tipo,
        width="stretch"
    )


# ==========================================
# ABA 2 - DISTRIBUIÇÃO GEOGRÁFICA
# ==========================================

with aba2:

    st.header("Distribuição Geográfica")

    st.write(
        "Explore os estados e municípios com "
        "mais bibliotecas cadastradas."
    )

    # Ranking estadual

    st.subheader("Ranking dos Estados")

    dados_estados = (
        df_filtrado["uf"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    dados_estados.columns = [
        "Estado",
        "Quantidade"
    ]

    fig_estados = px.bar(
        dados_estados,
        x="Quantidade",
        y="Estado",
        orientation="h",
        text="Quantidade",
        title="10 Estados com Mais Bibliotecas",
        color_discrete_sequence=["#38BDF8"]
    )

    fig_estados.update_layout(
        yaxis={
            "categoryorder": "total ascending"
        },
        template="plotly_dark"
    )

    st.plotly_chart(
        fig_estados,
        width="stretch"
    )

    # Ranking municipal

    st.subheader("Ranking Municipal")

    dados_municipios = (
        df_filtrado
        .groupby(["uf", "municipio"])
        .size()
        .reset_index(name="Quantidade")
        .sort_values(
            "Quantidade",
            ascending=False
        )
        .head(15)
    )

    dados_municipios["Localidade"] = (
        dados_municipios["municipio"]
        + " - "
        + dados_municipios["uf"]
    )

    fig_municipios = px.bar(
        dados_municipios,
        x="Quantidade",
        y="Localidade",
        orientation="h",
        text="Quantidade",
        title="15 Municípios com Mais Bibliotecas",
        color_discrete_sequence=["#FBBF24"]
    )

    fig_municipios.update_layout(
        yaxis={
            "categoryorder": "total ascending"
        },
        template="plotly_dark",
        height=650
    )

    st.plotly_chart(
        fig_municipios,
        width="stretch"
    )


# ==========================================
# ABA 3 - ANÁLISES
# ==========================================

with aba3:

    st.header("Análises Comparativas")

    st.write(
        "Comparação da distribuição de bibliotecas "
        "públicas e comunitárias entre as regiões."
    )

    tabela = pd.crosstab(
        df_filtrado["regiao"],
        df_filtrado["tipo_biblioteca"]
    )

    st.subheader("Quantidade por Região e Tipo")

    st.dataframe(tabela)

    # Percentuais calculados dentro de cada região

    percentual = (
        tabela
        .div(tabela.sum(axis=1), axis=0)
        .mul(100)
        .round(2)
    )

    dados_percentuais = (
        percentual
        .reset_index()
        .melt(
            id_vars="regiao",
            var_name="Tipo",
            value_name="Percentual"
        )
    )

    fig = px.bar(
        dados_percentuais,
        x="regiao",
        y="Percentual",
        color="Tipo",
        barmode="stack",
        title="Participação Percentual por Região",
        color_discrete_map={
            "PÚBLICA": "#38BDF8",
            "COMUNITÁRIA": "#FBBF24"
        }
    )

    fig.update_layout(
        yaxis_title="Percentual (%)",
        xaxis_title="Região",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================
# ABA 4 - INSIGHTS
# ==========================================

with aba4:

    st.header("Insights da Pesquisa")

    st.write(
        "Esta seção apresenta descobertas e "
        "interpretações sobre a distribuição "
        "das bibliotecas brasileiras."
    )

    st.info(
        "Estamos preparando uma análise "
        "biblioteconômica aprofundada com base "
        "nos resultados do projeto."
    )

    st.subheader("🔎 Temas que serão investigados")

    st.markdown("""
    **1. Distribuição territorial**

    Comparação da quantidade de bibliotecas
    cadastradas entre as regiões brasileiras.

    **2. Bibliotecas comunitárias**

    Análise da participação das bibliotecas
    comunitárias nas diferentes regiões.

    **3. Concentração municipal**

    Investigação da quantidade de bibliotecas
    cadastradas por município.

    **4. Biblioteconomia e acesso à informação**

    Reflexões sobre o papel das bibliotecas
    e a importância das políticas públicas.
    """)


# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "Fonte: Ministério da Cultura | "
    "Sistema Nacional de Bibliotecas Públicas | "
    "Base de referência: 2025–2026"
)

st.caption(
    "Os resultados representam bibliotecas cadastradas. "
    "A ausência de registros não comprova a inexistência "
    "de bibliotecas em determinado território."
)
