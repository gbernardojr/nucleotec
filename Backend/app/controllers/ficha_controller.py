"""
Controller para operações de fichas (Blueprint Flask)
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.models import Ficha, Atendimento
from sqlalchemy import exc
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para fichas
ficha_bp = Blueprint('ficha', __name__)

# ==========================================
# ROTAS CRUD PARA FICHAS
# ==========================================

@ficha_bp.route('/', methods=['GET'])
def get_fichas():
    """Retorna todas as fichas cadastradas"""
    try:
        fichas = db.session.query(Ficha).all()
        
        resultado = []
        for ficha in fichas:
            # Contar atendimentos desta ficha
            total_atendimentos = db.session.query(Atendimento)\
                .filter(Atendimento.id_ficha == ficha.id)\
                .count()
            
            # Determinar status baseado em uso
            status = "Em uso" if total_atendimentos > 0 else "Disponível"
            
            ficha_dict = {
                "id": ficha.id,
                "codigo": ficha.codigo,
                "nome": ficha.nome,
                "carga_horaria": float(ficha.carga_horaria) if ficha.carga_horaria else 0.0,
                "horas_me": float(ficha.horas_me) if hasattr(ficha, 'horas_me') and ficha.horas_me else 0.0,
                "horas_epp": float(ficha.horas_epp) if hasattr(ficha, 'horas_epp') and ficha.horas_epp else 0.0,
                "total_atendimentos": total_atendimentos,
                "status": status,
                "descricao": getattr(ficha, 'descricao', '')  # Campo opcional
            }
            resultado.append(ficha_dict)
        
        logger.info(f"Retornadas {len(fichas)} fichas")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar fichas: {e}")
        return jsonify({"error": "Erro interno ao buscar fichas"}), 500


@ficha_bp.route('/<int:ficha_id>', methods=['GET'])
def get_ficha(ficha_id):
    """Retorna uma ficha específica pelo ID"""
    try:
        ficha = db.session.query(Ficha)\
            .filter(Ficha.id == ficha_id)\
            .first()
        
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        # Contar atendimentos desta ficha
        total_atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.id_ficha == ficha.id)\
            .count()
        
        resposta = {
            "id": ficha.id,
            "codigo": ficha.codigo,
            "nome": ficha.nome,
            "carga_horaria": float(ficha.carga_horaria) if ficha.carga_horaria else 0.0,
            "horas_me": float(ficha.horas_me) if hasattr(ficha, 'horas_me') and ficha.horas_me else 0.0,
            "horas_epp": float(ficha.horas_epp) if hasattr(ficha, 'horas_epp') and ficha.horas_epp else 0.0,
            "total_atendimentos": total_atendimentos,
            "descricao": getattr(ficha, 'descricao', '')
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar ficha {ficha_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar ficha"}), 500


@ficha_bp.route('/', methods=['POST'])
def create_ficha():
    """Cria uma nova ficha"""
    try:
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['codigo', 'nome']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Campo obrigatório faltando: {field}"}), 400
        
        # Verificar se código já existe
        existing = db.session.query(Ficha)\
            .filter(Ficha.codigo == data['codigo'])\
            .first()
        
        if existing:
            return jsonify({"error": "Código de ficha já cadastrado"}), 400
        
        # Criar nova ficha
        nova_ficha = Ficha(
            codigo=data['codigo'],
            nome=data['nome'],
            carga_horaria=data.get('carga_horaria', 0.0),
            horas_me=data.get('horas_me', 0.0),
            horas_epp=data.get('horas_epp', 0.0),
            descricao=data.get('descricao', '')
        )
        
        # Salvar no banco
        db.session.add(nova_ficha)
        db.session.commit()
        db.session.refresh(nova_ficha)
        
        logger.info(f"Ficha criada: ID {nova_ficha.id}, Código {nova_ficha.codigo}")
        
        resposta = {
            "id": nova_ficha.id,
            "codigo": nova_ficha.codigo,
            "nome": nova_ficha.nome,
            "carga_horaria": float(nova_ficha.carga_horaria) if nova_ficha.carga_horaria else 0.0,
            "message": "Ficha criada com sucesso"
        }
        
        return jsonify(resposta), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar ficha: {e}")
        return jsonify({"error": f"Erro interno ao criar ficha: {str(e)}"}), 500


@ficha_bp.route('/<int:ficha_id>', methods=['PUT'])
def update_ficha(ficha_id):
    """Atualiza uma ficha existente"""
    try:
        # Buscar ficha
        ficha = db.session.query(Ficha)\
            .filter(Ficha.id == ficha_id)\
            .first()
        
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        # Obter dados do request
        data = request.get_json()
        
        # Verificar se novo código já existe (para outra ficha)
        if 'codigo' in data and data['codigo'] != ficha.codigo:
            existing = db.session.query(Ficha)\
                .filter(
                    Ficha.codigo == data['codigo'],
                    Ficha.id != ficha_id
                )\
                .first()
            if existing:
                return jsonify({"error": "Código já está em uso por outra ficha"}), 400
        
        # Atualizar campos se fornecidos
        campos_permitidos = ['codigo', 'nome', 'carga_horaria', 'horas_me', 'horas_epp', 'descricao']
        for campo in campos_permitidos:
            if campo in data:
                setattr(ficha, campo, data[campo])
        
        # Salvar alterações
        db.session.commit()
        db.session.refresh(ficha)
        
        logger.info(f"Ficha atualizada: ID {ficha.id}")
        
        resposta = {
            "id": ficha.id,
            "codigo": ficha.codigo,
            "nome": ficha.nome,
            "carga_horaria": float(ficha.carga_horaria) if ficha.carga_horaria else 0.0,
            "message": "Ficha atualizada com sucesso"
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar ficha {ficha_id}: {e}")
        return jsonify({"error": f"Erro interno ao atualizar ficha: {str(e)}"}), 500


@ficha_bp.route('/<int:ficha_id>', methods=['DELETE'])
def delete_ficha(ficha_id):
    """Exclui uma ficha"""
    try:
        # Buscar ficha
        ficha = db.session.query(Ficha)\
            .filter(Ficha.id == ficha_id)\
            .first()
        
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        # Verificar se existem atendimentos vinculados
        atendimentos_count = db.session.query(Atendimento)\
            .filter(Atendimento.id_ficha == ficha_id)\
            .count()
        
        if atendimentos_count > 0:
            return jsonify({
                "error": f"Não é possível excluir a ficha. Existem {atendimentos_count} atendimentos vinculados."
            }), 400
        
        # Excluir ficha
        db.session.delete(ficha)
        db.session.commit()
        
        logger.info(f"Ficha excluída: ID {ficha_id}")
        
        return jsonify({"message": "Ficha excluída com sucesso"}), 200
        
    except exc.IntegrityError as e:
        db.session.rollback()
        logger.error(f"Erro de integridade ao excluir ficha {ficha_id}: {e}")
        return jsonify({"error": "Erro de integridade do banco de dados"}), 500
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir ficha {ficha_id}: {e}")
        return jsonify({"error": f"Erro interno ao excluir ficha: {str(e)}"}), 500


@ficha_bp.route('/codigo/<string:codigo>', methods=['GET'])
def get_ficha_por_codigo(codigo):
    """Busca uma ficha pelo código"""
    try:
        ficha = db.session.query(Ficha)\
            .filter(Ficha.codigo == codigo)\
            .first()
        
        if not ficha:
            return jsonify({"error": "Ficha não encontrada"}), 404
        
        resposta = {
            "id": ficha.id,
            "codigo": ficha.codigo,
            "nome": ficha.nome,
            "carga_horaria": float(ficha.carga_horaria) if ficha.carga_horaria else 0.0
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar ficha pelo código {codigo}: {e}")
        return jsonify({"error": "Erro interno ao buscar ficha"}), 500


@ficha_bp.route('/stats', methods=['GET'])
def get_ficha_stats():
    """Retorna estatísticas das fichas"""
    try:
        total_fichas = db.session.query(Ficha).count()
        
        # Fichas com atendimentos
        fichas_com_atendimentos = db.session.query(Ficha)\
            .join(Atendimento, Ficha.id == Atendimento.id_ficha)\
            .distinct()\
            .count()
        
        # Fichas mais utilizadas
        from sqlalchemy import func
        subquery = db.session.query(
            Atendimento.id_ficha,
            func.count(Atendimento.id).label('total')
        )\
        .group_by(Atendimento.id_ficha)\
        .subquery()
        
        fichas_mais_utilizadas = db.session.query(
            Ficha.codigo,
            Ficha.nome,
            func.coalesce(subquery.c.total, 0).label('total_atendimentos')
        )\
        .outerjoin(subquery, Ficha.id == subquery.c.id_ficha)\
        .order_by(func.desc('total_atendimentos'))\
        .limit(5)\
        .all()
        
        top_list = [
            {
                "codigo": codigo,
                "nome": nome,
                "total_atendimentos": total
            }
            for codigo, nome, total in fichas_mais_utilizadas
        ]
        
        resposta = {
            "total_fichas": total_fichas,
            "fichas_com_atendimentos": fichas_com_atendimentos,
            "fichas_sem_atendimentos": total_fichas - fichas_com_atendimentos,
            "fichas_mais_utilizadas": top_list
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas de fichas: {e}")
        return jsonify({"error": "Erro interno ao buscar estatísticas"}), 500