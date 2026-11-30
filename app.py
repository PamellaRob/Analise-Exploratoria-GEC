
# PÁGINA INICIAL - Visão geral da experiência do cliente

import streamlit as st

from utils import filtrar, obter_dados, pct

st.set_page_config(page_title="Experiência do Cliente | Olist", page_icon="📊", layout="wide")


# base padrão ou arquivo enviado
# filtros da barra lateral
df = obter_dados()  
df = filtrar(df)     


st.title("📊 Experiência do Cliente: visão geral")
st.write("Use os filtros à esquerda para ver um estado, uma categoria ou um período específico.")

if df.empty:
    st.warning("Nenhum pedido encontrado com os filtros escolhidos. Amplie a seleção.")
    st.stop()

# Só pedidos que têm avaliação e pedidos sem nota não entrão na contas de nota
avaliados = df[df["nota_media"].notna()]

if avaliados.empty:
    st.warning("Não há pedidos avaliados com os filtros escolhidos.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pedidos avaliados", f"{len(avaliados):,}".replace(",", "."))
c2.metric("Nota média", f"{avaliados['nota_media'].mean():.2f}".replace(".", ","))
c3.metric("Notas 1 ou 2", pct(avaliados["avaliacao_negativa"].mean()))
c4.metric("Pedidos atrasados", pct(df["houve_atraso"].mean()))


# mostra as 10 primeiras linhas da base 
st.subheader("Primeiras linhas da base")
st.dataframe(df.head(10))