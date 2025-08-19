# 📊 Pipeline de ETL e Dashboard de Vendas

## 📝 Descrição do Projeto

Este projeto simula um pipeline de dados completo. O objetivo é extrair dados de vendas de arquivos CSV, processá-los utilizando Python e Pandas, armazená-los em um banco de dados PostgreSQL com um schema otimizado para análise (Star Schema) e, por fim, visualizar os insights de negócio em um dashboard interativo construído com Streamlit.

Este projeto foi desenvolvido com o auxílio do Gemini, percorrendo todas as etapas desde a configuração do ambiente até a criação do dashboard final.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Bibliotecas:** Pandas, SQLAlchemy, Psycopg2, Streamlit, Python-Dotenv
- **Banco de Dados:** PostgreSQL
- **Ferramentas de Desenvolvimento:** VS Code, Git & GitHub

---

## 🚀 Como Executar o Projeto

Siga os passos abaixo para executar o projeto localmente:

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git](https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git)
    cd NOME_DO_REPOSITORIO
    ```

2.  **Crie e ative o ambiente virtual:**
    ```bash
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```

3.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure o Banco de Dados:**
    - Instale o PostgreSQL.
    - Crie um banco de dados chamado `vendas_dw`.
    - Crie um arquivo `.env` na raiz do projeto e adicione sua string de conexão:
      `DATABASE_URL="postgresql://usuario:senha@localhost:5432/vendas_dw"`

5.  **Execute o Pipeline de ETL:**
    Este script irá criar as tabelas e carregar os dados.
    ```bash
    python etl.py
    ```

6.  **Execute o Dashboard:**
    ```bash
    streamlit run dashboard.py
    ```
    O dashboard estará disponível em `http://localhost:8501`.

---

## 🖼️ Screenshots do Dashboard

*(Aqui você vai colocar as imagens do seu dashboard funcionando. No site do GitHub, você pode editar este arquivo e simplesmente arrastar e soltar as imagens nesta área.)*

**Dashboard - Métricas Principais e Gráficos:**
![Dashboard Screenshot](image_249aa8.png)