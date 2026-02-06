"""
Controller para operações de atendimentos (Blueprint Flask)
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.models import Atendimento, Empresa, Ficha, Consultor, StatusEnum
from app.schemas.schemas import AtendimentoCreateSchema, AtendimentoSchema
from datetime import datetime, date
import logging
from sqlalchemy import exc

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para atendimentos
atendimento_bp = Blueprint('atendimento', __name__)

# ==========================================
# ROTAS CRUD PARA ATENDIMENTOS
# ==========================================

@atendimento_bp.route('/', methods=['GET'])
def get_atendimentos():
    """Retorna todos os atendimentos"""
    try:
        # Consulta todos os atendimentos com joins
        atendimentos = db.session.query(Atendimento)\
            .join(Empresa, Atendimento.id_empresa == Empresa.id)\
            .join(Ficha, Atendimento.id_ficha == Ficha.id)\
            .outerjoin(Consultor, Atendimento.id_consultor == Consultor.id)\
            .all()
        
        resultado = []
        for atend in atendimentos:
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "status": atend.status.value if atend.status else None,
                
                # Informações da empresa
                "empresa_id": atend.id_empresa,
                "empresa_nome": atend.empresa.razao_social if atend.empresa else None,
                "empresa_cnpj": atend.empresa.cnpj if atend.empresa else None,
                
                # Informações da ficha
                "ficha_id": atend.id_ficha,
                "ficha_codigo": atend.ficha.codigo if atend.ficha else None,
                "ficha_nome": atend.ficha.nome if atend.ficha else None,
                
                # Informações do consultor (opcional)
                "consultor_id": atend.id_consultor,
                "consultor_nome": atend.consultor.nome if atend.consultor else None,
                "consultor_email": atend.consultor.email if atend.consultor else None,
                
                # Data de criação/atualização
                "criado_em": datetime.now().isoformat(),
                "atualizado_em": datetime.now().isoformat()
            }
            resultado.append(atend_dict)
        
        logger.info(f"Retornados {len(atendimentos)} atendimentos")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimentos: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimentos"}), 500


@atendimento_bp.route('/<int:atendimento_id>', methods=['GET'])
def get_atendimento(atendimento_id):
    """Retorna um atendimento específico pelo ID"""
    try:
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == atendimento_id)\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Usar o schema Pydantic
        atendimento_schema = AtendimentoSchema().dump(atendimento)
        return jsonify(atendimento_schema), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimento {atendimento_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimento"}), 500


@atendimento_bp.route('/', methods=['POST'])
def create_atendimento():
    """Cria um novo atendimento"""
    try:
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados com Pydantic
        atendimento_create = AtendimentoCreateSchema().load(data)
        
        # Verificar se empresa existe
        empresa = db.session.query(Empresa)\
            .filter(Empresa.id == atendimento_create['empresa_id'])\
            .first()
        if not empresa:
            return jsonify({"error": "Empresa não encontrada"}), 404
        
        # Verificar se ficha existe
        ficha = db.session.query(Ficha)\
            .filter(Ficha.id == atendimento_create['ficha_id'])\
            .first()
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        # Verificar se consultor existe (se fornecido)
        consultor = None
        if atendimento_create.get('consultor_id'):
            consultor = db.session.query(Consultor)\
                .filter(Consultor.id == atendimento_create['consultor_id'])\
                .first()
            if not consultor:
                return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Verificar status
        try:
            status_enum = StatusEnum(atendimento_create['status'])
        except ValueError:
            return jsonify({"error": f"Status inválido. Valores permitidos: {[e.value for e in StatusEnum]}"}), 400
        
        # Criar novo atendimento
        novo_atendimento = Atendimento(
            data_atendimento=atendimento_create.get('data_atendimento', date.today()),
            status=status_enum,
            id_empresa=atendimento_create['empresa_id'],
            id_ficha=atendimento_create['ficha_id'],
            id_consultor=atendimento_create.get('consultor_id')
        )
        
        # Salvar no banco
        db.session.add(novo_atendimento)
        db.session.commit()
        db.session.refresh(novo_atendimento)
        
        logger.info(f"Atendimento criado: ID {novo_atendimento.id}")
        
        # Retornar atendimento criado
        atendimento_schema = AtendimentoSchema().dump(novo_atendimento)
        return jsonify(atendimento_schema), 201
        
    except exc.IntegrityError as e:
        db.session.rollback()
        logger.error(f"Erro de integridade ao criar atendimento: {e}")
        return jsonify({"error": "Erro de integridade do banco de dados"}), 500
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar atendimento: {e}")
        return jsonify({"error": f"Erro interno ao criar atendimento: {str(e)}"}), 500


@atendimento_bp.route('/<int:atendimento_id>', methods=['PUT'])
def update_atendimento(atendimento_id):
    """Atualiza um atendimento existente"""
    try:
        # Buscar atendimento
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == atendimento_id)\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados com Pydantic
        atendimento_update = AtendimentoCreateSchema().load(data, partial=True)
        
        # Verificar referências (se fornecidas)
        if 'empresa_id' in atendimento_update:
            empresa = db.session.query(Empresa)\
                .filter(Empresa.id == atendimento_update['empresa_id'])\
                .first()
            if not empresa:
                return jsonify({"error": "Empresa não encontrada"}), 404
        
        if 'ficha_id' in atendimento_update:
            ficha = db.session.query(Ficha)\
                .filter(Ficha.id == atendimento_update['ficha_id'])\
                .first()
            if not ficha:
                return jsonify({"error": "Ficha não encontrada"}), 404
        
        if 'consultor_id' in atendimento_update and atendimento_update['consultor_id']:
            consultor = db.session.query(Consultor)\
                .filter(Consultor.id == atendimento_update['consultor_id'])\
                .first()
            if not consultor:
                return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Atualizar campos
        for key, value in atendimento_update.items():
            if hasattr(atendimento, key):
                # Converter string status para Enum
                if key == 'status':
                    try:
                        value = StatusEnum(value)
                    except ValueError:
                        return jsonify({"error": f"Status inválido: {value}"}), 400
                
                setattr(atendimento, key, value)
        
        # Salvar alterações
        db.session.commit()
        db.session.refresh(atendimento)
        
        logger.info(f"Atendimento atualizado: ID {atendimento.id}")
        
        # Retornar atendimento atualizado
        atendimento_schema = AtendimentoSchema().dump(atendimento)
        return jsonify(atendimento_schema), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar atendimento {atendimento_id}: {e}")
        return jsonify({"error": f"Erro interno ao atualizar atendimento: {str(e)}"}), 500


@atendimento_bp.route('/<int:atendimento_id>', methods=['DELETE'])
def delete_atendimento(atendimento_id):
    """Exclui um atendimento"""
    try:
        # Buscar atendimento
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == atendimento_id)\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Excluir atendimento
        db.session.delete(atendimento)
        db.session.commit()
        
        logger.info(f"Atendimento excluído: ID {atendimento_id}")
        
        return jsonify({"message": "Atendimento excluído com sucesso"}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir atendimento {atendimento_id}: {e}")
        return jsonify({"error": f"Erro interno ao excluir atendimento: {str(e)}"}), 500


@atendimento_bp.route('/empresa/<int:empresa_id>', methods=['GET'])
def get_atendimentos_por_empresa(empresa_id):
    """Retorna todos os atendimentos de uma empresa"""
    try:
        # Verificar se empresa existe
        empresa = db.session.query(Empresa)\
            .filter(Empresa.id == empresa_id)\
            .first()
        
        if not empresa:
            return jsonify({"error": "Empresa não encontrada"}), 404
        
        # Buscar atendimentos da empresa
        atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.id_empresa == empresa_id)\
            .join(Ficha, Atendimento.id_ficha == Ficha.id)\
            .outerjoin(Consultor, Atendimento.id_consultor == Consultor.id)\
            .all()
        
        resultado = []
        for atend in atendimentos:
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "status": atend.status.value if atend.status else None,
                "ficha_codigo": atend.ficha.codigo if atend.ficha else None,
                "ficha_nome": atend.ficha.nome if atend.ficha else None,
                "consultor_nome": atend.consultor.nome if atend.consultor else "Não atribuído",
                "carga_horaria": float(atend.ficha.carga_horaria) if atend.ficha and atend.ficha.carga_horaria else 0
            }
            resultado.append(atend_dict)
        
        logger.info(f"Retornados {len(atendimentos)} atendimentos para empresa {empresa_id}")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimentos da empresa {empresa_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimentos da empresa"}), 500


@atendimento_bp.route('/ficha/<int:ficha_id>', methods=['GET'])
def get_atendimentos_por_ficha(ficha_id):
    """Retorna todos os atendimentos de uma ficha"""
    try:
        # Verificar se ficha existe
        ficha = db.session.query(Ficha)\
            .filter(Ficha.id == ficha_id)\
            .first()
        
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        # Buscar atendimentos da ficha
        atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.id_ficha == ficha_id)\
            .join(Empresa, Atendimento.id_empresa == Empresa.id)\
            .outerjoin(Consultor, Atendimento.id_consultor == Consultor.id)\
            .all()
        
        resultado = []
        for atend in atendimentos:
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "status": atend.status.value if atend.status else None,
                "empresa_nome": atend.empresa.razao_social if atend.empresa else None,
                "empresa_cnpj": atend.empresa.cnpj if atend.empresa else None,
                "consultor_nome": atend.consultor.nome if atend.consultor else "Não atribuído"
            }
            resultado.append(atend_dict)
        
        logger.info(f"Retornados {len(atendimentos)} atendimentos para ficha {ficha_id}")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimentos da ficha {ficha_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimentos da ficha"}), 500


@atendimento_bp.route('/status/<string:status>', methods=['GET'])
def get_atendimentos_por_status(status):
    """Retorna todos os atendimentos por status"""
    try:
        # Validar status
        try:
            status_enum = StatusEnum(status)
        except ValueError:
            return jsonify({
                "error": f"Status inválido. Valores permitidos: {[e.value for e in StatusEnum]}"
            }), 400
        
        # Buscar atendimentos por status
        atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.status == status_enum)\
            .join(Empresa, Atendimento.id_empresa == Empresa.id)\
            .join(Ficha, Atendimento.id_ficha == Ficha.id)\
            .outerjoin(Consultor, Atendimento.id_consultor == Consultor.id)\
            .all()
        
        resultado = []
        for atend in atendimentos:
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "empresa_nome": atend.empresa.razao_social if atend.empresa else None,
                "ficha_nome": atend.ficha.nome if atend.ficha else None,
                "consultor_nome": atend.consultor.nome if atend.consultor else "Não atribuído"
            }
            resultado.append(atend_dict)
        
        logger.info(f"Retornados {len(atendimentos)} atendimentos com status {status}")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimentos com status {status}: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimentos por status"}), 500


@atendimento_bp.route('/dashboard/stats', methods=['GET'])
def get_atendimento_stats():
    """Retorna estatísticas dos atendimentos para dashboard"""
    try:
        total = db.session.query(Atendimento).count()
        executados = db.session.query(Atendimento)\
            .filter(Atendimento.status == StatusEnum.EXECUTADO)\
            .count()
        pendentes = db.session.query(Atendimento)\
            .filter(Atendimento.status == StatusEnum.PENDENTE)\
            .count()
        rejeitados = db.session.query(Atendimento)\
            .filter(Atendimento.status == StatusEnum.REJEITADO)\
            .count()
        
        # Últimos 7 dias
        sete_dias_atras = date.today()  # Ajustar para 7 dias atrás
        recentes = db.session.query(Atendimento)\
            .filter(Atendimento.data_atendimento >= sete_dias_atras)\
            .count()
        
        return jsonify({
            "total": total,
            "executados": executados,
            "pendentes": pendentes,
            "rejeitados": rejeitados,
            "recentes_7_dias": recentes,
            "taxa_conclusao": (executados / total * 100) if total > 0 else 0
        }), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas de atendimentos: {e}")
        return jsonify({"error": "Erro interno ao buscar estatísticas"}), 500