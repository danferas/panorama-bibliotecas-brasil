# Panorama de Bibliotecas no Brasil

Mapeamento, análise exploratória e visualização interativa sobre a distribuição e a situação das bibliotecas no território brasileiro.

[🚀 Acesse o Painel Interativo no Streamlit](https://panorama-bibliotecas-brasil-a4xetdydqi74qpxylfmkzp.streamlit.app/)

---

## 📌 Sobre o Projeto

O **Panorama de Bibliotecas no Brasil** é um projeto de análise de dados e desenvolvimento de painel interativo voltado a investigar a distribuição espacial e a infraestrutura das bibliotecas no país. 

A solução combina notebooks exploratórios em Jupyter para tratamento de dados e geração de estatísticas com uma aplicação web interativa em Streamlit para visualização dinâmica dos dados.

---

## 📊 Insights da Análise

Com base no mapeamento do Sistema Nacional de Bibliotecas Públicas (SNBP):

- **Concentração Territorial**: Os dados revelam uma distribuição espacial desigual no país, na qual a região líder concentra a maior proporção das bibliotecas públicas cadastradas.
- **Bibliotecas Públicas vs. Comunitárias**: Além das bibliotecas públicas municipais e estaduais, o levantamento destaca a participação de bibliotecas comunitárias na composição do acervo e atendimento regional.
- **Densidade Municipal**: A maioria dos municípios presentes no cadastro possui **apenas 1 biblioteca cadastrada**, evidenciando desafios na ampliação e decentralização do acesso à leitura.
- **Limitation e Próximos Passos**: O cadastro reflete as unidades registradas formalmente. As análises em `notebooks/` exploram cruzamentos entre presença de bibliotecas, população e indicadores socioeconômicos.

---

## 📁 Estrutura do Repositório

A organização dos arquivos e diretórios do projeto é estruturada da seguinte forma:

| Diretório / Arquivo | Descrição |
| :--- | :--- |
| `.streamlit/` | Configurações da interface do Streamlit, incluindo temas (configurado para tema escuro). |
| `insights/` | Documentação dos principais achados e análises sobre a distribuição de bibliotecas no Brasil. |
| `notebooks/` | Notebooks Jupyter dedicados à análise exploratória de dados e pré-processamento. |
| `app.py` | Código principal da aplicação e painel interativo desenvolvido em Streamlit. |
| `bibliotecas_dashboard.csv` | Base de dados estruturada que alimenta as visualizações do dashboard. |
| `requirements.txt` | Arquivo contendo as dependências e bibliotecas Python para execução do projeto. |
| `.gitignore` | Configuração para ignorar arquivos não rastreados pelo Git. |

---

## 🛠️ Tecnologias Utilizadas

- **Jupyter Notebook**: Análise exploratória de dados e manipulação inicial (94,7% da base de código).
- **Python**: Linguagem base do projeto (5,3% da base de código) para estruturação da aplicação.
- **Streamlit**: Framework para construção do painel web interativo com suporte a tema escuro.
- **Pandas**: Leitura e manipulação da base de dados `bibliotecas_dashboard.csv`.

---

## 🚀 Como Executar o Projeto

### 1. Clonar o repositório

```bash
git clone URL_DO_SEU_REPOSITORIO.git
cd panorama-bibliotecas-brasil
```

### 2. Instalação de Dependências

```bash
pip install -r requirements.txt
```

### 3. Executar o Painel Interativo

```bash
streamlit run app.py
```

---
