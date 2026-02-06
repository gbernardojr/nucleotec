"""
Schemas Pydantic para a aplicação NucleoTec
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from app.models.models import StatusEnum

# ==========================================
# SCHEMAS EMPRESAS (para empresa_controller.py)
# ==========================================

class EmpresaCreateSchema(BaseModel):
    """Schema para criação de empresa"""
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
    
    class Config:
        from_attributes = True

class EmpresaSchema(BaseModel):
    """Schema para retorno de empresa"""
    id: int
    name: str          
    industry: str = "Saúde"     
    contact: str       
    status: str
    projects: int      
    cnpj: Optional[str] = None
    cidade: Optional[str] = None
    
    # Campos completos para edição
    razao_social: Optional[str] = None
    nome_fantasia: Optional[str] = None
    cnes: Optional[str] = None
    endereco: Optional[str] = None
    bairro: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    responsavel_nome: Optional[str] = None
    responsavel_cpf: Optional[str] = None
    responsavel_rg: Optional[str] = None
    responsavel_estado_civil: Optional[str] = None
    responsavel_nascimento: Optional[date] = None
    indicacao_consultor: Optional[str] = None
    
    class Config:
        from_attributes = True

# ==========================================
# SCHEMAS FICHAS (para ficha_controller.py)
# ==========================================

class FichaCreateSchema(BaseModel):
    """Schema para criação de ficha"""
    codigo: str
    nome: str
    carga_horaria: Optional[float] = 0.0
    horas_me: Optional[float] = 0.0
    horas_epp: Optional[float] = 0.0
    descricao: Optional[str] = ""

class FichaSchema(BaseModel):
    """Schema para retorno de ficha"""
    id: int
    codigo: str
    nome: str
    carga_horaria: float
    horas_me: float
    horas_epp: float
    descricao: Optional[str] = ""
    
    class Config:
        from_attributes = True

# ==========================================
# SCHEMAS CONSULTORES (para consultor_controller.py)
# ==========================================

class ConsultorCreateSchema(BaseModel):
    """Schema para criação de consultor"""
    nome: str
    email: Optional[str] = None

class ConsultorSchema(BaseModel):
    """Schema para retorno de consultor"""
    id: int
    nome: str
    email: Optional[str] = None
    
    class Config:
        from_attributes = True

# ==========================================
# SCHEMAS ATENDIMENTOS (para atendimento_controller.py)
# ==========================================

class AtendimentoCreateSchema(BaseModel):
    """Schema para criação de atendimento"""
    empresa_id: int
    ficha_id: int
    consultor_id: Optional[int] = None
    data_atendimento: date
    status: StatusEnum = StatusEnum.PENDENTE
    quantidade_horas: Optional[float] = None

class AtendimentoSchema(BaseModel):
    """Schema para retorno de atendimento"""
    id: int
    empresa_id: int
    ficha_id: int
    consultor_id: Optional[int] = None
    data_atendimento: date
    status: StatusEnum
    quantidade_horas: Optional[float] = None
    
    class Config:
        from_attributes = True

# ==========================================
# SCHEMAS ATIVIDADES (para atividade_controller.py)
# ==========================================

class AtividadeCreateSchema(BaseModel):
    """Schema para criação de atividade"""
    atendimento_id: int
    data_atividade: date
    descricao: str
    horas_gastas: float

class AtividadeSchema(BaseModel):
    """Schema para retorno de atividade"""
    id: int
    atendimento_id: int
    data_atividade: date
    descricao: str
    horas_gastas: float
    nome_empresa: Optional[str] = None
    nome_ficha: Optional[str] = None
    horas_totais_atendimento: Optional[float] = 0
    horas_acumuladas: Optional[float] = 0
    horas_restantes: Optional[float] = 0
    
    class Config:
        from_attributes = True

# ==========================================
# SCHEMAS COMPATIBILIDADE (mantenha os existentes)
# ==========================================

# Mantenha os schemas originais para compatibilidade
class EmpresaCreate(BaseModel):
    """Schema original para criação de empresa"""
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

class EmpresaDTO(BaseModel):
    """Schema original para retorno de empresa"""
    id: int
    name: str          
    industry: str = "Saúde"     
    contact: str       
    status: str
    projects: int      
    cnpj: Optional[str] = None
    cidade: Optional[str] = None
    
    razao_social: Optional[str] = None
    nome_fantasia: Optional[str] = None
    cnes: Optional[str] = None
    endereco: Optional[str] = None
    bairro: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    responsavel_nome: Optional[str] = None
    responsavel_cpf: Optional[str] = None
    responsavel_rg: Optional[str] = None
    responsavel_estado_civil: Optional[str] = None
    responsavel_nascimento: Optional[date] = None
    indicacao_consultor: Optional[str] = None
    
    class Config:
        from_attributes = True

class FichaCreate(BaseModel):
    """Schema original para criação de ficha"""
    codigo: str
    nome: str
    horas_me: float
    horas_epp: float

class FichaDTO(BaseModel):
    """Schema original para retorno de ficha"""
    id: int
    codigo: str
    nome: str
    horas_me: float
    horas_epp: float
    
    class Config:
        from_attributes = True

class ConsultorCreate(BaseModel):
    """Schema original para criação de consultor"""
    nome: str
    email: str

class ConsultorDTO(BaseModel):
    """Schema original para retorno de consultor"""
    id: int
    nome: str
    email: str
    
    class Config:
        from_attributes = True

class AtendimentoCreate(BaseModel):
    """Schema original para criação de atendimento"""
    empresa_id: int
    ficha_id: int
    consultor_id: Optional[int] = None
    data_atendimento: date
    data_inicio: Optional[date] = None
    termino_previsto: Optional[date] = None
    quantidade_horas: Optional[float] = None
    status: StatusEnum = StatusEnum.PENDENTE
    numero_demanda: Optional[str] = None
    numero_proposta: Optional[str] = None
    numero_movimento: Optional[str] = None

class AtendimentoDTO(BaseModel):
    """Schema original para retorno de atendimento"""
    id: int
    data_atendimento: date
    data_inicio: Optional[date] = None
    termino_previsto: Optional[date] = None
    quantidade_horas: Optional[float] = None
    status: StatusEnum
    numero_demanda: Optional[str] = None
    numero_proposta: Optional[str] = None
    numero_movimento: Optional[str] = None
    id_empresa: int
    id_ficha: int
    id_consultor: Optional[int] = None
    empresa_nome: Optional[str] = None
    ficha_nome: Optional[str] = None
    consultor_nome: Optional[str] = None
    
    class Config:
        from_attributes = True