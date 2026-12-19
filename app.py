import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------------------------------------------------
# Configuração da página
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Panorama das Bibliotecas no Brasil",
    page_icon="📚",
    layout="wide"
)

# Coordenadas aproximadas (capital de cada UF) usadas apenas para
# posicionar as bolhas do mapa. Não representam o centro geográfico exato.
COORDENADAS_UF = {
    "AC": (-9.97, -67.81), "AL": (-9.67, -35.74), "AP": (0.03, -51.07),
    "AM": (-3.12, -60.02), "BA": (-12.97, -38.50), "CE": (-3.73, -38.52),
    "DF": (-15.79, -47.88), "ES": (-20.32, -40.34), "GO": (-16.68, -49.25),
    "MA": (-2.53, -44.30), "MT": (-15.60, -56.10), "MS": (-20.47, -54.62),
    "MG": (-19.92, -43.94), "PA": (-1.46, -48.50), "PB": (-7.12, -34.86),
    "PR": (-25.43, -49.27), "PE": (-8.05, -34.88), "PI": (-5.09, -42.80),
    "RJ": (-22.91, -43.17), "RN": (-5.79, -35.21), "RS": (-30.03, -51.23),
    "RO": (-8.76, -63.90), "RR": (2.82, -60.67), "SC": (-27.59, -48.55),
    "SP": (-23.55, -46.63), "SE": (-10.91, -37.07), "TO": (-10.18, -48.33),
}


# ----------------------------------------------------------------------
# Funções auxiliares (compatíveis com versões diferentes do Streamlit)
# ----------------------------------------------------------------------
def mostrar_grafico(fig):
    """Exibe um gráfico Plotly em largura total, em qualquer versão."""
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def mostrar_metrica(label, valor):
    """Exibe uma métrica com borda quando a versão do Streamlit permite."""
    try:
        st.metric(label=label, value=valor, border=True)
    except TypeError:
        st.metric(label=label, value=valor)


def formatar(n):
    """Formata inteiros no padrão brasileiro (1.234)."""
    return f"{int(n):,}".replace(",", ".")


# ----------------------------------------------------------------------
# Carregamento e limpeza dos dados
# ----------------------------------------------------------------------
@st.cache_data
def carregar_dados():
    df = pd.read_csv("bibliotecas_dashboard.csv", encoding="utf-8-sig")

    # Normaliza texto para evitar contagens quebradas por espaços/caixa
    for col in ["regiao", "uf", "municipio", "tipo_biblioteca"]:
        df[col] = df[col].astype(str).str.strip()

    df["uf"] = df["uf"].str.upper()
    df["tipo_biblioteca"] = df["tipo_biblioteca"].str.upper()
    return df


df = carregar_dados()

# Cor fixa por região, igual em todos os gráficos
regioes_todas = sorted(df["regiao"].unique())
paleta = px.colors.qualitative.Set2
cores_regiao = {r: paleta[i % len(paleta)] for i, r in enumerate(regioes_todas)}

# ----------------------------------------------------------------------
# Cabeçalho
# ----------------------------------------------------------------------
st.title("📚 Panorama das Bibliotecas Públicas no Brasil")

st.markdown(
    "Análise da distribuição geográfica das bibliotecas "
    "públicas e comunitárias cadastradas no Brasil."
)

st.caption("Fonte: Ministério da Cultura | Base 2025–2026")

# ----------------------------------------------------------------------
# Filtros laterais (em cascata)
# ----------------------------------------------------------------------
st.sidebar.header("🔎 Explore os dados")
st.sidebar.caption("Personalize sua análise selecionando os filtros.")

regiao = st.sidebar.selectbox("🌎 Região", ["Todas"] + regioes_todas)
df_regiao = df if regiao == "Todas" else df[df["regiao"] == regiao]

estado = st.sidebar.selectbox(
    "📍 Estado", ["Todos"] + sorted(df_regiao["uf"].unique())
)
df_estado = df_regiao if estado == "Todos" else df_regiao[df_regiao["uf"] == estado]

tipo = st.sidebar.radio(
    "📚 Tipo de biblioteca",
    ["Todos"] + sorted(df_estado["tipo_biblioteca"].unique())
)
df_filtrado = (
    df_estado if tipo == "Todos"
    else df_estado[df_estado["tipo_biblioteca"] == tipo]
)

st.sidebar.divider()
st.sidebar.info(f"📊 {formatar(len(df_filtrado))} registros encontrados")

# Estado vazio: evita gráficos quebrados
if df_filtrado.empty:
    st.warning("Nenhum registro encontrado para os filtros selecionados.")
    st.stop()

# ----------------------------------------------------------------------
# Indicadores principais
# ----------------------------------------------------------------------
total = len(df_filtrado)
publicas = (df_filtrado["tipo_biblioteca"] == "PÚBLICA").sum()
comunitarias = (df_filtrado["tipo_biblioteca"] == "COMUNITÁRIA").sum()
municipios = df_filtrado[["uf", "municipio"]].drop_duplicates().shape[0]

st.subheader("📊 Indicadores Gerais")

col1, col2, col3, col4 = st.columns(4)
with col1:
    mostrar_metrica("📚 Bibliotecas cadastradas", formatar(total))
with col2:
    mostrar_metrica("🏛️ Bibliotecas públicas", formatar(publicas))
with col3:
    mostrar_metrica("🤝 Bibliotecas comunitárias", formatar(comunitarias))
with col4:
    mostrar_metrica("📍 Municípios com registro", formatar(municipios))

st.divider()

# ----------------------------------------------------------------------
# Mapa por UF (só faz sentido quando não há um único estado filtrado)
# ----------------------------------------------------------------------
if estado == "Todos":
    st.subheader("🗺️ Mapa por Estado")

    por_uf = (
        df_filtrado.groupby(["uf", "regiao"])
        .size()
        .reset_index(name="Quantidade")
    )
    por_uf["lat"] = por_uf["uf"].map(lambda u: COORDENADAS_UF.get(u, (None, None))[0])
    por_uf["lon"] = por_uf["uf"].map(lambda u: COORDENADAS_UF.get(u, (None, None))[1])

    sem_coord = por_uf[por_uf["lat"].isna()]
    por_uf = por_uf.dropna(subset=["lat", "lon"])

    if not por_uf.empty:
        fig_mapa = px.scatter_geo(
            por_uf,
            lat="lat",
            lon="lon",
            size="Quantidade",
            color="regiao",
            color_discrete_map=cores_regiao,
            hover_name="uf",
            hover_data={"Quantidade": True, "regiao": True, "lat": False, "lon": False},
            size_max=55,
            scope="south america",
            title="Quantidade de bibliotecas cadastradas por UF",
            labels={"regiao": "Região"},
        )
        fig_mapa.update_geos(
            fitbounds="locations",
            showcountries=True,
            showland=True,
        )
        fig_mapa.update_layout(height=600, margin=dict(l=0, r=0, t=50, b=0))
        mostrar_grafico(fig_mapa)
        st.caption(
            "Cada bolha fica posicionada na capital da UF (posição aproximada) "
            "e o tamanho representa a quantidade de registros."
        )

    if not sem_coord.empty:
        st.caption(
            "UFs não exibidas no mapa por falta de coordenada: "
            + ", ".join(sem_coord["uf"].tolist())
        )

    st.divider()

# ----------------------------------------------------------------------
# Gráfico 1: distribuição (região ou estados, conforme o filtro)
# ----------------------------------------------------------------------
if regiao == "Todas":
    st.subheader("🌎 Distribuição por Região")
    dados_regiao = df_filtrado["regiao"].value_counts().reset_index()
    dados_regiao.columns = ["Região", "Quantidade"]

    fig_regiao = px.bar(
        dados_regiao,
        x="Região",
        y="Quantidade",
        color="Região",
        color_discrete_map=cores_regiao,
        text="Quantidade",
        title="Bibliotecas cadastradas por região",
    )
    fig_regiao.update_layout(showlegend=False)
    mostrar_grafico(fig_regiao)

elif estado == "Todos":
    st.subheader(f"📍 Distribuição por Estado ({regiao})")
    dados_uf = df_filtrado["uf"].value_counts().reset_index()
    dados_uf.columns = ["Estado", "Quantidade"]

    fig_uf = px.bar(
        dados_uf,
        x="Estado",
        y="Quantidade",
        text="Quantidade",
        title=f"Bibliotecas cadastradas por estado na região {regiao}",
        color_discrete_sequence=[cores_regiao[regiao]],
    )
    mostrar_grafico(fig_uf)

# ----------------------------------------------------------------------
# Gráfico 2: ranking de estados (só quando há mais de um estado)
# ----------------------------------------------------------------------
if estado == "Todos":
    st.subheader("🏆 Ranking dos Estados")

    dados_estados = df_filtrado["uf"].value_counts().head(10).reset_index()
    dados_estados.columns = ["Estado", "Quantidade"]

    fig_estados = px.bar(
        dados_estados,
        x="Quantidade",
        y="Estado",
        orientation="h",
        text="Quantidade",
        title="Estados com mais bibliotecas cadastradas",
    )
    fig_estados.update_layout(yaxis={"categoryorder": "total ascending"})
    mostrar_grafico(fig_estados)

# ----------------------------------------------------------------------
# Gráfico 3: tipos de biblioteca
# ----------------------------------------------------------------------
st.subheader("📚 Tipos de Bibliotecas")

dados_tipo = df_filtrado["tipo_biblioteca"].value_counts().reset_index()
dados_tipo.columns = ["Tipo", "Quantidade"]

fig_tipo = px.pie(
    dados_tipo,
    names="Tipo",
    values="Quantidade",
    hole=0.5,
    title="Bibliotecas públicas e comunitárias",
)
fig_tipo.update_traces(textinfo="percent+value")
mostrar_grafico(fig_tipo)

# ----------------------------------------------------------------------
# Gráfico 4: ranking de municípios
# ----------------------------------------------------------------------
st.subheader("🏙️ Ranking Municipal")

dados_municipios = (
    df_filtrado.groupby(["uf", "municipio"])
    .size()
    .reset_index(name="Quantidade")
    .sort_values("Quantidade", ascending=False)
    .head(15)
)
dados_municipios["Localidade"] = (
    dados_municipios["municipio"] + " - " + dados_municipios["uf"]
)

fig_municipios = px.bar(
    dados_municipios,
    x="Quantidade",
    y="Localidade",
    orientation="h",
    title="15 municípios com mais bibliotecas cadastradas",
    text="Quantidade",
)
fig_municipios.update_layout(yaxis={"categoryorder": "total ascending"})
mostrar_grafico(fig_municipios)

st.divider()

st.info(
    "Os indicadores representam registros cadastrais. "
    "A ausência de registros não comprova a inexistência "
    "de bibliotecas em determinado território."
)
