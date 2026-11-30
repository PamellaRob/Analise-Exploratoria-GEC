
# pages 2 
# Pergunta:  O atraso na entrega explica as notas baixas? Em que medida?

import plotly.express as px
import streamlit as st

from utils import bloco_conclusao, filtrar, obter_dados, pct

# ✍️ A EQUIPE escreve a conclusão aqui, em linguagem de negócio, com base nos
# números que aparecem no painel.
CONCLUSAO = """Mostra a diferença entre os pedidos que atrasaram e os que foram entregues no prazo. A página também analisa como as notas mudam de acordo com o tempo de atraso, ajudando a entender se o atraso está relacionado às avaliações ruins."""

ORDEM_FAIXA = ["No prazo / Adiantado", "Atraso leve", "Atraso moderado", "Atraso crítico"]

st.set_page_config(page_title="Impacto do atraso | Olist", page_icon="⏱️", layout="wide")

df = obter_dados()   # base padrão ou arquivo enviado
df = filtrar(df)     # filtros da barra lateral

st.title("⏱️ O atraso na entrega explica as notas baixas?")
st.caption("Pergunta do cliente: em que medida o atraso é responsável pelas notas baixas?")

if df.empty:
    st.warning("Nenhum pedido encontrado com os filtros escolhidos. Amplie a seleção.")
    st.stop()

# Só pedidos que têm avaliação
avaliados = df[df["nota_media"].notna()]
atrasados = avaliados[avaliados["houve_atraso"] == 1]
no_prazo = avaliados[avaliados["houve_atraso"] == 0]
baixas = avaliados[avaliados["avaliacao_negativa"] == 1]

if atrasados.empty or no_prazo.empty:
    st.warning("Com esses filtros não há pedidos atrasados e no prazo ao mesmo tempo para comparar.")
    st.stop()

# --- Números principais -------------------------------------------------------
taxa_atrasados = atrasados["avaliacao_negativa"].mean()
taxa_no_prazo = no_prazo["avaliacao_negativa"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Notas 1-2 entre os pedidos ATRASADOS", pct(taxa_atrasados))
c2.metric("Notas 1-2 entre os pedidos NO PRAZO", pct(taxa_no_prazo))
if taxa_no_prazo > 0:
    c3.metric("Atrasados têm quantas vezes mais notas 1-2",
              f"{taxa_atrasados / taxa_no_prazo:.1f}x".replace(".", ","))
else:
    c3.metric("Atrasados têm quantas vezes mais notas 1-2", "-")
c4.metric("Das notas 1-2, quantas foram atrasadas",
          pct(baixas["houve_atraso"].mean()) if not baixas.empty else "-",
          help="Mostra o quanto do total de notas baixas está ligado a atraso.")

st.caption("Atraso e nota baixa andam juntos nesses números, mas isso sozinho não prova "
           "que o atraso causou a nota. Veja também o que sobra de notas baixas sem atraso.")

# --- Gráficos -----------------------------------------------------------------
col_a, col_b = st.columns(2)

with col_a:
    comparacao = avaliados.groupby("houve_atraso")["avaliacao_negativa"].mean().reset_index()
    comparacao["situacao"] = comparacao["houve_atraso"].map(
        {0: "Entregue no prazo", 1: "Entregue com atraso"})
    fig = px.bar(comparacao, x="situacao", y="avaliacao_negativa",
                 text=comparacao["avaliacao_negativa"].map(pct),
                 labels={"situacao": "Situação da entrega", "avaliacao_negativa": "% de notas 1-2"},
                 title="% de notas 1-2: pedidos no prazo x atrasados")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

por_faixa = (
    avaliados.groupby("faixa_atraso")
    .agg(pedidos=("nota_media", "size"),
         nota_media=("nota_media", "mean"),
         taxa=("avaliacao_negativa", "mean"))
    .reindex(ORDEM_FAIXA)
    .dropna(subset=["pedidos"])   # faixa sem nenhum pedido não aparece
    .reset_index()
)

with col_b:
    fig = px.bar(por_faixa, x="faixa_atraso", y="taxa",
                 text=por_faixa["taxa"].map(pct),
                 labels={"faixa_atraso": "Situação da entrega", "taxa": "% de notas 1-2"},
                 title="% de notas 1-2 conforme o tamanho do atraso")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

fig = px.bar(por_faixa, x="faixa_atraso", y="nota_media",
             text=por_faixa["nota_media"].round(2).astype(str).str.replace(".", ",", regex=False),
             labels={"faixa_atraso": "Situação da entrega", "nota_media": "Nota média"},
             title="Nota média conforme o tamanho do atraso")
fig.update_yaxes(range=[1, 5])
st.plotly_chart(fig, width="stretch")

# --- Tabela de detalhe --------------------------------------------------------
st.subheader("Detalhe por situação da entrega")
detalhe = por_faixa.rename(columns={
    "faixa_atraso": "Situação da entrega", "pedidos": "Pedidos",
    "nota_media": "Nota média", "taxa": "% de notas 1-2"}).copy()
detalhe["Pedidos"] = detalhe["Pedidos"].astype(int)
detalhe["Nota média"] = detalhe["Nota média"].round(2).astype(str).str.replace(".", ",", regex=False)
detalhe["% de notas 1-2"] = detalhe["% de notas 1-2"].map(pct)
st.dataframe(detalhe, hide_index=True, width="stretch")

st.divider()
bloco_conclusao(CONCLUSAO)