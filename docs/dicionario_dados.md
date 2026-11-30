[IA] registro 3

# Anexo C — Dicionário de Dados do Projeto

## 1. Fontes de Dados de Origem (Entradas do Pipeline)

As cinco tabelas brutas carregadas no início do fluxo passam por limpeza, padronização de tipos, agregação por pedido (`order_id`) e enriquecimento antes da consolidação final.

| Arquivo CSV de Origem | Papel no Projeto | Campos Principais Utilizados | 
| ----- | ----- | ----- | 
| `olist_orders_dataset.csv` | Base principal de pedidos; define o recorte de pedidos entregues (`delivered`) e os marcos temporais de compra, aprovação, envio, entrega e estimativa. | `order_id`, `customer_id`, `order_status`, `order_purchase_timestamp`, `order_approved_at`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `order_estimated_delivery_date` | 
| `olist_order_items_dataset.csv` | Itens vinculados a cada pedido; base para contagem de itens, somatório de preços e frete, e identificação da categoria do item de maior valor. | `order_id`, `order_item_id`, `product_id`, `price`, `freight_value` | 
| `olist_products_dataset.csv` | Catálogo de produtos; fornece a categoria original associada aos itens vendidos. | `product_id`, `product_category_name` | 
| `olist_order_reviews_dataset.csv` | Avaliações registradas pelos clientes; permite calcular nota média, quantidade de avaliações e ausência de comentário textual. | `review_id`, `order_id`, `review_score`, `review_creation_date`, `review_comment_message` | 
| `olist_customers_dataset.csv` | Cadastro geográfico dos clientes; fornece cidade e UF para mapeamento regional e criação de variáveis dummy. | `customer_id`, `customer_city`, `customer_state` | 

## 2. Estrutura da Tabela Analítica Final (33 Colunas)

### 2.1 Identificação e Datas do Pedido

| Coluna | Tipo | Origem | Descrição e Regra de Construção | 
| ----- | ----- | ----- | ----- | 
| `order_id` | `string` | `orders` | Identificador único do pedido. Chave primária da tabela final, sem duplicatas (1 linha por pedido entregue). | 
| `order_purchase_timestamp` | `datetime64` | `orders` | Data e hora em que o pedido foi realizado pelo cliente, convertida com tratamento de valores inválidos. | 
| `order_approved_at` | `datetime64` | `orders` | Data e hora de aprovação do pagamento do pedido. Pode conter `NaT` quando ausente na base original. | 
| `order_delivered_carrier_date` | `datetime64` | `orders` | Data e hora em que o pedido foi postado ou repassado à transportadora. Pode conter `NaT` quando ausente. | 
| `order_delivered_customer_date` | `datetime64` | `orders` | Data e hora em que o pedido foi efetivamente entregue ao cliente. Pode conter `NaT` quando ausente. | 
| `order_estimated_delivery_date` | `datetime64` | `orders` | Data estimada de entrega informada ao cliente no pedido; referência base para o cálculo de atraso. | 

### 2.2 Métricas e Indicadores de Logística e Prazo

| Coluna | Tipo | Origem | Descrição e Regra de Construção | 
| ----- | ----- | ----- | ----- | 
| `envio_antes_compra` | `int (0/1)` | Derivada | Sinaliza inconsistência temporal em que a postagem ocorreu antes da compra (`1` se envio < compra; `0` caso contrário). | 
| `tempo_entrega_dias` | `float64` | Derivada | Duração total decorrida entre a compra e a entrega ao cliente, em dias corridos com fração decimal. | 
| `atraso_entrega_dias` | `float64` | Derivada | Diferença em dias entre entrega real e estimada. Negativo indica entrega adiantada; positivo indica atraso. | 
| `atraso_acima_30_dias` | `int (0/1)` | Derivada | Indicador binário de atraso severo superior a 30 dias (`1` se `atraso_entrega_dias > 30`; `0` caso contrário). | 
| `dias_atraso` | `int64` | Derivada | Atraso em dias convertido para número inteiro, preenchendo valores nulos com `0` para discretização. | 
| `houve_atraso` | `int (0/1)` | Derivada | Indicador binário de ocorrência de atraso na entrega (`1` se `dias_atraso > 0`; `0` se no prazo ou adiantado). | 
| `faixa_atraso` | `category` | Derivada | Classificação em faixas: *No prazo / Adiantado* (<= 0), *Atraso leve* (1–3), *Atraso moderado* (4–7) e *Atraso crítico* (> 7). | 

### 2.3 Itens, Valores Financeiros e Escalonamento (Agregados por Pedido)

| Coluna | Tipo | Origem | Descrição e Regra de Construção | 
| ----- | ----- | ----- | ----- | 
| `quantidade_itens` | `int` | `order_items` | Quantidade total de itens registrados no pedido (contagem de `order_item_id`; `0` se ausente na amostra). | 
| `valor_itens` | `float64` | `order_items` | Soma dos preços dos produtos do pedido (sem frete), em R\$. Outliers mantidos conforme decisão técnica. | 
| `valor_frete` | `float64` | `order_items` | Soma dos valores de frete dos itens do pedido, em R\$. Outliers mantidos conforme decisão técnica. | 
| `categoria_produto` | `string` | `products` | Categoria principal do pedido, definida pelo item de maior preço; preenchida com `sem_categoria` quando ausente. | 
| `proporcao_frete` | `float64` | Derivada | Participação relativa do frete no valor total pago: `valor_frete / (valor_itens + valor_frete)`, entre 0 e 1. | 
| `valor_itens_minmax` | `float64` | Derivada | `valor_itens` normalizado para o intervalo \[0, 1\] via `MinMaxScaler`, preservando a coluna original. | 
| `valor_itens_zscore` | `float64` | Derivada | `valor_itens` padronizado via `StandardScaler` (média 0 e desvio padrão 1). | 

### 2.4 Avaliações e Satisfação do Cliente (Agregados por Pedido)

| Coluna | Tipo | Origem | Descrição e Regra de Construção | 
| ----- | ----- | ----- | ----- | 
| `nota_media` | `float64` | `reviews` | Média das notas de satisfação (`review_score`, de 1 a 5) atribuídas ao pedido (`NaN` se não avaliado). | 
| `quantidade_avaliacoes` | `int` | `reviews` | Total de registros de avaliação vinculados ao pedido (contagem de `review_id`; `0` se não avaliado). | 
| `comentario_ausente` | `int (0/1)` | Derivada | Indica ausência de comentário escrito: `1` se todas as avaliações vieram sem texto (ou sem avaliação); `0` se há texto. | 
| `avaliacao_negativa` | `int (0/1)` | Derivada | Indicador binário de insatisfação do cliente (`1` se `nota_media` estiver entre 1 e 2; `0` caso contrário). | 
| `faixa_avaliacao` | `category` | Derivada | Agrupamento categórico das avaliações em faixas estilo NPS: *Detrator* (0,5–2,5), *Neutro* (2,5–3,5) e *Promotor* (3,5–5,5). | 

### 2.5 Geografia e Codificação Regional do Cliente

| Coluna | Tipo | Origem | Descrição e Regra de Construção | 
| ----- | ----- | ----- | ----- | 
| `customer_city` | `string` | `customers` | Nome do município do cliente padronizado em letras minúsculas e sem espaços extras. | 
| `customer_state` | `string` | `customers` | Sigla da Unidade Federativa (UF) do cliente padronizada em 2 letras maiúsculas. | 
| `regiao_cliente` | `category` | Derivada | Macrorregião brasileira mapeada a partir da UF: *Norte*, *Nordeste*, *Centro-Oeste*, *Sudeste* ou *Sul*. | 
| `regiao_Norte` | `int (0/1)` | Derivada | Variável dummy (One-Hot Encoding) igual a `1` quando `regiao_cliente == 'Norte'`; `0` caso contrário. | 
| `regiao_Nordeste` | `int (0/1)` | Derivada | Variável dummy (One-Hot Encoding) igual a `1` quando `regiao_cliente == 'Nordeste'`; `0` caso contrário. | 
| `regiao_Centro-Oeste` | `int (0/1)` | Derivada | Variável dummy (One-Hot Encoding) igual a `1` quando `regiao_cliente == 'Centro-Oeste'`; `0` caso contrário. | 
| `regiao_Sudeste` | `int (0/1)` | Derivada | Variável dummy (One-Hot Encoding) igual a `1` quando `regiao_cliente == 'Sudeste'`; `0` caso contrário. | 
| `regiao_Sul` | `int (0/1)` | Derivada | Variável dummy (One-Hot Encoding) igual a `1` quando `regiao_cliente == 'Sul'`; `0` caso contrário. | 

## 3. Colunas Removidas na Seleção de Atributos

Na etapa final de seleção de atributos (`COLUNAS_REMOVER`), seis colunas foram descartadas da tabela analítica por apresentarem valor constante após filtragem, caráter puramente relacional ou baixíssima variância.

| Coluna Removida | Origem | Justificativa da Remoção | Preservação da Informação | 
| ----- | ----- | ----- | ----- | 
| `order_status` | `orders` | Após o filtro de pedidos entregues, a coluna torna-se constante (apenas `delivered`). | O universo da tabela final já representa exclusivamente pedidos entregues. | 
| `customer_id` | `orders` | Identificador relacional usado no cruzamento entre pedidos e clientes, sem valor analítico direto. | `order_id` permanece como chave e os dados geográficos seguem disponíveis na tabela. | 
| `postagem_ausente` | Derivada | Flag com baixíssima variância na base e redundante frente à própria data de postagem. | Representada por valores ausentes (`NaT`) em `order_delivered_carrier_date`. | 
| `entrega_ausente` | Derivada | Flag com baixíssima variância na base e redundante frente à data de entrega ao cliente. | Representada por valores ausentes (`NaT`) em `order_delivered_customer_date`. | 
| `aprovacao_ausente` | Derivada | Flag com baixíssima variância na base, já visível diretamente na data de aprovação. | Representada por valores ausentes (`NaT`) em `order_approved_at`. | 
| `entrega_antes_envio` | Derivada | Flag com baixíssima variância na base (ocorrência residual em relação ao total de pedidos). | As datas de envio e entrega permanecem disponíveis na tabela para auditoria. | 
