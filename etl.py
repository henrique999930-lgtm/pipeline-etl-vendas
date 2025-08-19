import os
import psycopg2
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, text # <--- LINHA CORRIGIDA 1

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# --- 1. CONEXÃO COM O BANCO DE DADOS ---
# Usaremos a SQLAlchemy engine para facilitar a inserção de dados com Pandas
try:
    conn_string = os.getenv("DATABASE_URL")
    engine = create_engine(conn_string)
    print("Conexão com o PostgreSQL bem-sucedida (usando SQLAlchemy)!")
except Exception as e:
    print(f"Erro ao conectar ao banco de dados: {e}")
    exit()

# --- 2. CRIAÇÃO DAS TABELAS (Executado apenas se necessário) ---
# O código de criação de tabelas já foi executado.
# Se precisar recriar, você pode descomentar e rodar o script anterior.

# --- 3. FASE DE EXTRAÇÃO (EXTRACT) ---
# Onde os dados brutos são lidos.

try:
    print("Iniciando a fase de Extração...")
    # Caminho para a pasta de dados
    data_path = 'data'
    
    # Lendo os arquivos CSV para DataFrames do Pandas
    df_pedidos = pd.read_csv(os.path.join(data_path, 'pedidos.csv'))
    df_itens = pd.read_csv(os.path.join(data_path, 'itens_pedido.csv'))
    df_produtos = pd.read_csv(os.path.join(data_path, 'produtos.csv'))
    
    print("Arquivos CSV lidos com sucesso!")

except FileNotFoundError as e:
    print(f"Erro: Arquivo não encontrado. Verifique se os arquivos CSV estão na pasta 'data'. Detalhes: {e}")
    exit()
except Exception as e:
    print(f"Erro na fase de extração: {e}")
    exit()

# --- 4. FASE DE TRANSFORMAÇÃO (TRANSFORM) ---
# Onde os dados são limpos, combinados e preparados para o carregamento.

print("\nIniciando a fase de Transformação...")

# Juntando (merge) os dataframes para criar uma visão completa do pedido
df_merged = pd.merge(df_itens, df_pedidos, on='id_pedido')
df_merged = pd.merge(df_merged, df_produtos, on='id_produto')

# Convertendo a coluna de data para o formato datetime
df_merged['data_pedido'] = pd.to_datetime(df_merged['data_pedido'])

# Calculando novas métricas
df_merged['valor_total'] = df_merged['quantidade'] * df_merged['preco_unitario']
df_merged['lucro'] = df_merged['valor_total'] - (df_merged['quantidade'] * df_merged['custo_produto'])

# Preparando as tabelas de Dimensão
# DIM_PRODUTO
dim_produto = df_produtos[['id_produto', 'nome_produto', 'categoria']].rename(columns={'id_produto': 'produto_id'})
dim_produto = dim_produto.drop_duplicates(subset=['produto_id'])

# DIM_CLIENTE (simplificada)
dim_cliente = df_pedidos[['id_cliente']].rename(columns={'id_cliente': 'cliente_id'})
dim_cliente = dim_cliente.drop_duplicates(subset=['cliente_id'])

# DIM_TEMPO
dim_tempo = df_merged[['data_pedido']].rename(columns={'data_pedido': 'data'})
dim_tempo['ano'] = dim_tempo['data'].dt.year
dim_tempo['mes'] = dim_tempo['data'].dt.month
dim_tempo['dia'] = dim_tempo['data'].dt.day
dim_tempo['dia_da_semana'] = dim_tempo['data'].dt.dayofweek # Segunda=0, Domingo=6
dim_tempo = dim_tempo.drop_duplicates(subset=['data'])

# Preparando a Tabela FATO_VENDAS
fato_vendas = df_merged[[
    'id_produto', 
    'id_cliente', 
    'data_pedido', 
    'quantidade', 
    'preco_unitario', 
    'custo_produto', # renomeado para custo_unitario
    'valor_total', 
    'lucro'
]].rename(columns={
    'id_produto': 'produto_key',
    'id_cliente': 'cliente_key',
    'data_pedido': 'data_key',
    'custo_produto': 'custo_unitario'
})

print("Transformação de dados concluída!")

# --- 5. FASE DE CARGA (LOAD) ---
# Onde os dados transformados são inseridos no Data Warehouse.

print("\nIniciando a fase de Carga...")

try:
    # Limpando as tabelas antes de inserir novos dados para evitar duplicatas
    with engine.connect() as conn:
        trans = conn.begin()
        # <--- LINHA CORRIGIDA 2
        conn.execute(text('TRUNCATE TABLE fato_vendas, dim_produto, dim_cliente, dim_tempo RESTART IDENTITY CASCADE;'))
        trans.commit()
    print("Tabelas existentes limpas (TRUNCATE).")

    # Carregando os DataFrames nas tabelas do banco de dados
    # O parâmetro if_exists='append' adiciona os dados. 'index=False' evita que o índice do DataFrame seja salvo.
    dim_produto.to_sql('dim_produto', engine, if_exists='append', index=False)
    print(f"{len(dim_produto)} registros carregados em dim_produto.")
    
    dim_cliente.to_sql('dim_cliente', engine, if_exists='append', index=False)
    print(f"{len(dim_cliente)} registros carregados em dim_cliente.")
    
    dim_tempo.to_sql('dim_tempo', engine, if_exists='append', index=False)
    print(f"{len(dim_tempo)} registros carregados em dim_tempo.")
    
    fato_vendas.to_sql('fato_vendas', engine, if_exists='append', index=False)
    print(f"{len(fato_vendas)} registros carregados em fato_vendas.")
    
    print("\nCarga de dados concluída com sucesso!")

except Exception as e:
    print(f"Erro na fase de carga: {e}")

finally:
    # A engine gerencia as conexões, então não precisamos fechar manualmente.
    print("Processo ETL finalizado.")