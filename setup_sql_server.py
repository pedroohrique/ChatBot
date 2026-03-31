import pyodbc
import os
from app.db.database import engine, SQL_SERVER_NAME, SQL_DATABASE
from app.db import models

def setup_database():
    print(f"Tentando conectar ao servidor SQL Server: {SQL_SERVER_NAME}")
    
    # Tentaremos conectar ao 'master' para criar nosso banco principal
    # Verifique se você possui o ODBC Driver 17 for SQL Server instalado no Windows.
    conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER_NAME};DATABASE=master;Trusted_Connection=yes;"
    
    try:
        # Autocommit = True é obrigatório no SQL Server para CREATE DATABASE
        conn = pyodbc.connect(conn_str, autocommit=True)
        cursor = conn.cursor()
        
        # Criação DB raw
        cursor.execute(f"IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = '{SQL_DATABASE}') BEGIN CREATE DATABASE {SQL_DATABASE} END")
        print(f"Banco de dados '{SQL_DATABASE}' foi criado (ou já existia) com sucesso no servidor.")
        conn.close()

        # Criação das Tabelas ORM
        print("Criando tabelas usando o SQLAlchemy...")
        models.Base.metadata.create_all(bind=engine)
        print("✨ Todas as tabelas configuradas perfeitamente!")

    except pyodbc.Error as e:
        print(f"\n[X] Erro ao conectar ao SQL Server!")
        print("Dicas para resolver:")
        print("1. O nome do servidor está correto? Altere 'SQL_SERVER_NAME' em database.py se precisar.")
        print("2. O serviço SQL Server está rodando no Windows Services?")
        print("3. O Driver ODBC (17 ou 18) está instalado na máquina?")
        print(f"\nDetalhes Técnicos: {e}")

if __name__ == "__main__":
    setup_database()
