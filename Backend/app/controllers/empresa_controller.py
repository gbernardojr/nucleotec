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
    """Retorna todas as empresas"""
    try:
        # Consulta todas as empresas
        empresas = db.session.query(Empresa).all()
        
        # Transforma em formato para o frontend
        resultado = []
        for emp in empresas:
            empresa_dict = {
                "id": emp.id,
                "name": emp.nome_fantasia or emp.razao_social,
                "industry": "Saúde",  # Valor padrão
                "contact": emp.responsavel_nome or "",
                "status": emp.status or "Ativo",
                "projects": len(emp.atendimentos) if emp.atendimentos else 0,
                "cnpj": emp.cnpj,
                "cidade": f"{emp.cidade}/{emp.estado}" if emp.cidade and emp.estado else emp.cidade,
                
                # Dados completos para edição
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
                "indicacao_consultor": emp.indicacao_consultor
            }
            resultado.append(empresa_dict)
        
        logger.info(f"Retornadas {len(empresas)} empresas")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar empresas: {e}")
        return jsonify({"error": "Erro interno ao buscar empresas"}), 500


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