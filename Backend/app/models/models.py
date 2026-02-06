"""
Modelos SQLAlchemy para a aplicação NucleoTec - Estrutura REAL do banco
"""
from app.database import db
import enum

# ==========================================
# ENUMS
# ==========================================

class StatusEnum(enum.Enum):
    """Enum para status de atendimento"""
    EXECUTADO = "Executado"
    REJEITADO = "Rejeitado"
    PENDENTE = "Pendente"

class BeneficiarioEnum(enum.Enum):
    """Enum para beneficiário"""
    SIM = "Sim"
    NAO = "Não"
    EM_CLASSIFICACAO = "Em Classificação"

# ==========================================
# MODELO EMPRESA (ESTRUTURA REAL DO BANCO)
# ==========================================

class Empresa(db.Model):
    """Modelo para empresas - ESTRUTURA REAL DO BANCO"""
    __tablename__ = "empresas"
    __table_args__ = {'extend_existing': True}  # ✅ Usa tabela existente
    
    # Colunas IDENTIFICADAS NO BANCO (26 colunas)
    id = db.Column(db.Integer, primary_key=True, index=True, nullable=False)
    cnpj = db.Column(db.String(18), unique=True, index=True, nullable=True)
    razao_social = db.Column(db.String(150), nullable=True)
    nome_fantasia = db.Column(db.String(150), nullable=True)
    cnes = db.Column(db.String(20), nullable=True)
    endereco = db.Column(db.String(200), nullable=True)
    bairro = db.Column(db.String(100), nullable=True)
    cidade = db.Column(db.String(100), nullable=True)
    estado = db.Column(db.String(2), nullable=True)
    cep = db.Column(db.String(10), nullable=True)
    responsavel_nome = db.Column(db.String(100), nullable=True)
    responsavel_cpf = db.Column(db.String(14), nullable=True)
    responsavel_rg = db.Column(db.String(20), nullable=True)
    responsavel_estado_civil = db.Column(db.String(20), nullable=True)
    responsavel_nascimento = db.Column(db.Date, nullable=True)
    email = db.Column(db.String(100), nullable=True)
    telefone = db.Column(db.String(20), nullable=True)
    indicacao_consultor = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=True, default="Ativo")
    
    # COLUNAS EXTRAS IDENTIFICADAS (não estavam no modelo original)
    Codigo_sgset = db.Column(db.String(15), nullable=True)
    setor_industrial = db.Column(db.Integer, nullable=True)
    numero_funcionarios = db.Column(db.Integer, nullable=True)
    beneficiario = db.Column(db.String(50), nullable=True)  # Enum: 'Sim','Não','Em Classificação'
    cfp_parceiro = db.Column(db.Integer, nullable=True)
    cfp_executor = db.Column(db.Integer, nullable=True)
    porte = db.Column(db.String(10), nullable=True)
    
    # Relacionamentos
    atendimentos = db.relationship("Atendimento", back_populates="empresa", lazy="dynamic")

# ==========================================
# OUTROS MODELOS (ajustados para estrutura real)
# ==========================================

class Consultor(db.Model):
    """Modelo para consultores"""
    __tablename__ = "consultores"
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=True, unique=True)
    
    # Relacionamentos
    atendimentos = db.relationship("Atendimento", back_populates="consultor", lazy="dynamic")


class Ficha(db.Model):
    """Modelo para fichas de atendimento"""
    __tablename__ = "fichas"
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    codigo = db.Column(db.String(20), unique=True, index=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    carga_horaria = db.Column(db.Numeric(5, 2), nullable=True)
    horas_me = db.Column(db.Numeric(5, 2), default=0.0, nullable=True)
    horas_epp = db.Column(db.Numeric(5, 2), default=0.0, nullable=True)
    descricao = db.Column(db.Text, nullable=True)
    
    # Relacionamentos
    atendimentos = db.relationship("Atendimento", back_populates="ficha", lazy="dynamic")


class Atendimento(db.Model):
    """Modelo para atendimentos"""
    __tablename__ = "atendimentos"
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    
    # Datas
    data_atendimento = db.Column(db.Date, nullable=False)
    data_inicio = db.Column(db.Date, nullable=True)
    termino_previsto = db.Column(db.Date, nullable=True)
    
    # Controle
    quantidade_horas = db.Column(db.Numeric(5, 2), nullable=True)
    status = db.Column(db.Enum(StatusEnum), default=StatusEnum.PENDENTE)
    
    # Números de controle
    numero_demanda = db.Column(db.String(50), nullable=True)
    numero_proposta = db.Column(db.String(50), nullable=True)
    numero_movimento = db.Column(db.String(50), nullable=True)
    
    # Chaves estrangeiras
    id_empresa = db.Column(db.Integer, db.ForeignKey("empresas.id"), nullable=False)
    id_ficha = db.Column(db.Integer, db.ForeignKey("fichas.id"), nullable=False)
    id_consultor = db.Column(db.Integer, db.ForeignKey("consultores.id"), nullable=True)
    
    # Relacionamentos
    empresa = db.relationship("Empresa", back_populates="atendimentos")
    ficha = db.relationship("Ficha", back_populates="atendimentos")
    consultor = db.relationship("Consultor", back_populates="atendimentos")


class Atividade(db.Model):
    """Modelo para atividades"""
    __tablename__ = "atividades"
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    atendimento_id = db.Column(db.Integer, db.ForeignKey("atendimentos.id"), nullable=False)
    data_atividade = db.Column(db.Date, nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    horas_gastas = db.Column(db.Numeric(5, 2), nullable=False)
    
    # Relacionamento
    atendimento = db.relationship("Atendimento", backref="atividades")


# ==========================================
# FUNÇÕES DE TESTE
# ==========================================

def testar_conexao():
    """Testa se os modelos estão mapeando corretamente"""
    print("🧪 TESTANDO MAPEAMENTO DOS MODELOS...")
    
    try:
        # Testa Empresa primeiro (o problema principal)
        from app.database import db
        
        with db.session.no_autoflush:
            # 1. Conta empresas
            count = db.session.query(Empresa).count()
            print(f"   ✅ Empresas no banco: {count}")
            
            if count > 0:
                # 2. Pega uma empresa de exemplo
                empresa = db.session.query(Empresa).first()
                print(f"   ✅ Exemplo: ID={empresa.id}, CNPJ={empresa.cnpj}, Razão Social={empresa.razao_social}")
                
                # 3. Mostra colunas extras
                print(f"   ✅ Colunas extras mapeadas: Codigo_sgset={empresa.Codigo_sgset}, porte={empresa.porte}")
            
            # 4. Testa outras tabelas
            modelos = [
                ("Consultor", Consultor),
                ("Ficha", Ficha),
                ("Atendimento", Atendimento),
                ("Atividade", Atividade)
            ]
            
            for nome, modelo in modelos:
                try:
                    count = db.session.query(modelo).count()
                    print(f"   ✅ {nome}: {count} registros")
                except Exception as e:
                    print(f"   ⚠️  {nome}: Erro - {str(e)[:80]}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erro geral: {e}")
        import traceback
        traceback.print_exc()
        return False


def verificar_estrutura_tabelas():
    """Verifica a estrutura de todas as tabelas"""
    from sqlalchemy import inspect
    
    inspector = inspect(db.engine)
    tabelas = inspector.get_table_names()
    
    print("\n🔍 ESTRUTURA DAS TABELAS NO BANCO:")
    for tabela in tabelas:
        print(f"\n📋 {tabela}:")
        for coluna in inspector.get_columns(tabela):
            print(f"    {coluna['name']:25} {coluna['type']}")
    
    return tabelas


# ==========================================
# INICIALIZAÇÃO PARA TESTES
# ==========================================

if __name__ == "__main__":
    from app import create_app
    
    print("🚀 TESTANDO MODELS.PY COM ESTRUTURA REAL DO BANCO")
    print("=" * 60)
    
    app = create_app()
    with app.app_context():
        # 1. Testar conexão
        sucesso = testar_conexao()
        
        if sucesso:
            print("\n✅ MODELS.PY CORRETO! O backend deve funcionar agora.")
            print("\n🔗 Teste os endpoints:")
            print("   - http://localhost:5000/api/empresas")
            print("   - http://localhost:5000/api/dashboard/stats")
        else:
            print("\n❌ Ainda há problemas no mapeamento.")
        
        # 2. Verificar estrutura (opcional)
        # verificar_estrutura_tabelas()