# 📊 Projeto-Analise-Exploratoria-GEC

**Consultoria de Dados Olist: Briefing 2 (Gerência de Experiência do Cliente)**

🏛️ **Instituição:** Centro Universitário Santo Agostinho (UNIFSA)  
💻 **Curso:** Engenharia de Software  
📈 **Disciplina:** Ciência de Dados  
👩‍🏫 **Professora:** Heloísa Guimarães  
📅 **Teresina - PI, novembro/2026**

---

## 🔗 Links importantes

- 🚀 **Painel publicado (Streamlit Community Cloud):** https://cyqd47lu72r5g2pyxkyhmj.streamlit.app/
- 📦 **Base de dados (Kaggle):** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- 📄 **Relatório final (PDF):** `docs/Relatório_CD_3AVA.pdf`
- 📖 **Dicionário de dados (Anexo C):** `docs/dicionario_dados.md`
- 🤖 **Registro de uso de IA (Anexo D):** `uso_de_ia.md`

---

## 👥 1. Integrantes e frentes

O PDF do trabalho prevê equipes de até 4 integrantes. Como somos 5, a **Frente 4** foi dividida em duas (**Frente 4A** para o painel em Streamlit e **Frente 4B** para o relatório, a documentação e a governança de IA), de modo que cada integrante é responsável principal por uma frente. Todos participaram de todas as etapas e todos têm commits próprios e distribuídos no repositório.

- **Julia Beatriz Borges — Integrante 1 | Dono da Frente 1: Limpeza, Tratamento e Diário de Decisões:**
  - **Exploração inicial (EDA bruta):** carregamento dos 5 CSVs e verificação de `.shape`, `.info()`, `.isna().sum()`, `.duplicated().sum()` e `.describe()` antes de qualquer alteração. Principais achados: 610 produtos sem categoria (1,85%), 58,7% das avaliações sem comentário escrito, 814 linhas com `review_id` repetido e 768 pedidos nunca avaliados.
  - **Granularidade e junções:** identificação de que itens e avaliações repetem o mesmo `order_id` (9.803 pedidos com mais de um item e 547 com mais de uma avaliação). Definição da regra de resumir itens e avaliações por pedido antes das junções, mantendo uma linha por pedido e evitando duplicação e inflação das métricas.
  - **Limpeza de nulos e inconsistências:** filtro dos pedidos com `order_status == 'delivered'` (2.963 pedidos removidos, 3,0% da base), porque sem entrega não há como medir atraso. Criação de indicadores em vez de apagar linhas: `comentario_ausente` para avaliações sem texto e sinalização dos 165 pedidos com postagem anterior à compra (`envio_antes_compra`). Categorias nulas preenchidas com `sem_categoria`. Os 8 pedidos entregues sem data de entrega foram mantidos.
  - **Conversão de tipos e datas:** conversão das colunas de data com `pd.to_datetime(errors='coerce')` e de preço, frete e nota com `pd.to_numeric(errors='coerce')`, de modo que valores inválidos virem vazios em vez de interromper o processamento.
  - **Outliers e textos:** identificação de valores extremos de preço, frete e tempo de entrega pelo intervalo interquartil (IQR) e decisão de mantê-los, porque representam a operação real (por exemplo, o preço máximo de R$ 6.735,00 é uma venda possível). Padronização de texto com `.str.strip().str.lower()` em categorias e cidades e de estado em maiúsculas, o que não alterou nenhum valor nos arquivos originais, mas protege o pipeline contra amostras fora do padrão.
 
- **Ângelo Gabriel da Silva Assis — Integrante 2 | Dono da Frente 2: Transformações e Feature Engineering:**
  - **Feature engineering (5 técnicas, todas ligadas às perguntas do briefing):** diferença temporal (`tempo_entrega_dias`, `atraso_entrega_dias`, `dias_atraso`), indicadores binários (`houve_atraso`, `avaliacao_negativa`, `comentario_ausente`, `atraso_acima_30_dias`, `envio_antes_compra`), razão (`proporcao_frete`), discretização com `pd.cut()` (`faixa_atraso`, `faixa_avaliacao`) e agregação por pedido (`quantidade_itens`, `valor_itens`, `valor_frete`, `nota_media`).
  - **Codificação de dados categóricos:** *one-hot encoding* da região do cliente (variável nominal de baixa cardinalidade), gerando `regiao_Norte`, `regiao_Nordeste`, `regiao_Centro-Oeste`, `regiao_Sudeste` e `regiao_Sul`. A codificação por inteiros (0 a 4) foi testada e descartada, pois sugere uma ordem entre as regiões que não existe. As faixas de atraso e de avaliação foram mantidas como categorias ordenadas, com rótulos legíveis para o painel.
  - **Normalização e padronização:** `MinMaxScaler` (0 a 1) e `StandardScaler` (Z-score) sobre o valor dos itens, em colunas novas (`valor_itens_minmax` e `valor_itens_zscore`), mantendo o valor original em reais para os gráficos.
  - **Seleção de atributos:** correlação de Pearson e Spearman com a nota média do pedido, análise de variância (função `calcular_variancia`, limite de 0,01) e remoção de identificadores e indicadores com pouquíssimos casos, com justificativa de cada corte.

- **Pamella Roberta dos Santos Silva — Integrante 3 | Dona da Frente 3: Pipeline de Pré-Processamento e Reprodutibilidade:**
  - **Organização do repositório GitHub:** criação do repositório público no padrão `Projeto-Analise-Exploratoria-<NomeDaEquipe>`, organização das pastas e acompanhamento dos commits dos 5 integrantes.
  - **Função `preprocessar(...)`:** consolidação do código das Frentes 1 e 2 no módulo `src/pipeline.py`. A função recebe os cinco DataFrames brutos e devolve a tabela analítica, com uma linha por pedido entregue. A leitura dos arquivos fica fora dela, em `carregar_dados(pasta='data/raw')`, e os nomes dos arquivos ficam em um único dicionário (`ARQUIVOS`).
  - **Blindagem para o teste ao vivo:** funcionamento em amostras aleatórias sem quebrar por categoria ausente, divisão por zero, pedido sem item ou sem avaliação, valores nulos inéditos ou repetições, sem caminhos locais fixos.
  - **Geração do CSV final e dependências:** execução do pipeline na base completa (96.478 linhas e 33 colunas) para exportar o CSV final, conferindo que fique abaixo de 100 MB, e geração do `requirements.txt`.
  - **Dicionário de dados (Anexo C):** documentação das colunas da tabela analítica em `docs/dicionario_dados.md`.

- **João Vitor Rodrigues Santos — Integrante 4 | Dono da Frente 4A: Painel Interativo em Streamlit:**
  - **Estrutura multipage:** `app.py` e pasta `pages/`com uma página dedicada a cada uma das 3 perguntas do Briefing 2.
  - **Leitura do CSV final:** o painel lê a tabela analítica pré-processada salva no repositório nas pastas `data/tabela_analitica.csv`, com `@st.cache_data`, não utiliza limpeza dentro do  app. Também existe a opção de aceitar o envio de arquivo via upload de outra base gerada pelo pipeline, na qual posteriormente o resultado passa a valer em todas as páginas.
  - **Filtros interativos:** Estado do Cliente (UF), Categoria do Produto e Período de Compra, que atualizam métricas e gráficos e se mantêm ao trocar de página.
  - **Gráficos e conclusões de negócio:** títulos autoexplicativos, com um bloco de conclusão em cada página respondendo à pergunta do cliente.
  - **Deploy no Streamlit Community Cloud:** painel publicado a partir do GitHub.

- **Lia Rachel Ferreira de Sousa — Integrante 5 | Dona da Frente 4B: Relatório Final PDF, Governança de IA e Roteiro:**
  - **Relatório final em PDF (3 partes):** **Parte A — Sumário Executivo** (máx. 1 página, sem jargão técnico, com resposta às 3 perguntas e recomendações), **Parte B — Relatório Técnico** (9 tópicos obrigatórios) e **Parte C — Diário de Decisões** (Anexo B - apenas elaboração da tabela, ela foi preencchida por todos os integrantes).
  - **Arquivo `README.md`:** integrantes e frentes, briefing e perguntas, links, resumo do tratamento, desafios e conclusões.
  - **Governança e registro de uso de IA (`uso_de_ia.md`):** auditoria de código e commits para registrar os usos permitidos de IA na tabela do Anexo D (com link compartilhável).
  - **Coordenação da apresentação (10 min):** organização dos dois blocos (5 min Cliente + 5 min Técnico) e alinhamento da equipe para defender qualquer decisão.

### 📌 Resumo das frentes

- **Frente 1 (Julia Beatriz Borges):** limpeza e tratamento dos dados.
- **Frente 2 (Ângelo Gabriel da Silva Assis):** transformações (codificação, normalização e seleção de atributos) e feature engineering.
- **Frente 3 (Pamella Roberta dos Santos Silva):** pipeline de pré-processamento e reprodutibilidade.
- **Frente 4A (João Vitor Rodrigues Santos):** painel em Streamlit.
- **Frente 4B (Lia Rachel Ferreira de Sousa):** relatório final em PDF, README e registro de uso de IA.

---

## 🎯 2. Briefing recebido

O briefing vem da **Gerência de Experiência do Cliente da Olist**, plataforma brasileira de e-commerce que conecta pequenos e médios vendedores aos grandes marketplaces:

> *"Nossa nota média nas avaliações não está boa e eu não sei por onde começar. Tem cliente que dá nota 1 e não escreve nada. Quero entender o que está por trás disso para decidir onde investir no próximo semestre."*

### ❓ As três perguntas de negócio

1. **O que diferencia os pedidos avaliados com nota 1 ou 2 dos pedidos avaliados com nota 5?**
2. **O atraso na entrega explica as notas baixas? Em que medida?**
3. **Que ação a empresa deveria priorizar para reduzir as avaliações negativas?**

⚠️ *Nota metodológica:* Conforme restrição do edital, não foram criados modelos de IA, classificação ou previsão. O trabalho concentra-se em limpeza, pré-processamento, engenharia de atributos, análise exploratória (EDA) e comunicação dos resultados.

---

## 🗄️ 3. Dados utilizados

Foram usados os cinco arquivos previstos para este briefing, sendo três obrigatórios e dois complementares. O arquivo `olist_geolocation_dataset.csv` não foi utilizado, conforme o edital.

- `olist_orders_dataset.csv` *(obrigatório)*: 99.441 pedidos, com status e as datas de compra, aprovação, postagem, entrega e estimativa.
- `olist_order_items_dataset.csv` *(obrigatório)*: 112.650 itens vendidos, com preço e frete.
- `olist_products_dataset.csv` *(obrigatório)*: 32.951 produtos, de onde vem a categoria.
- `olist_order_reviews_dataset.csv` *(complementar)*: 99.224 avaliações, com nota de 1 a 5 e comentário.
- `olist_customers_dataset.csv` *(complementar)*: 99.441 clientes, de onde vêm cidade e estado.

Os arquivos se ligam por `order_id`, `product_id` e `customer_id`. Itens e avaliações podem repetir o mesmo pedido, então ambos são resumidos por pedido antes da junção. A tabela final tem uma linha por pedido entregue.

---

## 📁 4. Estrutura do repositório

```text
.
├── .gitignore
├── README.md
├── arquivo.md                         # registro dos links usados para Streamlit
├── requirements.txt
├── uso_de_ia.md                       # registro de uso de IA (Anexo D)
├── app.py                             # painel em Streamlit (página inicial)
├── utils.py                           # funções auxiliares do painel
├── pages/
│   ├── 1_Perfil_Notas_1_2_vs_5.py     # página da Pergunta 1
│   ├── 2_Impacto_do_Atraso.py         # página da Pergunta 2
│   └── 3_Priorizacao_de_Acoes.py      # página da Pergunta 3
├── data/
│   ├── processed/                     # base final tratada e pré-processada
│   ├── raw/                           # CSVs originais da Olist
│   └── tabela_analitica.csv           # CSV final, limpo e pré-processado
├── docs/
│   ├── dicionario_dados.md            # Anexo C
│   └── Relatório_CD_3AVA.pdf
├── notebook/                          # notebooks com todas as etapas comentadas e função preprocessar(...) - pipeline.ipynb

```
---

## ⚙️ 5. Como executar

1. **Clone o repositório e instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Para rodar o painel localmente:**

   ```bash
   streamlit run app.py
   ```

3. **Para usar o pipeline em qualquer recorte dos arquivos originais:**

   ```python
   from src.pipeline import carregar_dados, preprocessar

   dfs = carregar_dados("data/raw")   # a pasta é parâmetro, sem caminhos fixos
   tabela = preprocessar(*dfs)        # orders, items, products, reviews, customers
   ```

A função `preprocessar` recebe os cinco DataFrames brutos e devolve a tabela analítica. Ela foi executada sobre a base completa em poucos segundos e gerou **96.478 linhas e 33 colunas**, sem pedido repetido.

---

## 🛠️ 6. Processo de tratamento dos dados

O trabalho seguiu o ciclo de vida **CRISP-DM**, do entendimento do negócio até a entrega do painel ao cliente. A etapa de modelagem não foi executada por restrição do edital, sendo substituída por comparações entre grupos, proporções e correlações.

- **🔍 Exploração (EDA):** Antes de qualquer alteração, cada arquivo foi examinado com `.shape`, `.info()`, `.isna().sum()`, `.duplicated().sum()` e `.describe()`.
- **🧹 Limpeza:**
  - Foram mantidos apenas os pedidos com status `delivered`: 2.963 pedidos (3,0% da base) saíram do escopo, porque sem entrega não há como medir atraso.
  - Preços, fretes e tempos de entrega com valores extremos foram identificados pelo intervalo interquartil (IQR) e mantidos, pois representam a operação real.
  - Comentários ausentes não apagaram a avaliação. Foi criado o indicador `comentario_ausente`, já que o briefing se interessa justamente pelas notas sem texto.
  - Categorias nulas viraram `sem_categoria` (610 produtos, 1,85%).
- **🔄 Conversão e padronização de tipos:** As colunas de data foram convertidas com `pd.to_datetime(errors='coerce')`, e preço, frete e nota com `pd.to_numeric(errors='coerce')`. Textos de categoria e cidade passaram por `.str.strip().str.lower()`, e o estado ficou em maiúsculas.
- **🏷️ Codificação:** O estado foi agrupado em cinco regiões e codificado com *one-hot encoding* (`regiao_Norte`, `regiao_Nordeste`, `regiao_Centro-Oeste`, `regiao_Sudeste`, `regiao_Sul`). O pipeline fixa as cinco categorias, para que a tabela tenha sempre as mesmas colunas. As faixas de atraso e de avaliação foram mantidas como categorias ordenadas.
- **📏 Normalização e padronização:** O valor dos itens recebeu `MinMaxScaler` e `StandardScaler`, em colunas novas (`valor_itens_minmax` e `valor_itens_zscore`), preservando o valor original em reais para os gráficos.
- **✂️ Seleção de atributos:** Foram usados três filtros: correlação, variância e identificadores.
  - *Correlação com a nota média (Pearson):* ter atraso (-0,39), tempo de entrega (-0,33), tempo de transporte (-0,30), atraso em dias (-0,27), quantidade de itens (-0,12), valor do frete (-0,09), valor dos itens (-0,03) e proporção do frete (-0,03).
  - *Variância:* a função `calcular_variancia` marcou três colunas abaixo de 0,01 (`valor_itens_minmax`, `envio_antes_compra` e `atraso_acima_30_dias`), mantidas por justificativa (efeito da escala, sinal de qualidade do dado e relevância para a Pergunta 2).
  - *Remoção:* seis colunas saíram da tabela final: `order_status`, `customer_id`, `aprovacao_ausente`, `postagem_ausente`, `entrega_ausente` e `entrega_antes_envio`. A informação dos indicadores continua nas colunas de data, em que a ausência aparece como vazio.
- **🧬 Feature engineering:** Foram usadas cinco técnicas, todas ligadas às perguntas do briefing:
  - *Diferença temporal:* `tempo_entrega_dias`, `atraso_entrega_dias` e `dias_atraso`;
  - *Indicadores binários:* `houve_atraso`, `avaliacao_negativa`, `comentario_ausente`, `atraso_acima_30_dias` e `envio_antes_compra`;
  - *Razão:* `proporcao_frete`;
  - *Discretização com `pd.cut`:* `faixa_atraso` e `faixa_avaliacao`;
  - *Agregação por pedido:* `quantidade_itens`, `valor_itens`, `valor_frete` e `nota_media`.

  Os tempos de despacho (aprovação até postagem) e de transporte (postagem até entrega) foram calculados na análise a partir das colunas de data, e não foram gravados como colunas do CSV final.
- **🚀 Pipeline:** Todo o tratamento está reunido na função `preprocessar(...)`, em seis etapas (0 a 5): carregamento, limpeza de cada tabela, agregação por pedido, criação de atributos, codificação e escalonamento, e seleção de atributos. Há junções validadas (`validate` do pandas), cinco regiões fixas na codificação, tratamento de divisão por zero e remoção de repetições por chave. Foram feitos dez testes com amostras aleatórias (cinco de 500 linhas e cinco de 5.000 por arquivo), todos sem erro e sempre com as mesmas 33 colunas.

📖 O diário de decisões completo está na **Parte C** do relatório em PDF, e o dicionário de dados da tabela analítica está em `docs/dicionario_dados.md`.

---

## 🧩 7. Principais desafios encontrados

- **Granularidade:** Itens e avaliações repetem o mesmo pedido (9.803 pedidos têm mais de um item e 547 têm mais de uma avaliação). Foi preciso resumir ambos por pedido antes das junções para não duplicar linhas nem distorcer as contagens.
- **Pedidos sem item ou sem avaliação:** O pipeline precisou aceitar esses casos, que aparecem sempre que cada arquivo é sorteado de forma independente na amostra.
- **Categoria do pedido:** A regra do item mais caro não define a categoria quando há itens de preços iguais e categorias diferentes. Isso afetou 24 pedidos (0,02%) na comparação com a tabela analítica em Excel.
- **Atraso em dias inteiros:** O indicador `houve_atraso` mede atraso de ao menos um dia inteiro (6.534 pedidos), enquanto qualquer fração de dia soma 7.826 pedidos. Os 8 pedidos entregues sem data de entrega entram como sem atraso nos atributos inteiros.
- **Efeito do filtro de entregues:** Os pedidos não entregues têm nota média 1,75, então a base tratada é mais favorável que a original (nota média de 4,09 para 4,16). As conclusões valem para pedidos entregues.
- **Outliers:** Decidir manter os valores extremos de preço, frete e tempo de entrega, para não perder pedidos caros e regiões distantes.
- **Comentário ausente em pedidos sem avaliação:** Pedidos sem avaliação recebem `comentario_ausente = 1` na tabela final (57.542 pedidos, dos quais 646 nem foram avaliados). Por isso as análises de comentário usam apenas pedidos avaliados.
- **Equipe de 5 integrantes:** Dividir a carga de forma equilibrada e garantir commits de todos.

---

## 💡 8. Principais conclusões

A análise usou **96.478 pedidos entregues**, dos quais **95.832** receberam avaliação. A nota média é **4,16**, com **59,2%** de notas 5 e **12,8%** de notas 1 ou 2 (12.237 pedidos).

### 1️⃣ Pergunta 1: O que diferencia as notas 1 ou 2 da nota 5?
A diferença mais clara está no **tempo de entrega**: 15,7 dias nas notas baixas contra 9,2 dias nas notas 5 (valores típicos). Também pesam o **número de itens** (20,8% das notas baixas são de pedidos com mais de um item, contra 8,0% das notas 5) e a **região do cliente**: a taxa de nota baixa é de 16,7% no Nordeste e 11,8% no Sul, e entre os estados com mais de mil pedidos avaliados o pior é o Rio de Janeiro (18,3%), contra 10,6% em São Paulo. Preço, frete e proporção do frete quase não separam os grupos. Os clientes que dão nota 1 sem comentário existem, mas são minoria (22,4% dos pedidos de nota 1), e o silêncio é mais comum entre quem está satisfeito (64,1% das notas 5).

### 2️⃣ Pergunta 2: O atraso explica as notas baixas?
**Explica uma parte, não a maior parte.** Entre os pedidos entregues com atraso, **62,4%** receberam nota 1 ou 2, contra **9,2%** entre os entregues no prazo, e o efeito cresce com os dias de atraso (32,2% no atraso leve, 67,6% no moderado e 79,2% no crítico). Porém, **67,5%** das notas baixas vêm de pedidos entregues no prazo. Se os pedidos atrasados tivessem a mesma taxa dos pontuais, haveria cerca de 3.390 notas baixas a menos, ou 27,7% do total. Cumprir a data prometida ajuda, mas entregar rápido ajuda mais.

### 3️⃣ Pergunta 3: Ação prioritária
Reduzir os atrasos e o **tempo de transporte**, que é onde a entrega perde mais dias (26,1 dias nos pedidos atrasados contra 6,9 nos pontuais, enquanto o despacho pelo vendedor passa de 1,8 para 3,1 dias), com foco no **Rio de Janeiro** e no **Nordeste**. Se essas regiões tivessem a taxa de São Paulo, haveria cerca de 930 e 550 notas baixas a menos, respectivamente.

### 🏆 Recomendações da equipe (em ordem de prioridade)
1. **Reduzir os atrasos e o tempo de transporte**, com prioridade para o Rio de Janeiro e o Nordeste, e reforço nos meses de pico (novembro de 2017, fevereiro e março de 2018).
2. **Investigar os pedidos com mais de um item**, que recebem nota baixa em 26,7% dos casos contra 11,2% dos pedidos de um item só, inclusive quando chegam no prazo (24,5% contra 7,5%).
3. **Ler os 6.468 comentários das notas baixas de pedidos entregues no prazo**, porque esses casos não se explicam pelos dados de entrega nem de preço.

⚠️ **Limites:** A análise é observacional, então as relações descritas são associações e não provam causa. Cobre apenas pedidos entregues, entre 2016 e 2018 (os pedidos cancelados ou não entregues ficaram de fora e tiveram avaliações muito piores), e o atraso do indicador `houve_atraso` foi medido em dias inteiros. As causas dos picos mensais e do efeito de múltiplos itens são hipóteses que dependem de dados que a base não traz.

---

## 🤖 9. Uso de Inteligência Artificial

O uso de ferramentas de IA está registrado no arquivo `uso_de_ia.md`. Os trechos de código gerados ou adaptados com IA são marcados com o comentário `# [IA] registro N`, e os commits correspondentes trazem `[IA]` na mensagem.
