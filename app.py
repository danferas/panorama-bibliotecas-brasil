
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# =====================================================
# CONFIGURAÇÕES
# =====================================================

st.set_page_config(
    page_title="Library Insights",
    page_icon="📚",
    layout="wide"
)

VINHO = "#8B0000"
BORDO = "#A52A2A"
ROSA_CLARO = "#F3E9E5"

# =====================================================
# CARREGAMENTO DOS DADOS
# =====================================================

@st.cache_data
def carregar_dados():
    return pd.read_csv(
        "bibliotecas_dashboard.csv",
        encoding="utf-8-sig"
    )


df = carregar_dados()

# Padronização das siglas para o mapa
df["uf"] = df["uf"].astype(str).str.strip().str.upper()

# =====================================================
# MAPA DO BRASIL - MALHA DO IBGE
# =====================================================

CODIGOS_UF = {
    "RO": "11", "AC": "12", "AM": "13", "RR": "14",
    "PA": "15", "AP": "16", "TO": "17",
    "MA": "21", "PI": "22", "CE": "23", "RN": "24",
    "PB": "25", "PE": "26", "AL": "27", "SE": "28",
    "BA": "29",
    "MG": "31", "ES": "32", "RJ": "33", "SP": "35",
    "PR": "41", "SC": "42", "RS": "43",
    "MS": "50", "MT": "51", "GO": "52", "DF": "53"
}


@st.cache_data
def carregar_malha_brasil():
    url = (
        "https://servicodados.ibge.gov.br/api/v3/malhas/"
        "estados/BR?formato=application%2Fvnd.geo%2Bjson"
        "&qualidade=minima"
    )

    resposta = requests.get(url, timeout=30)
    resposta.raise_for_status()

    geojson = resposta.json()

    if geojson.get("type") != "FeatureCollection":
        raise ValueError("A API não retornou um GeoJSON válido.")

    return geojson


def criar_mapa(dados):
    # Conta os registros por estado conforme os filtros
    contagem = (
        dados.groupby("uf")
        .size()
        .reset_index(name="Bibliotecas")
    )

    # Mantém todos os estados no mapa, inclusive os sem registros
    mapa_ufs = pd.DataFrame({
        "uf": list(CODIGOS_UF.keys()),
        "codigo_ibge": list(CODIGOS_UF.values())
    })

    mapa_ufs = mapa_ufs.merge(
        contagem,
        on="uf",
        how="left"
    )

    mapa_ufs["Bibliotecas"] = (
        mapa_ufs["Bibliotecas"].fillna(0).astype(int)
    )

    geojson = carregar_malha_brasil()

    fig = px.choropleth(
        mapa_ufs,
        geojson=geojson,
        locations="codigo_ibge",
        featureidkey="properties.codarea",
        color="Bibliotecas",
        hover_name="uf",
        hover_data={
            "codigo_ibge": False,
            "Bibliotecas": True
        },
        color_continuous_scale=[
            "#F3E9E5",
            "#D9A6A6",
            "#A52A2A",
            "#8B0000"
        ],
        title="Distribuição de bibliotecas por estado"
    )

    fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    fig.update_layout(
        height=570,
        margin=dict(l=0, r=0, t=55, b=0),
        coloraxis_colorbar=dict(
            title="Bibliotecas",
            thickness=15
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#302A28")
    )

    return fig


# =====================================================
# CABEÇALHO
# =====================================================

st.title("📚 Library Insights")

st.markdown(
    "### Panorama das Bibliotecas Públicas e Comunitárias no Brasil"
)

st.markdown(
    "Explore a distribuição geográfica das bibliotecas "
    "cadastradas no país e descubra o que os dados revelam."
)

st.caption(
    "Fonte dos dados: Ministério da Cultura | "
    "Malhas geográficas: IBGE"
)

st.divider()

# =====================================================
# FILTROS
# =====================================================

st.sidebar.title("🔎 Explore os dados")
st.sidebar.caption(
    "Utilize os filtros para personalizar sua análise."
)

regioes = ["Todas"] + sorted(df["regiao"].dropna().unique())

regiao = st.sidebar.selectbox(
    "🌎 Região",
    regioes
)

if regiao == "Todas":
    df_regiao = df.copy()
else:
    df_regiao = df[df["regiao"] == regiao]


estados = ["Todos"] + sorted(df_regiao["uf"].dropna().unique())

estado = st.sidebar.selectbox(
    "📍 Estado",
    estados
)

if estado == "Todos":
    df_estado = df_regiao.copy()
else:
    df_estado = df_regiao[df_regiao["uf"] == estado]


tipos = ["Todos"] + sorted(
    df_estado["tipo_biblioteca"].dropna().unique()
)

tipo = st.sidebar.selectbox(
    "📚 Tipo de biblioteca",
    tipos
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

if st.sidebar.button("Limpar filtros", use_container_width=True):
    st.rerun()

# =====================================================
# INDICADORES
# =====================================================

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

st.subheader("📊 Indicadores da seleção")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Bibliotecas cadastradas",
        f"{total:,}",
        border=True
    )

with col2:
    st.metric(
        "Bibliotecas públicas",
        f"{publicas:,}",
        border=True
    )

with col3:
    st.metric(
        "Bibliotecas comunitárias",
        f"{comunitarias:,}",
        border=True
    )

with col4:
    st.metric(
        "Municípios cadastrados",
        f"{municipios:,}",
        border=True
    )

st.divider()

# =====================================================
# ABAS DO DASHBOARD
# =====================================================

aba_visao, aba_analise, aba_insights = st.tabs([
    "🌎 Visão geral",
    "📊 Análise detalhada",
    "💡 Insights"
])


# =====================================================
# ABA 1 - VISÃO GERAL
# =====================================================

with aba_visao:

    st.subheader("🗺️ Onde estão as bibliotecas no Brasil?")

    st.caption(
        "A intensidade da cor representa a quantidade de "
        "bibliotecas cadastradas em cada estado. "
        "O mapa acompanha os filtros selecionados."
    )

    try:
        fig_mapa = criar_mapa(df_filtrado)
        st.plotly_chart(
            fig_mapa,
            use_container_width=True
        )

    except Exception as erro:
        st.warning(
            "Não foi possível carregar o mapa. "
            "Verifique sua conexão com a internet e tente novamente."
        )
        st.caption(f"Detalhe técnico: {erro}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🌎 Distribuição por região")

        dados_regiao = (
            df_filtrado["regiao"]
            .value_counts()
            .rename_axis("Região")
            .reset_index(name="Quantidade")
        )

        fig_regiao = px.bar(
            dados_regiao,
            x="Região",
            y="Quantidade",
            color="Quantidade",
            text="Quantidade",
            color_continuous_scale=["#D9A6A6", VINHO]
        )

        fig_regiao.update_layout(
            showlegend=False,
            coloraxis_showscale=False,
            template="simple_white",
            margin=dict(l=10, r=10, t=20, b=10)
        )

        st.plotly_chart(
            fig_regiao,
            use_container_width=True
        )

    with col2:
        st.subheader("📚 Tipos de bibliotecas")

        dados_tipo = (
            df_filtrado["tipo_biblioteca"]
            .value_counts()
            .rename_axis("Tipo")
            .reset_index(name="Quantidade")
        )

        fig_tipo = px.pie(
            dados_tipo,
            names="Tipo",
            values="Quantidade",
            hole=0.55,
            color_discrete_sequence=[VINHO, "#D9A6A6"]
        )

        fig_tipo.update_layout(
            template="simple_white",
            margin=dict(l=10, r=10, t=20, b=10)
        )

        st.plotly_chart(
            fig_tipo,
            use_container_width=True
        )


# =====================================================
# ABA 2 - ANÁLISE DETALHADA
# =====================================================

with aba_analise:

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Ranking dos estados")

        dados_estados = (
            df_filtrado["uf"]
            .value_counts()
            .head(10)
            .rename_axis("Estado")
            .reset_index(name="Quantidade")
        )

        fig_estados = px.bar(
            dados_estados,
            x="Quantidade",
            y="Estado",
            orientation="h",
            text="Quantidade",
            color="Quantidade",
            color_continuous_scale=["#D9A6A6", VINHO]
        )

        fig_estados.update_layout(
            yaxis={"categoryorder": "total ascending"},
            showlegend=False,
            coloraxis_showscale=False,
            template="simple_white"
        )

        st.plotly_chart(
            fig_estados,
            use_container_width=True
        )

    with col2:
        st.subheader("🏙️ Ranking municipal")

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
            text="Quantidade",
            color="Quantidade",
            color_continuous_scale=["#D9A6A6", VINHO]
        )

        fig_municipios.update_layout(
            yaxis={"categoryorder": "total ascending"},
            showlegend=False,
            coloraxis_showscale=False,
            template="simple_white",
            height=550
        )

        st.plotly_chart(
            fig_municipios,
            use_container_width=True
        )


# =====================================================
# ABA 3 - INSIGHTS
# =====================================================

with aba_insights:

    st.subheader("💡 O que os dados revelam?")

    st.markdown(
        "Os destaques abaixo consideram a **base completa**, "
        "independentemente dos filtros selecionados."
    )

    # Participação de cada região
    distribuicao_regional = (
        df["regiao"].value_counts(normalize=True) * 100
    )

    if not distribuicao_regional.empty:
        regiao_destaque = distribuicao_regional.idxmax()
        percentual_regiao = distribuicao_regional.max()
    else:
        regiao_destaque = "Sem dados"
        percentual_regiao = 0

    # Participação de bibliotecas comunitárias em cada região
    total_por_regiao = df.groupby("regiao").size()

    comunitarias_por_regiao = (
        df[df["tipo_biblioteca"] == "COMUNITÁRIA"]
        .groupby("regiao")
        .size()
    )

    participacao_comunitaria = (
        comunitarias_por_regiao
        .div(total_por_regiao)
        .mul(100)
        .dropna()
    )

    if not participacao_comunitaria.empty:
        regiao_comunitaria = participacao_comunitaria.idxmax()
        percentual_comunitaria = participacao_comunitaria.max()
    else:
        regiao_comunitaria = "Sem dados"
        percentual_comunitaria = 0

    # Municípios com apenas um registro
    bibliotecas_por_municipio = (
        df.groupby(["uf", "municipio"]).size()
    )

    if not bibliotecas_por_municipio.empty:
        percentual_municipios = (
            (bibliotecas_por_municipio == 1).mean() * 100
        )
    else:
        percentual_municipios = 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Maior concentração regional",
            regiao_destaque,
            f"{percentual_regiao:.2f}% dos registros"
        )

    with col2:
        st.metric(
            "Maior participação comunitária",
            regiao_comunitaria,
            f"{percentual_comunitaria:.2f}% das bibliotecas da região"
        )

    with col3:
        st.metric(
            "Municípios com um registro",
            f"{percentual_municipios:.2f}%",
            "Dos municípios presentes na base"
        )

    st.divider()

    st.markdown("### 📌 Interpretação dos resultados")

    st.markdown(
        f"""
        - **Distribuição regional:** a região {regiao_destaque}
          concentra a maior parcela dos registros da base,
          com {percentual_regiao:.2f}%.

        - **Bibliotecas comunitárias:** a região {regiao_comunitaria}
          apresenta a maior participação proporcional desse tipo
          de biblioteca, com {percentual_comunitaria:.2f}% dos
          registros da própria região.

        - **Distribuição municipal:** {percentual_municipios:.2f}%
          dos municípios identificados na base possuem apenas
          um registro cadastrado.
        """
    )

    st.info(
        "Esses resultados descrevem os registros disponíveis "
        "no cadastro. Eles não representam, necessariamente, "
        "o total de bibliotecas existentes em cada território."
    )

# =====================================================
# RODAPÉ
# =====================================================

st.divider()

st.caption(
    "Library Insights | Projeto de Análise de Dados | "
    "Dados cadastrais do Ministério da Cultura e malhas do IBGE."
)
