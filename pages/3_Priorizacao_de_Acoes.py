
# PÁGINA 3 - Que ação a empresa deve priorizar para reduzir as notas negativas?

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import bloco_conclusao, filtrar, obter_dados, pct, ranking


CONCLUSAO = """Mostra quais estados e categorias precisam de mais atenção. São consideradas a quantidade e a porcentagem de avaliações baixas. Com isso, fica mais fácil saber onde estão os principais problemas e onde a empresa deve focar primeiro."""

ORDEM_FAIXA = ["No prazo / Adiantado", "Atraso leve", "Atraso moderado", "Atraso crítico"]

st.set_page_config(page_title="Priorização de ações | Olist", page_icon="🎯", layout="wide")

df = obter_dados()   # base padrão ou arquivo enviado
df = filtrar(df)     # filtros da barra lateral

st.title("🎯 Onde agir primeiro para reduzir as notas negativas")
st.caption("Pergunta do cliente: que ação a empresa deve priorizar? Cruzamos o volume "
           "de notas 1-2 com a causa mais provável.")

if df.empty:
    st.warning("Nenhum pedido encontrado com os filtros escolhidos. Amplie a seleção.")
    st.stop()

avaliados = df[df["nota_media"].notna()]
baixas = avaliados[avaliados["avaliacao_negativa"] == 1]

if baixas.empty:
    st.warning("Não há notas 1-2 com os filtros escolhidos.")
    st.stop()

# --- Números principais -------------------------------------------------------
c1, c2, c3 = st.columns(3)
c1.metric("Pedidos com nota 1-2", f"{len(baixas):,}".replace(",", "."))
c2.metric("Desses, entregues com atraso", pct(baixas["houve_atraso"].mean()))
c3.metric("Desses, sem nenhum comentário", pct(baixas["comentario_ausente"].mean()))

# --- 1) De onde vêm as notas 1-2: com atraso ou sem atraso --------------------
st.subheader("As notas 1-2 vieram de pedidos atrasados?")
origem = baixas["houve_atraso"].map({1: "Com atraso", 0: "No prazo"}).value_counts().reset_index()
origem.columns = ["Situação da entrega", "Pedidos com nota 1-2"]
fig = px.bar(origem, x="Situação da entrega", y="Pedidos com nota 1-2",
             text="Pedidos com nota 1-2",
             title="Pedidos com nota 1-2: quantos foram atrasados e quantos não")
st.plotly_chart(fig, width="stretch")

# --- 2) Onde estão as notas 1-2 (volume) --------------------------------------
st.subheader("Onde estão a maior parte das notas 1-2")
visao = st.radio("Ver por", ["Estado do cliente", "Categoria do produto"], horizontal=True)
coluna = "customer_state" if visao == "Estado do cliente" else "categoria_produto"
minimo = st.slider("Mínimo de pedidos avaliados para entrar no ranking",
                   min_value=10, max_value=300, value=30, step=10, key="minimo_pagina3")

todos = ranking(df, coluna, minimo)
if todos.empty:
    st.info(f"Nenhum grupo com pelo menos {minimo} pedidos avaliados. Reduza o mínimo ou amplie os filtros.")
else:
    top = todos.nlargest(10, "notas_1_2").sort_values("notas_1_2")
    fig = px.bar(top, x="notas_1_2", y=coluna, orientation="h", color="atrasados",
                 color_continuous_scale="Reds", text="notas_1_2",
                 labels={"notas_1_2": "Pedidos com nota 1-2", coluna: visao,
                         "atrasados": "% de pedidos atrasados"},
                 title=f"Os 10 maiores volumes de notas 1-2 por {visao.lower()} "
                       f"(quanto mais escuro, mais pedidos atrasados)")
    fig.update_coloraxes(colorbar_tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

    tabela = top.sort_values("notas_1_2", ascending=False).copy()
    tabela["notas_1_2"] = tabela["notas_1_2"].astype(int)
    tabela["taxa"] = tabela["taxa"].map(pct)
    tabela["atrasados"] = tabela["atrasados"].map(pct)
    tabela.columns = [visao, "Pedidos avaliados", "Pedidos com nota 1-2",
                      "% de notas 1-2", "% de pedidos atrasados"]
    st.dataframe(tabela, hide_index=True, width="stretch")

    st.markdown("**Volume x gravidade**")
    fig = px.scatter(todos, x="pedidos", y="taxa", size="notas_1_2", hover_name=coluna,
                     labels={"pedidos": "Pedidos avaliados", "taxa": "% de notas 1-2"},
                     title="Quanto maior a bolha, mais notas 1-2. Alto e à direita = prioridade")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

# --- 3) Onde o tempo é perdido: vendedor ou transporte ------------------------
# Só aparece se a base tiver as três datas (a tabela da equipe tem).
datas = ["order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date"]
if all(c in df.columns for c in datas):
    st.subheader("Onde o tempo é perdido: no vendedor ou no transporte?")
    t = avaliados.copy()
    for c in datas:
        t[c] = pd.to_datetime(t[c], errors="coerce")
    t["preparacao"] = (t["order_delivered_carrier_date"] - t["order_approved_at"]).dt.total_seconds() / 86400
    t["transporte"] = (t["order_delivered_customer_date"] - t["order_delivered_carrier_date"]).dt.total_seconds() / 86400
    t = t[(t["preparacao"] >= 0) & (t["transporte"] >= 0)]   # descarta datas incoerentes

    medias = (t.groupby("faixa_atraso")[["preparacao", "transporte"]].mean()
              .reindex(ORDEM_FAIXA).dropna(how="all").reset_index())
    if medias.empty:
        st.info("Não há datas suficientes para separar preparação e transporte.")
    else:
        longo = medias.melt(id_vars="faixa_atraso", var_name="Etapa", value_name="Dias")
        longo["Etapa"] = longo["Etapa"].map({"preparacao": "Preparação pelo vendedor",
                                             "transporte": "Transporte até o cliente"})
        fig = px.bar(longo, x="faixa_atraso", y="Dias", color="Etapa", barmode="stack",
                     labels={"faixa_atraso": "Situação da entrega", "Dias": "Dias (média)"},
                     title="Dias médios em cada etapa, por situação da entrega")
        st.plotly_chart(fig, width="stretch")
        st.caption("Preparação = da aprovação do pedido até o vendedor entregar à transportadora. "
                   "Transporte = da entrega à transportadora até a chegada ao cliente.")

st.divider()
bloco_conclusao(CONCLUSAO)