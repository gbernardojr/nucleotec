from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv
from app.models.models import Base

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# ==========================================
# CONFIGURAÇÃO DA BASE DE DADOS (MySQL)
# ==========================================

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "consultoria_db")

# Codifica o usuário e a senha para evitar erros com caracteres especiais
encoded_user = quote_plus(DB_USER)
encoded_password = quote_plus(DB_PASSWORD)

SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://{encoded_user}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Criação da Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_recycle=3600  # Reconecta automaticamente conexões antigas
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def get_db():
    """
    Dependência para obter a sessão da base de dados.
    Utilizada nos endpoints FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Inicializa o banco de dados criando todas as tabelas.
    """
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tabelas criadas com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao criar tabelas: {e}")
