# Instale as dependências antes de rodar:
# pip install fastapi uvicorn sqlalchemy pydantic mysql-connector-python python-dotenv

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, Enum as SqEnum, DECIMAL, exc
from sqlalchemy.orm import sessionmaker, declarative_base, Session, relationship
import enum
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# ==========================================
# 1. CONFIGURAÇÃO DA BASE DE DADOS (MySQL)
# ==========================================

# Lê as configurações das variáveis de ambiente (com valores padrão)
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "consultoria_db")

# Codifica utilizador e senha para evitar erros com caracteres especiais
encoded_user = quote_plus(DB_USER)
encoded_password = quote_plus(DB_PASSWORD)

SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://{encoded_user}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Criação da Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_recycle=3600  # Reconecta automaticamente conexões antigas
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependência para obter a sessão da base de dados
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 2. MODELOS (Tabelas da Base de Dados)
# ==========================================

class StatusEnum(str, enum.Enum):
    EXECUTADO = "Executado"
    REJEITADO = "Rejeitado"
    PENDENTE = "Pendente"

class Consultor(Base):
    __tablename__ = "consultores"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100))
    email = Column(String(100))
    
    atendimentos = relationship("Atendimento", back_populates="consultor")

class Ficha(Base):
    __tablename__ = "fichas"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, index=True)
    nome = Column(String(100))
    carga_horaria = Column(DECIMAL(5, 2))
    
    atendimentos = relationship("Atendimento", back_populates="ficha")

# ATUALIZAÇÃO: Tabela Empresas com todos os 17 campos solicitados
class Empresa(Base):
    __tablename__ = "empresas"
    id = Column(Integer, primary_key=True, index=True)
    
    # 1. Identificação
    cnpj = Column(String(18), unique=True, index=True)
    razao_social = Column(String(150))
    nome_fantasia = Column(String(150))
    cnes = Column(String(20)) # CNES Principal
    
    # 2. Endereço
    endereco = Column(String(200))
    bairro = Column(String(100))
    cidade = Column(String(100))
    estado = Column(String(2)) # UF
    cep = Column(String(10))
    
    # 3. Responsável Legal
    responsavel_nome = Column(String(100))
    responsavel_cpf = Column(String(14))
    responsavel_rg = Column(String(20))
    responsavel_estado_civil = Column(String(20))
    responsavel_nascimento = Column(Date, nullable=True)
    
    # 4. Contactos
    email = Column(String(100))
    telefone = Column(String(20))
    
    # 5. Outros
    indicacao_consultor = Column(String(100)) # Indicado pelo Consultor
    status = Column(String(20), default="Ativo")
    
    atendimentos = relationship("Atendimento", back_populates="empresa")

class Atendimento(Base):
    __tablename__ = "atendimentos"
    id = Column(Integer, primary_key=True, index=True)
    data_atendimento = Column(Date)
    status = Column(SqEnum(StatusEnum))
    
    id_empresa = Column(Integer, ForeignKey("empresas.id"))
    id_ficha = Column(Integer, ForeignKey("fichas.id"))
    id_consultor = Column(Integer, ForeignKey("consultores.id"), nullable=True)

    empresa = relationship("Empresa", back_populates="atendimentos")
    ficha = relationship("Ficha", back_populates="atendimentos")
    consultor = relationship("Consultor", back_populates="atendimentos")

# Tenta criar as tabelas ao iniciar a aplicação
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Erro ao conectar com a base de dados: {e}")

# ==========================================
# 3. SCHEMAS (Validação de Dados - Pydantic)
# ==========================================

class AtendimentoCreate(BaseModel):
    empresa_id: int
    ficha_id: int
    status: StatusEnum
    data_atendimento: date
    consultor_id: Optional[int] = None

# Schema de criação refletindo todos os campos da tabela
class EmpresaCreate(BaseModel):
    cnpj: str
    razao_social: str
    nome_fantasia: Optional[str] = None
    cnes: Optional[str] = None
    
    endereco: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    
    email: Optional[str] = None
    telefone: Optional[str] = None
    
    responsavel_nome: str
    responsavel_cpf: Optional[str] = None
    responsavel_rg: Optional[str] = None
    responsavel_estado_civil: Optional[str] = None
    responsavel_nascimento: Optional[date] = None
    
    indicacao_consultor: Optional[str] = None

# DTO para listagem no frontend (simplificado para a tabela)
class EmpresaDTO(BaseModel):
    id: int
    name: str          
    industry: str = "Saúde"     
    contact: str       
    status: str
    projects: int      
    cnpj: Optional[str] = None
    cidade: Optional[str] = None 
    
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_empresas: int
    fichas_executadas: int
    consultores_ativos: int

# ==========================================
# 4. CONTROLADORES API
# ==========================================

app = FastAPI(title="Consultoria Pro API")

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Rotas ---

@app.get("/api/dashboard/stats")
def get_stats(db: Session = Depends(get_db)):
    """Retorna os KPIs principais para os cartões do dashboard"""
    total_empresas = db.query(Empresa).count()
    total_fichas = db.query(Atendimento).filter(Atendimento.status == StatusEnum.EXECUTADO).count()
    total_consultores = db.query(Consultor).count()
    
    return [
        {"title": "Total de Empresas", "value": str(total_empresas), "change": "+0%", "trend": "neutral"},
        {"title": "Atendimentos", "value": str(total_fichas), "change": "+5%", "trend": "up"},
        {"title": "Consultores", "value": str(total_consultores), "change": "+0%", "trend": "neutral"},
        {"title": "Pendências", "value": "2", "change": "-2%", "trend": "down"}
    ]

@app.get("/api/dashboard/matrix")
def get_matrix(db: Session = Depends(get_db)):
    """
    Gera a matriz pivotada: Linhas=Empresas, Colunas=Fichas
    """
    empresas = db.query(Empresa).all()
    fichas = db.query(Ficha).all()
    atendimentos = db.query(Atendimento).all()

    # Mapeamento rápido
    atendimento_map = {}
    for a in atendimentos:
        status_code = "pendente"
        if a.status == StatusEnum.EXECUTADO:
            status_code = "concluido"
        elif a.status == StatusEnum.REJEITADO:
            status_code = "rejeitado"
            
        atendimento_map[(a.id_empresa, a.id_ficha)] = status_code

    matrix_data = []
    
    for emp in empresas:
        row = {"id": emp.id, "Empresa": emp.razao_social}
        for f in fichas:
            status = atendimento_map.get((emp.id, f.id), "pendente")
            row[f.nome] = status
        matrix_data.append(row)

    return matrix_data

@app.get("/api/empresas", response_model=List[EmpresaDTO])
def get_empresas(db: Session = Depends(get_db)):
    # Busca dados brutos da base de dados
    empresas = db.query(Empresa).all()
    
    # Transforma para o formato que o Frontend espera
    resultado = []
    for emp in empresas:
        resultado.append({
            "id": emp.id,
            # Exibe Nome Fantasia se existir, senão Razão Social
            "name": emp.nome_fantasia or emp.razao_social, 
            "industry": "Saúde",    
            "contact": emp.responsavel_nome or "", 
            "status": emp.status or "Ativo",
            "projects": len(emp.atendimentos),  
            "cnpj": emp.cnpj,
            "cidade": f"{emp.cidade}/{emp.estado}" if emp.cidade else ""
        })
    
    return resultado

@app.post("/api/empresas")
def create_empresa(empresa: EmpresaCreate, db: Session = Depends(get_db)):
    # 1. Verifica se CNPJ já existe
    db_empresa = db.query(Empresa).filter(Empresa.cnpj == empresa.cnpj).first()
    if db_empresa:
        raise HTTPException(status_code=400, detail="CNPJ já cadastrado no sistema.")
    
    # 2. Cria a nova empresa
    # O **empresa.model_dump() desempacota todos os campos do Pydantic para o Modelo SQLAlchemy
    nova_empresa = Empresa(**empresa.model_dump())
    nova_empresa.status = "Ativo"
    
    db.add(nova_empresa)
    try:
        db.commit()
        db.refresh(nova_empresa)
        return nova_empresa
    except Exception as e:
        db.rollback()
        print(f"Erro ao salvar: {e}")
        raise HTTPException(status_code=500, detail="Erro interno ao salvar empresa.")

@app.post("/api/atendimentos")
def create_atendimento(atendimento: AtendimentoCreate, db: Session = Depends(get_db)):
    db_atendimento = Atendimento(
        id_empresa=atendimento.empresa_id,
        id_ficha=atendimento.ficha_id,
        status=atendimento.status,
        data_atendimento=atendimento.data_atendimento,
        id_consultor=atendimento.consultor_id
    )
    db.add(db_atendimento)
    db.commit()
    db.refresh(db_atendimento)
    return db_atendimento

# --- Rota para popular a base com dados de teste (Seed) ---
@app.post("/api/seed")
def seed_data(db: Session = Depends(get_db)):
    # Verifica se já existem dados
    if db.query(Empresa).first():
        return {"message": "Base de dados já contém dados."}
    
    # 1. Criar Consultor
    c1 = Consultor(nome="João Silva", email="joao@consult.com")
    db.add(c1)
    db.commit()
    
    # 2. Criar Fichas
    f1 = Ficha(codigo="F001", nome="Jan", carga_horaria=4)
    f2 = Ficha(codigo="F002", nome="Fev", carga_horaria=8)
    f3 = Ficha(codigo="F003", nome="Mar", carga_horaria=8)
    db.add_all([f1, f2, f3])
    db.commit()
    
    # 3. Criar Empresas (Exemplos Básicos)
    empresas = [
        Empresa(cnpj="111", razao_social="TechSolutions", nome_fantasia="Tech Soluções", responsavel_nome="Carlos", cidade="São Paulo", estado="SP"),
        Empresa(cnpj="222", razao_social="Innovate Corp", nome_fantasia="Innovate", responsavel_nome="Ana", cidade="Rio de Janeiro", estado="RJ"),
    ]
    db.add_all(empresas)
    db.commit()
    
    return {"message": "Dados de teste (Seed) criados com sucesso!"}

if __name__ == "__main__":
    import uvicorn
    # Executa o servidor na porta 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)