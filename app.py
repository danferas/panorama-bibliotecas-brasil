import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# CONFIGURAÇÃO
# ==========================================

st.set_page_config(
    page_title="Panorama das Bibliotecas no Brasil",
    page_icon="📚",
    layout="wide"
)

# Tema escuro e cores padrão para todos os gráficos
px.defaults.template = "plotly_dark"

AZUL = "#38BDF8"
AMARELO = "#FBBF24"
CORES_TIPO = {"PÚBLICA": AZUL, "COMUNITÁRIA": AMARELO}


def br(numero):
    """Formata número no padrão brasileiro: 4691 -> 4.691"""
    return f"{numero:,.0f}".replace(",", ".")


def br_pct(valor):
    """Formata percentual no padrão brasileiro: 35.28 -> 35,3%"""
    return f"{valor:.1f}".replace(".", ",") + "%"


# ==========================================
# DADOS
# ==========================================

@st.cache_data
def carregar_dados():
    return pd.read_csv(
        "bibliotecas_dashboard.csv",
        encoding="utf-8-sig"
    )


df = carregar_dados()

# ==========================================
# CABEÇALHO
# ==========================================

st.title("📚 Panorama das Bibliotecas no Brasil")

st.markdown(
    "Análise exploratória da distribuição geográfica "
    "das bibliotecas públicas e comunitárias cadastradas."
)

st.caption(
    "Fonte: Ministério da Cultura | "
    "Sistema Nacional de Bibliotecas Públicas | "
    "Base de referência: 2025–2026"
)

# ==========================================
# FILTROS (cada filtro depende do anterior)
# ==========================================

st.sidebar.header("🔎 Explore os dados")
st.sidebar.caption("Personalize sua análise selecionando os filtros.")

df_filtrado = df

regiao = st.sidebar.selectbox(
    "🌎 Região",
    ["Todas"] + sorted(df_filtrado["regiao"].unique())
)
if regiao != "Todas":
    df_filtrado = df_filtrado[df_filtrado["regiao"] == regiao]

estado = st.sidebar.selectbox(
    "📍 Estado",
    ["Todos"] + sorted(df_filtrado["uf"].unique())
)
if estado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["uf"] == estado]

tipo = st.sidebar.selectbox(
    "📚 Tipo de biblioteca",
    ["Todos"] + sorted(df_filtrado["tipo_biblioteca"].unique())
)
if tipo != "Todos":
    df_filtrado = df_filtrado[df_filtrado["tipo_biblioteca"] == tipo]

st.sidebar.divider()
st.sidebar.info(f"📊 {br(len(df_filtrado))} registros encontrados")

# ==========================================
# INDICADORES
# ==========================================

total = len(df_filtrado)
publicas = (df_filtrado["tipo_biblioteca"] == "PÚBLICA").sum()
comunitarias = (df_filtrado["tipo_biblioteca"] == "COMUNITÁRIA").sum()

# Município + UF, porque existem cidades com o mesmo nome em estados diferentes
municipios_contagem = df_filtrado.groupby(["uf", "municipio"]).size()
total_municipios = len(municipios_contagem)

st.subheader("📊 Indicadores Gerais")

col1, col2, col3, col4 = st.columns(4)

col1.metric("📚 Bibliotecas cadastradas", br(total), border=True)
col2.metric("🏛️ Bibliotecas públicas", br(publicas), border=True)
col3.metric("🤝 Bibliotecas comunitárias", br(comunitarias), border=True)
col4.metric("📍 Municípios com biblioteca", br(total_municipios), border=True)

st.divider()

# ==========================================
# ABAS
# ==========================================

aba1, aba2, aba3, aba4 = st.tabs([
    "Visão Geral",
    "Distribuição Geográfica",
    "Análises Comparativas",
    "Insights"
])

# ------------------------------------------
# ABA 1 - VISÃO GERAL
# ------------------------------------------

with aba1:

    st.header("Panorama Geral")

    # Se uma região foi escolhida, mostra os estados dela
    if regiao == "Todas":
        coluna, nome = "regiao", "Região"
    else:
        coluna, nome = "uf", "Estado"

    st.subheader(f"Bibliotecas por {nome}")

    dados_local = df_filtrado[coluna].value_counts().reset_index()
    dados_local.columns = [nome, "Quantidade"]

    fig_local = px.bar(
        dados_local,
        x=nome,
        y="Quantidade",
        text="Quantidade",
        title=f"Distribuição por {nome}",
        color_discrete_sequence=[AZUL]
    )

    st.plotly_chart(fig_local, width="stretch")

    st.subheader("Tipos de Bibliotecas")

    dados_tipo = df_filtrado["tipo_biblioteca"].value_counts().reset_index()
    dados_tipo.columns = ["Tipo", "Quantidade"]

    fig_tipo = px.pie(
        dados_tipo,
        names="Tipo",
        values="Quantidade",
        hole=0.55,
        title="Composição das Bibliotecas Cadastradas",
        color="Tipo",
        color_discrete_map=CORES_TIPO
    )
    fig_tipo.update_traces(textinfo="percent+label")

    st.plotly_chart(fig_tipo, width="stretch")

# ------------------------------------------
# ABA 2 - DISTRIBUIÇÃO GEOGRÁFICA
# ------------------------------------------

with aba2:

    st.header("Distribuição Geográfica")

    # Com um único estado selecionado, o ranking de estados teria só uma barra
    if estado == "Todos":
        st.subheader("Ranking dos Estados")

        dados_estados = (
            df_filtrado["uf"].value_counts().head(10).reset_index()
        )
        dados_estados.columns = ["Estado", "Quantidade"]

        fig_estados = px.bar(
            dados_estados,
            x="Quantidade",
            y="Estado",
            orientation="h",
            text="Quantidade",
            title="10 Estados com Mais Bibliotecas",
            color_discrete_sequence=[AZUL]
        )
        fig_estados.update_layout(yaxis={"categoryorder": "total ascending"})

        st.plotly_chart(fig_estados, width="stretch")

    st.subheader("Ranking Municipal")

    dados_municipios = (
        df_filtrado
        .groupby(["uf", "municipio"])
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
        text="Quantidade",
        title="15 Municípios com Mais Bibliotecas",
        color_discrete_sequence=[AMARELO]
    )
    fig_municipios.update_layout(
        yaxis={"categoryorder": "total ascending"},
        height=650
    )

    st.plotly_chart(fig_municipios, width="stretch")

# ------------------------------------------
# ABA 3 - ANÁLISES COMPARATIVAS
# ------------------------------------------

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
    tabela.index.name = "Região"
    tabela.columns.name = None

    # Percentual de cada tipo dentro da própria região
    percentual = tabela.div(tabela.sum(axis=1), axis=0).mul(100).round(1)

    st.subheader("Quantidade por Região e Tipo")

    tabela_exibicao = tabela.copy()
    tabela_exibicao["Total"] = tabela_exibicao.sum(axis=1)
    st.dataframe(tabela_exibicao)

    dados_percentuais = percentual.reset_index().melt(
        id_vars="Região",
        var_name="Tipo",
        value_name="Percentual"
    )

    fig_percentual = px.bar(
        dados_percentuais,
        x="Região",
        y="Percentual",
        color="Tipo",
        barmode="stack",
        text_auto=".1f",
        title="Participação Percentual por Região",
        color_discrete_map=CORES_TIPO
    )
    fig_percentual.update_layout(yaxis_title="Percentual (%)")

    st.plotly_chart(fig_percentual, width="stretch")

# ------------------------------------------
# ABA 4 - INSIGHTS
# ------------------------------------------

with aba4:

    st.header("Insights e Discussões")

    st.caption("Os indicadores abaixo consideram os filtros selecionados.")

    municipios_uma = (municipios_contagem == 1).sum()
    percentual_uma = (
        municipios_uma / total_municipios * 100
        if total_municipios > 0 else 0
    )

    # INSIGHT 1
    with st.container(border=True):
        st.subheader("01 | Distribuição territorial")

        regioes_contagem = df_filtrado["regiao"].value_counts()
        regiao_lider = regioes_contagem.index[0]
        quantidade_lider = regioes_contagem.iloc[0]

        st.markdown(
            f"**{regiao_lider}** apresenta a maior quantidade de registros "
            f"no recorte selecionado, com **{br(quantidade_lider)} bibliotecas**, "
            f"representando **{br_pct(quantidade_lider / total * 100)}** do total."
        )

    # INSIGHT 2
    with st.container(border=True):
        st.subheader("02 | Bibliotecas comunitárias")

        if "COMUNITÁRIA" in tabela.columns:
            proporcao = tabela["COMUNITÁRIA"] / tabela.sum(axis=1) * 100

            st.markdown(
                f"**{proporcao.idxmax()}** apresenta a maior participação "
                f"proporcional de bibliotecas comunitárias no recorte: "
                f"**{br_pct(proporcao.max())}**."
            )
        else:
            st.write("Não há registros comunitários no recorte selecionado.")

    # INSIGHT 3
    with st.container(border=True):
        st.subheader("03 | Distribuição municipal")

        st.markdown(
            f"Dos **{br(total_municipios)} municípios** presentes no recorte, "
            f"**{br(municipios_uma)}** possuem apenas uma biblioteca cadastrada "
            f"(**{br_pct(percentual_uma)}**)."
        )

        st.write(
            "Esse resultado descreve a distribuição dos registros, mas não "
            "permite avaliar isoladamente a suficiência dos serviços "
            "bibliotecários."
        )

    st.subheader("Limitações da Pesquisa")

    st.markdown("""
    - Os resultados representam bibliotecas cadastradas.
    - A ausência de registro não significa ausência de biblioteca.
    - As quantidades absolutas não consideram o tamanho da população.
    - A análise não avalia infraestrutura, acervo ou qualidade dos serviços.
    - Os resultados devem ser interpretados considerando o recorte da base.
    """)

    st.subheader("Próximas Investigações")

    st.write(
        "A próxima fase poderá relacionar a distribuição das bibliotecas "
        "com indicadores populacionais e territoriais, aprofundando a "
        "discussão sobre acesso à informação."
    )

# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "Os resultados representam bibliotecas cadastradas. "
    "A ausência de registros não comprova a inexistência "
    "de bibliotecas em determinado território."
)
