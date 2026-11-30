
# Pages 1 
# Pergunta: O que diferencia os pedidos com nota 1-2 dos pedidos com nota 5?

import numpy as np
import plotly.express as px
import streamlit as st

from utils import bloco_conclusao, filtrar, obter_dados, pct, ranking


CONCLUSAO = """Compara os pedidos que receberam notas baixas com os que receberam nota 5. Nessa página, são analisados fatores como prazo de entrega, atrasos, frete, valor da compra e quantidade de produtos. Também mostra quais estados e categorias têm mais avaliações baixas."""

COR_GRUPO = {"Notas 1-2": "#d62728", "Nota 5": "#2ca02c"}
ORDEM_GRUPO = ["Notas 1-2", "Nota 5"]

st.set_page_config(page_title="Perfil das notas baixas | Olist", page_icon="🔎", layout="wide")

df = obter_dados()   # base padrão ou arquivo enviado
df = filtrar(df)     # filtros da barra lateral

st.title("🔎 O que diferencia as notas 1-2 das notas 5?")
st.caption("Pergunta do cliente: o que há de diferente nos pedidos mal avaliados "
           "em comparação com os melhores avaliados?")

if df.empty:
    st.warning("Nenhum pedido encontrado com os filtros escolhidos. Amplie a seleção.")
    st.stop()

# --- Separa os dois grupos que serão comparados -------------------------------
avaliados = df[df["nota_media"].notna()].copy()
avaliados["grupo"] = np.select(
    [avaliados["avaliacao_negativa"] == 1, avaliados["nota_media"] == 5],
    ["Notas 1-2", "Nota 5"],
    default="Outras",   # notas 3 e 4 ficam fora da comparação
)
base = avaliados[avaliados["grupo"] != "Outras"]

if base["grupo"].nunique() < 2:
    st.warning("Com esses filtros não há pedidos nos dois grupos para comparar.")
    st.stop()

n_baixas = (base["grupo"] == "Notas 1-2").sum()
n_cinco = (base["grupo"] == "Nota 5").sum()
st.write(f"Comparando **{n_baixas:,}** pedidos com nota 1 ou 2 e **{n_cinco:,}** "
         f"pedidos com nota 5.".replace(",", "."))

# --- 1) Comparação de números entre os dois grupos ----------------------------
st.subheader("Comparação entre os dois grupos")

metricas = {
    "Dias entre a compra e a entrega": "tempo_entrega_dias",
    "Dias de atraso (negativo = chegou antes do prazo)": "atraso_entrega_dias",
    "Valor do frete (R$)": "valor_frete",
    "Valor dos produtos (R$)": "valor_itens",
    "Itens por pedido": "quantidade_itens",
    "Frete como parte do valor total (0 a 1)": "proporcao_frete",
}
c_esq, c_dir = st.columns([2, 1])
escolha = c_esq.selectbox("O que você quer comparar?", list(metricas))
medida = c_dir.radio("Medida", ["Média", "Mediana"], horizontal=True)

coluna = metricas[escolha]
resumo = (base.groupby("grupo")[coluna]
          .agg("mean" if medida == "Média" else "median")
          .reset_index())
fig = px.bar(resumo, x="grupo", y=coluna, color="grupo", text_auto=".2f",
             color_discrete_map=COR_GRUPO, category_orders={"grupo": ORDEM_GRUPO},
             labels={"grupo": "Grupo", coluna: f"{medida}: {escolha}"},
             title=f"{escolha} ({medida.lower()} por grupo)")
fig.update_layout(showlegend=False)
st.plotly_chart(fig, width="stretch")

# --- 2) Atraso e comentário (a dúvida do cliente: "dá nota 1 e não escreve") ---
st.subheader("Atraso e comentário")
perfil = base.groupby("grupo").agg(
    pedidos=("nota_media", "size"),
    atrasados=("houve_atraso", "mean"),
    sem_comentario=("comentario_ausente", "mean"),
).reindex(ORDEM_GRUPO).reset_index()

longo = perfil.melt(id_vars="grupo", value_vars=["atrasados", "sem_comentario"],
                    var_name="indicador", value_name="proporcao")
longo["indicador"] = longo["indicador"].map({
    "atrasados": "Pedidos atrasados",
    "sem_comentario": "Avaliação sem comentário escrito",
})
fig = px.bar(longo, x="indicador", y="proporcao", color="grupo", barmode="group",
             text=longo["proporcao"].map(pct), color_discrete_map=COR_GRUPO,
             category_orders={"grupo": ORDEM_GRUPO},
             labels={"indicador": "", "proporcao": "% dos pedidos do grupo", "grupo": "Grupo"},
             title="Atraso e falta de comentário em cada grupo")
fig.update_yaxes(tickformat=".0%")
st.plotly_chart(fig, width="stretch")

tabela = perfil.rename(columns={"grupo": "Grupo", "pedidos": "Pedidos"}).copy()
tabela["% atrasados"] = tabela.pop("atrasados").map(pct)
tabela["% sem comentário"] = tabela.pop("sem_comentario").map(pct)
st.dataframe(tabela, hide_index=True, width="stretch")

# --- 3) Onde as notas baixas mais aparecem ------------------------------------
st.subheader("Onde as notas 1-2 mais aparecem")
minimo = st.slider("Mínimo de pedidos avaliados para entrar no ranking",
                   min_value=10, max_value=300, value=30, step=10, key="minimo_pagina1")

col_uf, col_cat = st.columns(2)
for coluna_grupo, titulo, rotulo, area in [
    ("customer_state", "Estados com maior % de notas 1-2", "Estado", col_uf),
    ("categoria_produto", "Categorias com maior % de notas 1-2", "Categoria", col_cat),
]:
    r = ranking(df, coluna_grupo, minimo).nlargest(10, "taxa").sort_values("taxa")
    if r.empty:
        area.info(f"Nenhum(a) {rotulo.lower()} com pelo menos {minimo} pedidos avaliados.")
        continue
    fig = px.bar(r, x="taxa", y=coluna_grupo, orientation="h", title=titulo,
                 text=r["taxa"].map(pct),
                 labels={"taxa": "% de notas 1-2", coluna_grupo: rotulo})
    fig.update_xaxes(tickformat=".0%")
    area.plotly_chart(fig, width="stretch")

st.divider()
bloco_conclusao(CONCLUSAO)