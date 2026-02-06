"""
Controller para operações de empresas (Blueprint Flask)
"""
from flask import Blueprint, request, jsonify
from app.database import db  # Importa a sessão do Flask-SQLAlchemy
from app.models.models import Empresa
from app.schemas.schemas import EmpresaCreateSchema, EmpresaSchema
from datetime import date
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para empresas
empresa_bp = Blueprint('empresa', __name__)

# ==========================================
# ROTAS CRUD PARA EMPRESAS
# ==========================================


@empresa_bp.route('/', methods=['GET'])
def get_empresas():
    """Retorna todas as empresas no FORMATO EXATO que o frontend espera"""
    try:
        # Consulta todas as empresas
        empresas = db.session.query(Empresa).order_by(Empresa.id).all()
        
        resultado = []
        for emp in empresas:
            # 1. Formatar cidade/estado (campos podem ser nulos)
            cidade_formatada = ""
            if emp.cidade and emp.estado:
                cidade_formatada = f"{emp.cidade}/{emp.estado}"
            elif emp.cidade:
                cidade_formatada = emp.cidade
            elif emp.estado:
                cidade_formatada = emp.estado
            
            # 2. Contar atendimentos da empresa (para o campo 'projects')
#            total_atendimentos = db.session.query(Atendimento)\
#                .filter(Atendimento.id_empresa == emp.id)\
#                .count()

            total_atendimentos = 0
            
            # 3. FORMATO EXATO QUE O FRONTEND ESPERA (Companies.jsx)
            empresa_dict = {
                # Campos OBRIGATÓRIOS para a tabela do frontend
                "id": emp.id,
                "name": emp.nome_fantasia or emp.razao_social or f"Empresa {emp.id}",
                "industry": "Saúde",  # Campo fixo no frontend
                "contact": emp.responsavel_nome or emp.email or "Não informado",
                "status": emp.status or "Ativo",
                "projects": total_atendimentos,  # Número real de atendimentos
                "cnpj": emp.cnpj or "Não informado",
                "cidade": cidade_formatada,
                
                # Campos completos para edição (EmpresaForm.jsx)
                "razao_social": emp.razao_social,
                "nome_fantasia": emp.nome_fantasia,
                "cnes": emp.cnes,
                "endereco": emp.endereco,
                "bairro": emp.bairro,
                "estado": emp.estado,
                "cep": emp.cep,
                "email": emp.email,
                "telefone": emp.telefone,
                "responsavel_nome": emp.responsavel_nome,
                "responsavel_cpf": emp.responsavel_cpf,
                "responsavel_rg": emp.responsavel_rg,
                "responsavel_estado_civil": emp.responsavel_estado_civil,
                "responsavel_nascimento": emp.responsavel_nascimento.isoformat() if emp.responsavel_nascimento else None,
                "indicacao_consultor": emp.indicacao_consultor,
                
                # Novas colunas do banco
                "Codigo_sgset": emp.Codigo_sgset,
                "setor_industrial": emp.setor_industrial,
                "numero_funcionarios": emp.numero_funcionarios,
                "beneficiario": emp.beneficiario,
                "cfp_parceiro": emp.cfp_parceiro,
                "cfp_executor": emp.cfp_executor,
                "porte": emp.porte
            }
            resultado.append(empresa_dict)
        
        logger.info(f"✅ Retornando {len(empresas)} empresas no formato correto")
        
        # DEBUG: Mostrar primeira empresa
        if resultado:
            primeira = resultado[0]
            logger.debug(f"📤 Exemplo enviado ao frontend:")
            logger.debug(f"   ID: {primeira['id']}, Name: '{primeira['name']}'")
            logger.debug(f"   Contact: '{primeira['contact']}', Cidade: '{primeira['cidade']}'")
            logger.debug(f"   Status: '{primeira['status']}', Projects: {primeira['projects']}")
        
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"❌ Erro ao buscar empresas: {e}", exc_info=True)
        return jsonify({
            "error": "Erro interno ao buscar empresas",
            "details": str(e)
        }), 500



@empresa_bp.route('/<int:empresa_id>', methods=['GET'])
def get_empresa(empresa_id):
    """Retorna uma empresa específica pelo ID"""
    try:
        empresa = db.session.query(Empresa).filter(Empresa.id == empresa_id).first()
        
        if not empresa:
            return jsonify({"error": "Empresa não encontrada"}), 404
        
        # Usar o schema Pydantic para validação e serialização
        empresa_schema = EmpresaSchema().dump(empresa)
        return jsonify(empresa_schema), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar empresa {empresa_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar empresa"}), 500


@empresa_bp.route('/', methods=['POST'])
def create_empresa():
    """Cria uma nova empresa"""
    try:
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados com Pydantic
        empresa_create = EmpresaCreateSchema().load(data)
        
        # Verificar se CNPJ já existe
        existing = db.session.query(Empresa).filter(
            Empresa.cnpj == empresa_create['cnpj']
        ).first()
        
        if existing:
            return jsonify({"error": "CNPJ já cadastrado"}), 400
        
        # Criar nova empresa
        nova_empresa = Empresa(
            cnpj=empresa_create['cnpj'],
            razao_social=empresa_create['razao_social'],
            nome_fantasia=empresa_create.get('nome_fantasia'),
            cnes=empresa_create.get('cnes'),
            endereco=empresa_create.get('endereco'),
            bairro=empresa_create.get('bairro'),
            cidade=empresa_create.get('cidade'),
            estado=empresa_create.get('estado'),
            cep=empresa_create.get('cep'),
            email=empresa_create.get('email'),
            telefone=empresa_create.get('telefone'),
            responsavel_nome=empresa_create.get('responsavel_nome', ''),
            responsavel_cpf=empresa_create.get('responsavel_cpf'),
            responsavel_rg=empresa_create.get('responsavel_rg'),
            responsavel_estado_civil=empresa_create.get('responsavel_estado_civil'),
            responsavel_nascimento=empresa_create.get('responsavel_nascimento'),
            indicacao_consultor=empresa_create.get('indicacao_consultor'),
            status="Ativo"
        )
        
        # Salvar no banco
        db.session.add(nova_empresa)
        db.session.commit()
        db.session.refresh(nova_empresa)
        
        logger.info(f"Empresa criada: ID {nova_empresa.id}, CNPJ {nova_empresa.cnpj}")
        
        # Retornar empresa criada
        empresa_schema = EmpresaSchema().dump(nova_empresa)
        return jsonify(empresa_schema), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar empresa: {e}")
        return jsonify({"error": f"Erro interno ao criar empresa: {str(e)}"}), 500


@empresa_bp.route('/<int:empresa_id>', methods=['PUT'])
def update_empresa(empresa_id):
    """Atualiza uma empresa existente"""
    try:
        # Buscar empresa
        empresa = db.session.query(Empresa).filter(Empresa.id == empresa_id).first()
        
        if not empresa:
            return jsonify({"error": "Empresa não encontrada"}), 404
        
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados com Pydantic
        empresa_update = EmpresaCreateSchema().load(data, partial=True)
        
        # Atualizar campos
        for key, value in empresa_update.items():
            if hasattr(empresa, key) and value is not None:
                setattr(empresa, key, value)
        
        # Salvar alterações
        db.session.commit()
        db.session.refresh(empresa)
        
        logger.info(f"Empresa atualizada: ID {empresa.id}")
        
        # Retornar empresa atualizada
        empresa_schema = EmpresaSchema().dump(empresa)
        return jsonify(empresa_schema), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar empresa {empresa_id}: {e}")
        return jsonify({"error": f"Erro interno ao atualizar empresa: {str(e)}"}), 500


@empresa_bp.route('/<int:empresa_id>', methods=['DELETE'])
def delete_empresa(empresa_id):
    """Exclui uma empresa"""
    try:
        # Buscar empresa
        empresa = db.session.query(Empresa).filter(Empresa.id == empresa_id).first()
        
        if not empresa:
            return jsonify({"error": "Empresa não encontrada"}), 404
        
        # Verificar se existem atendimentos vinculados
        if empresa.atendimentos and len(empresa.atendimentos) > 0:
            return jsonify({
                "error": "Não é possível excluir a empresa pois existem atendimentos vinculados"
            }), 400
        
        # Excluir empresa
        db.session.delete(empresa)
        db.session.commit()
        
        logger.info(f"Empresa excluída: ID {empresa_id}")
        
        return jsonify({"message": "Empresa excluída com sucesso"}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir empresa {empresa_id}: {e}")
        return jsonify({"error": f"Erro interno ao excluir empresa: {str(e)}"}), 500


@empresa_bp.route('/stats', methods=['GET'])
def get_empresa_stats():
    """Retorna estatísticas das empresas"""
    try:
        total = db.session.query(Empresa).count()
        ativas = db.session.query(Empresa).filter(Empresa.status == "Ativo").count()
        inativas = db.session.query(Empresa).filter(Empresa.status == "Inativo").count()
        
        return jsonify({
            "total": total,
            "ativas": ativas,
            "inativas": inativas
        }), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas: {e}")
        return jsonify({"error": "Erro interno ao buscar estatísticas"}), 500