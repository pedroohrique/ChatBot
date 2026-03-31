import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Defina as configurações do seu SQL Server
# Por padrão estamos assumindo "localhost" ou ".\SQLEXPRESS" e usando a autenticação do Windows (Trusted Connection)
SQL_SERVER_NAME = os.getenv("SQL_SERVER_NAME", r"localhost\SQLEXPRESS")
SQL_DATABASE = os.getenv("SQL_DATABASE", "padaria_db")

# A string de conexão usa mssql+pyodbc
# Usamos o ODBC Driver 17 for SQL Server. Se o seu for outro (ex: Driver 18), basta alterar aqui.
SQLALCHEMY_DATABASE_URL = (
    f"mssql+pyodbc://@{SQL_SERVER_NAME}/{SQL_DATABASE}"
    f"?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server"
)

# Criação do Engine (echo=True ajuda a ver as queries geradas no terminal)
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
