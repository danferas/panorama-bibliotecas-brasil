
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

# Título
st.title("📚 Panorama das Bibliotecas Públicas no Brasil")

st.markdown(
    "Análise da distribuição geográfica das bibliotecas "
    "públicas e comunitárias cadastradas no Brasil."
)

st.caption("Fonte: Ministério da Cultura | Base 2025–2026")

# Filtros laterais
st.sidebar.header("🔎 Filtros")

regioes = st.sidebar.multiselect(
    "Selecione as regiões:",
    options=sorted(df["regiao"].unique()),
    default=sorted(df["regiao"].unique())
)

df_regiao = df[df["regiao"].isin(regioes)]

estados = st.sidebar.multiselect(
    "Selecione os estados:",
    options=sorted(df_regiao["uf"].unique()),
    default=sorted(df_regiao["uf"].unique())
)

df_filtrado = df_regiao[
    df_regiao["uf"].isin(estados)
]

if df_filtrado.empty:
    st.warning("Selecione ao menos uma região e um estado.")
    st.stop()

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

col1.metric("Bibliotecas cadastradas", f"{total:,}")
col2.metric("Bibliotecas públicas", f"{publicas:,}")
col3.metric("Bibliotecas comunitárias", f"{comunitarias:,}")
col4.metric("Municípios cadastrados", f"{municipios:,}")

st.divider()

# Gráfico 1: Regiões
st.subheader("🌎 Distribuição por Região")

dados_regiao = (
    df_filtrado["regiao"]
    .value_counts()
    .reset_index()
)

dados_regiao.columns = ["Região", "Quantidade"]

fig_regiao = px.bar(
    dados_regiao,
    x="Região",
    y="Quantidade",
    color="Região",
    text="Quantidade",
    title="Bibliotecas cadastradas por região"
)

st.plotly_chart(fig_regiao, width="stretch")

# Gráfico 2: Estados
st.subheader("🏆 Ranking dos Estados")

dados_estados = (
    df_filtrado["uf"]
    .value_counts()
    .head(10)
    .reset_index()
)

dados_estados.columns = ["Estado", "Quantidade"]

fig_estados = px.bar(
    dados_estados,
    x="Quantidade",
    y="Estado",
    orientation="h",
    text="Quantidade",
    title="Estados com mais bibliotecas cadastradas"
)

fig_estados.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig_estados, width="stretch")

# Gráfico 3: Tipos de bibliotecas
st.subheader("📚 Tipos de Bibliotecas")

dados_tipo = (
    df_filtrado["tipo_biblioteca"]
    .value_counts()
    .reset_index()
)

dados_tipo.columns = ["Tipo", "Quantidade"]

fig_tipo = px.pie(
    dados_tipo,
    names="Tipo",
    values="Quantidade",
    hole=0.5,
    title="Bibliotecas públicas e comunitárias"
)

st.plotly_chart(fig_tipo, width="stretch")

# Gráfico 4: Municípios
st.subheader("🏙️ Ranking Municipal")

dados_municipios = (
    df_filtrado
    .groupby(["uf", "municipio"])
    .size()
    .reset_index(name="Quantidade")
    .sort_values("Quantidade", ascending=False)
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
    title="15 municípios com mais bibliotecas cadastradas",
    text="Quantidade"
)

fig_municipios.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig_municipios, width="stretch")

st.divider()

st.info(
    "Os indicadores representam registros cadastrais. "
    "A ausência de registros não comprova a inexistência "
    "de bibliotecas em determinado território."
)
