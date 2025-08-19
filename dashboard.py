import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
# (O Streamlit precisa saber como conectar ao banco)
load_dotenv()

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Vendas",
    page_icon="📊",
    layout="wide"
)

# --- Conexão com o Banco de Dados ---
# A função de conexão NÃO deve ser cacheada
def get_db_engine():
    try:
        conn_string = os.getenv("DATABASE_URL")
        engine = create_engine(conn_string)
        return engine
    except Exception as e:
        st.error(f"Erro ao conectar ao banco de dados: {e}")
        return None

engine = get_db_engine()

# --- Carregamento dos Dados ---
# Usamos @st.cache_data para que os dados não sejam recarregados a cada interação
@st.cache_data
def carregar_dados(_engine):
    if _engine:
        try:
            query = """
            SELECT
                t.data,
                p.nome_produto,
                p.categoria,
                c.cliente_id,
                fv.quantidade,
                fv.valor_total,
                fv.lucro
            FROM fato_vendas fv
            JOIN dim_tempo t ON fv.data_key = t.data
            JOIN dim_produto p ON fv.produto_key = p.produto_id
            JOIN dim_cliente c ON fv.cliente_key = c.cliente_id;
            """
            df = pd.read_sql(query, _engine)
            return df
        except Exception as e:
            st.error(f"Erro ao carregar dados: {e}")
            return pd.DataFrame() # Retorna um dataframe vazio em caso de erro
    return pd.DataFrame()

# Carrega o dataframe principal
df_vendas = carregar_dados(engine)

# --- Início do Dashboard ---
st.title("📊 Dashboard de Análise de Vendas")
st.markdown("---")

if not df_vendas.empty:
    # --- Métricas Principais ---
    st.header("Métricas Principais")
    
    col1, col2, col3 = st.columns(3)
    
    total_receita = df_vendas['valor_total'].sum()
    total_lucro = df_vendas['lucro'].sum()
    total_pedidos = len(df_vendas)

    col1.metric("Receita Total", f"R$ {total_receita:,.2f}")
    col2.metric("Lucro Total", f"R$ {total_lucro:,.2f}")
    col3.metric("Total de Pedidos", f"{total_pedidos}")
    
    st.markdown("---")

    # --- Gráficos ---
    st.header("Análises Visuais")
    
    # Gráfico 1: Vendas por Categoria
    vendas_por_categoria = df_vendas.groupby('categoria')['valor_total'].sum().sort_values(ascending=False)
    st.subheader("Vendas Totais por Categoria")
    st.bar_chart(vendas_por_categoria)
    
    # Gráfico 2: Vendas por Produto
    vendas_por_produto = df_vendas.groupby('nome_produto')['valor_total'].sum().sort_values(ascending=False)
    st.subheader("Top Produtos por Vendas")
    st.bar_chart(vendas_por_produto)
    
    # --- Tabela de Dados ---
    st.markdown("---")
    st.header("Dados Brutos")
    st.dataframe(df_vendas)
    
else:
    st.warning("Não foi possível carregar os dados do banco. Verifique a conexão e o processo de ETL.")