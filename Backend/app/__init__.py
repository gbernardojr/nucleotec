"""
Pacote principal da aplicação Nucleotec
"""
import os
from flask import Flask
from flask_cors import CORS
from .database import db
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

def create_app():
    """Fábrica de criação da aplicação Flask"""
    app = Flask(__name__)
    
    # ==========================================
    # CONFIGURAÇÃO DO BANCO DE DADOS (MySQL)
    # ==========================================
    
    # Configuração para MySQL com tratamento seguro
    DB_USER = os.getenv("DB_USER", "admin")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "Admin@123")
    DB_HOST = os.getenv("DB_HOST", "10.110.132.11")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "consultoria_db")
    
    # Debug: Mostra quais valores estão sendo lidos
    print(f"🔧 Configuração do Banco:")
    print(f"   Usuário: {DB_USER}")
    print(f"   Host: {DB_HOST}:{DB_PORT}")
    print(f"   Banco: {DB_NAME}")
    
    # Validação básica
    if not DB_HOST or DB_HOST.strip() == "":
        print("❌ ERRO: DB_HOST não configurado no .env")
        print("   Adicione: DB_HOST=10.110.132.11 (entre aspas se for IP)")
        raise ValueError("DB_HOST não configurado")
    
    # Codifica utilizador e senha
    encoded_user = quote_plus(str(DB_USER))
    encoded_password = quote_plus(str(DB_PASSWORD))
    
    # String de conexão MySQL
    SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://{encoded_user}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # ==========================================
    # INICIALIZAÇÃO DE EXTENSÕES
    # ==========================================
    
    # Inicializar extensões
    db.init_app(app)
    CORS(app)
    
    # ==========================================
    # REGISTRO DE BLUEPRINTS
    # ==========================================
    
    from .controllers.empresa_controller import empresa_bp
    from .controllers.ficha_controller import ficha_bp
    from .controllers.atendimento_controller import atendimento_bp
    from .controllers.consultor_controller import consultor_bp
    from .controllers.dashboard_controller import dashboard_bp
    from .controllers.atividade_controller import atividade_bp
    
    app.register_blueprint(empresa_bp, url_prefix='/api/empresas')
    app.register_blueprint(ficha_bp, url_prefix='/api/fichas')
    app.register_blueprint(atendimento_bp, url_prefix='/api/atendimentos')
    app.register_blueprint(consultor_bp, url_prefix='/api/consultores')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(atividade_bp, url_prefix='/api/atividades')
    
    # ==========================================
    # INICIALIZAÇÃO DO BANCO DE DADOS
    # ==========================================
    
    with app.app_context():
        try:
            db.create_all()
            print(f"✅ Banco de dados MySQL '{DB_NAME}' inicializado com sucesso!")
            print(f"📊 Conexão: {DB_HOST}:{DB_PORT}")
        except Exception as e:
            print(f"❌ Erro ao conectar com MySQL: {e}")
            print("\n🔧 SOLUÇÃO RÁPIDA:")
            print("   1. Verifique o arquivo .env:")
            print(f"      DB_HOST=\"10.110.132.11\"  # IP entre aspas")
            print("   2. Teste a conexão manualmente:")
            print(f"      mysql -h 10.110.132.11 -u admin -p")
            print("   3. Crie o banco se não existir:")
            print(f"      CREATE DATABASE consultoria_db;")
            raise e
    
    return app