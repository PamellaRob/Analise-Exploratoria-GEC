
# UTILITÁRIOS DO PAINEL - Experiência do Cliente - Olist
# Carrega a base pode ser padrão do projeto ou arquivo enviado pelo usuário
# as colunas, aplica os filtros da barra lateral e 
import io

import pandas as pd
import streamlit as st

# Onde buscar a base que fica no repositório 
CAMINHO_PADRAO = "data/tabela_analitica.csv"

# O painel precisa usa essas colunas e elas são todas geradas pela função preprocessar
COLUNAS_OBRIGATORIAS = [
    "order_purchase_timestamp",
    "nota_media",
    "avaliacao_negativa",
    "houve_atraso",
    "dias_atraso",
    "faixa_atraso",
    "customer_state",
    "categoria_produto",
    "comentario_ausente",
    "tempo_entrega_dias",
    "atraso_entrega_dias",
    "valor_itens",
    "valor_frete",
    "quantidade_itens",
    "proporcao_frete",
]


# IA [registro 2]
# Memória entre páginas
#               
# O Streamlit esquecia o valor de um filtro quando o usuário trocava de
# página. A forma que encortei foi que cada mudança é copiada para uma chave própria ("salvo_...")
# e usada como valor inicial quando a página seguinte desenha o mesmo filtro.

def _guardar_filtro(chave):
    valor = st.session_state[chave]
    if isinstance(valor, tuple) and len(valor) < 2:  # período ainda incompleto
        return
    st.session_state["salvo_" + chave] = valor

# guarda o arquivo e o usuário pode removeu o arquivo no botão X

def _guardar_upload():
    arquivo = st.session_state.get("upload_csv")
    if arquivo is not None:
        st.session_state["upload_salvo"] = (arquivo.name, arquivo.getvalue())
    else:  
        st.session_state.pop("upload_salvo", None)


def _usar_base_padrao():
    st.session_state.pop("upload_salvo", None)


@st.cache_data
def ler_csv(conteudo):
    """Lê a base padrão (conteudo=None) ou o arquivo enviado (conteudo em bytes)."""
    origem = CAMINHO_PADRAO if conteudo is None else io.BytesIO(conteudo)
    df = pd.read_csv(origem)
    if df.shape[1] == 1:  # arquivo separado por ponto e vírgula (comum no Excel)
        if conteudo is not None:
            origem.seek(0)
        df = pd.read_csv(origem, sep=";")
    return df

# responsável pelo botão de upload na barra lateral, se o arquivo carregar com sucesso a tabela vai aparecer na tela 
def obter_dados():
    # carrega a base padrão
    # carrega o arquivo enviado 
    st.sidebar.header("Dados")
    st.sidebar.file_uploader("Enviar arquivo CSV", type="csv", key="upload_csv", on_change=_guardar_upload,
    )

    # A base enviada fica guardada: vale para todas as páginas até ser removida.
    salvo = st.session_state.get("upload_salvo")
    nome, conteudo = salvo if salvo else (None, None)
    usando_upload = salvo is not None


# trexo responsavel por ler o arquivo recebido, caso o arquvio esteja corrmpido vai aparecer uma mensagem de erro e o painel vai usar a base padrão
# caso o arquivo não tenha as colunas obrigatorias não vai funcinar e o painel volta a usar a BASE NOVAMENTE.
    try:
        df = ler_csv(conteudo)
    except Exception as erro:  # arquivo vazio, corrompido, etc.
        st.error(f"Não foi possível ler o arquivo enviado: {erro}")
        if not usando_upload:
            st.stop()
        st.info("Voltando a usar a base padrão do projeto.")
        df = ler_csv(None)
        usando_upload = False

    faltam = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltam:
        st.error(f"O arquivo enviado não tem estas colunas: {faltam}")
        if not usando_upload:
            st.stop()
        st.info("Voltando a usar a base padrão do projeto.")
        df = ler_csv(None)
        usando_upload = False

 # não altera a o arquivo guardad9o no cache 
    df = df.copy()  
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"], errors="coerce"
    )

    if usando_upload:
        st.sidebar.caption(f"Base em uso: {nome}")
        st.sidebar.button("Voltar à base padrão", on_click=_usar_base_padrao)
    else:
        st.sidebar.caption("Base em uso: base padrão do projeto")
    return df


def filtrar(df):
    #Filtros da barra lateral: estado, categoria e período da compra.
    # Sufixo que muda quando a base muda: assim os filtros reiniciam ao trocar
    # de arquivo e nunca sobra uma seleção que não existe na base nova.
    
    datas = df["order_purchase_timestamp"].dropna()
    sufixo = f"{len(df)}_{datas.min()}_{datas.max()}"

    st.sidebar.header("Filtros")

    chave_uf = f"f_uf_{sufixo}"
    estados = sorted(df["customer_state"].dropna().unique())
    sel_estados = st.sidebar.multiselect(
        "Estado do cliente (UF)", estados,
        default=st.session_state.get("salvo_" + chave_uf, []),
        key=chave_uf, placeholder="Todos os estados",
        on_change=_guardar_filtro, args=(chave_uf,),
    )

    chave_cat = f"f_cat_{sufixo}"
    categorias = sorted(df["categoria_produto"].dropna().unique())
    sel_categorias = st.sidebar.multiselect(
        "Categoria do produto", categorias,
        default=st.session_state.get("salvo_" + chave_cat, []),
        key=chave_cat, placeholder="Todas as categorias",
        on_change=_guardar_filtro, args=(chave_cat,),
    )

    periodo = None
    if not datas.empty:
        data_min, data_max = datas.min().date(), datas.max().date()
        chave_per = f"f_periodo_{sufixo}"
        periodo = st.sidebar.date_input(
            "Período da compra",
            st.session_state.get("salvo_" + chave_per, (data_min, data_max)),
            min_value=data_min, max_value=data_max,
            key=chave_per,
            on_change=_guardar_filtro, args=(chave_per,),
        )

    if sel_estados:
        df = df[df["customer_state"].isin(sel_estados)]
    if sel_categorias:
        df = df[df["categoria_produto"].isin(sel_categorias)]

    if isinstance(periodo, tuple) and len(periodo) == 2:
        inicio = pd.Timestamp(periodo[0])
        fim = pd.Timestamp(periodo[1]) + pd.Timedelta(days=1)  # inclui o último dia
        df = df[(df["order_purchase_timestamp"] >= inicio) & (df["order_purchase_timestamp"] < fim)]
    elif periodo is not None:
        st.sidebar.info("Escolha a data final para aplicar o período.")

    st.sidebar.caption(f"{len(df):,} pedidos selecionados".replace(",", "."))
    return df



# Auxiliares usados pelas páginas

def pct(x):
    """0.123 -> '12,3%' (padrão brasileiro)."""
    if pd.isna(x):
        return "-"
    return f"{x * 100:.1f}%".replace(".", ",")


def ranking(df, coluna, minimo):
    """Por grupo (estado, categoria...): pedidos avaliados, notas 1-2 e taxa.

    Só entram grupos com pelo menos `minimo` pedidos avaliados, para um grupo
    com 3 pedidos não aparecer como "o pior" por acaso.
    """
    avaliados = df[df["nota_media"].notna()]
    r = avaliados.groupby(coluna).agg(
        pedidos=("nota_media", "size"),
        notas_1_2=("avaliacao_negativa", "sum"),
        taxa=("avaliacao_negativa", "mean"),
        atrasados=("houve_atraso", "mean"),
    ).reset_index()
    return r[r["pedidos"] >= minimo]


def bloco_conclusao(texto):
    """Mostra a conclusão escrita PELA EQUIPE. Se estiver vazia, mostra um lembrete."""
    st.subheader("Conclusão")
    if texto.strip(): 
        st.success(texto)
    else:
        st.error("Conclusão pendente: a equipe deve escrever aqui, em linguagem de negócio, "
                 "a resposta à pergunta (variável CONCLUSAO no topo deste arquivo).")