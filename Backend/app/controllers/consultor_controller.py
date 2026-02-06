"""
Controller para operações de consultores (Blueprint Flask)
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.models import Consultor, Atendimento
from sqlalchemy import func, desc
from datetime import datetime
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para consultores
consultor_bp = Blueprint('consultor', __name__)

# ==========================================
# ROTAS CRUD PARA CONSULTORES
# ==========================================

@consultor_bp.route('/', methods=['GET'])
def get_consultores():
    """Retorna todos os consultores"""
    try:
        # Consulta todos os consultores
        consultores = db.session.query(Consultor).all()
        
        resultado = []
        for cons in consultores:
            # Contar atendimentos do consultor
            total_atendimentos = db.session.query(Atendimento)\
                .filter(Atendimento.id_consultor == cons.id)\
                .count()
            
            # Contar atendimentos executados
            atendimentos_executados = db.session.query(Atendimento)\
                .filter(
                    Atendimento.id_consultor == cons.id,
                    Atendimento.status == 'EXECUTADO'
                )\
                .count()
            
            consultor_dict = {
                "id": cons.id,
                "nome": cons.nome,
                "email": cons.email,
                "total_atendimentos": total_atendimentos,
                "atendimentos_executados": atendimentos_executados,
                "taxa_conclusao": (atendimentos_executados / total_atendimentos * 100) if total_atendimentos > 0 else 0
            }
            resultado.append(consultor_dict)
        
        logger.info(f"Retornados {len(consultores)} consultores")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar consultores: {e}")
        return jsonify({"error": "Erro interno ao buscar consultores"}), 500


@consultor_bp.route('/<int:consultor_id>', methods=['GET'])
def get_consultor(consultor_id):
    """Retorna um consultor específico pelo ID"""
    try:
        consultor = db.session.query(Consultor)\
            .filter(Consultor.id == consultor_id)\
            .first()
        
        if not consultor:
            return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Buscar atendimentos do consultor
        atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.id_consultor == consultor_id)\
            .all()
        
        atendimentos_list = []
        for atend in atendimentos:
            # Verificar se status tem valor 'value' (para Enum) ou é string direta
            status_value = None
            if hasattr(atend.status, 'value'):
                status_value = atend.status.value
            else:
                status_value = str(atend.status)
            
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "status": status_value,
                "empresa_id": atend.id_empresa,
                "ficha_id": atend.id_ficha
            }
            atendimentos_list.append(atend_dict)
        
        resposta = {
            "id": consultor.id,
            "nome": consultor.nome,
            "email": consultor.email,
            "total_atendimentos": len(atendimentos),
            "atendimentos": atendimentos_list
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar consultor {consultor_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar consultor"}), 500


@consultor_bp.route('/', methods=['POST'])
def create_consultor():
    """Cria um novo consultor"""
    try:
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados obrigatórios
        if not data.get('nome'):
            return jsonify({"error": "Nome é obrigatório"}), 400
        
        # Verificar se email já existe (se fornecido)
        if data.get('email'):
            existing = db.session.query(Consultor)\
                .filter(Consultor.email == data['email'])\
                .first()
            if existing:
                return jsonify({"error": "Email já cadastrado"}), 400
        
        # Criar novo consultor
        novo_consultor = Consultor(
            nome=data['nome'],
            email=data.get('email')
        )
        
        # Salvar no banco
        db.session.add(novo_consultor)
        db.session.commit()
        db.session.refresh(novo_consultor)
        
        logger.info(f"Consultor criado: ID {novo_consultor.id}, Nome {novo_consultor.nome}")
        
        resposta = {
            "id": novo_consultor.id,
            "nome": novo_consultor.nome,
            "email": novo_consultor.email,
            "message": "Consultor criado com sucesso"
        }
        
        return jsonify(resposta), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar consultor: {e}")
        return jsonify({"error": f"Erro interno ao criar consultor: {str(e)}"}), 500


@consultor_bp.route('/<int:consultor_id>', methods=['PUT'])
def update_consultor(consultor_id):
    """Atualiza um consultor existente"""
    try:
        # Buscar consultor
        consultor = db.session.query(Consultor)\
            .filter(Consultor.id == consultor_id)\
            .first()
        
        if not consultor:
            return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Obter dados do request
        data = request.get_json()
        
        # Atualizar campos se fornecidos
        if 'nome' in data:
            consultor.nome = data['nome']
        
        if 'email' in data and data['email']:
            # Verificar se novo email já existe (para outro consultor)
            existing = db.session.query(Consultor)\
                .filter(
                    Consultor.email == data['email'],
                    Consultor.id != consultor_id
                )\
                .first()
            if existing:
                return jsonify({"error": "Email já está em uso por outro consultor"}), 400
            consultor.email = data['email']
        
        # Salvar alterações
        db.session.commit()
        db.session.refresh(consultor)
        
        logger.info(f"Consultor atualizado: ID {consultor.id}")
        
        resposta = {
            "id": consultor.id,
            "nome": consultor.nome,
            "email": consultor.email,
            "message": "Consultor atualizado com sucesso"
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar consultor {consultor_id}: {e}")
        return jsonify({"error": f"Erro interno ao atualizar consultor: {str(e)}"}), 500


@consultor_bp.route('/<int:consultor_id>', methods=['DELETE'])
def delete_consultor(consultor_id):
    """Exclui um consultor"""
    try:
        # Buscar consultor
        consultor = db.session.query(Consultor)\
            .filter(Consultor.id == consultor_id)\
            .first()
        
        if not consultor:
            return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Verificar se existem atendimentos vinculados
        atendimentos_count = db.session.query(Atendimento)\
            .filter(Atendimento.id_consultor == consultor_id)\
            .count()
        
        if atendimentos_count > 0:
            return jsonify({
                "error": f"Não é possível excluir o consultor. Existem {atendimentos_count} atendimentos vinculados."
            }), 400
        
        # Excluir consultor
        db.session.delete(consultor)
        db.session.commit()
        
        logger.info(f"Consultor excluído: ID {consultor_id}")
        
        return jsonify({"message": "Consultor excluído com sucesso"}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir consultor {consultor_id}: {e}")
        return jsonify({"error": f"Erro interno ao excluir consultor: {str(e)}"}), 500


@consultor_bp.route('/stats', methods=['GET'])
def get_consultor_stats():
    """Retorna estatísticas dos consultores"""
    try:
        total_consultores = db.session.query(Consultor).count()
        
        # Consultores com atendimentos
        consultores_com_atendimentos = db.session.query(Consultor)\
            .join(Atendimento, Consultor.id == Atendimento.id_consultor)\
            .distinct()\
            .count()
        
        # Top consultores por atendimentos
        subquery = db.session.query(
            Atendimento.id_consultor,
            func.count(Atendimento.id).label('total')
        )\
        .group_by(Atendimento.id_consultor)\
        .subquery()
        
        top_consultores = db.session.query(
            Consultor.nome,
            func.coalesce(subquery.c.total, 0).label('total_atendimentos')
        )\
        .outerjoin(subquery, Consultor.id == subquery.c.id_consultor)\
        .order_by(desc('total_atendimentos'))\
        .limit(5)\
        .all()
        
        top_list = [{"nome": nome, "total_atendimentos": total} for nome, total in top_consultores]
        
        resposta = {
            "total_consultores": total_consultores,
            "consultores_com_atendimentos": consultores_com_atendimentos,
            "consultores_sem_atendimentos": total_consultores - consultores_com_atendimentos,
            "top_consultores": top_list
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas de consultores: {e}")
        return jsonify({"error": "Erro interno ao buscar estatísticas"}), 500


@consultor_bp.route('/<int:consultor_id>/atendimentos', methods=['GET'])
def get_consultor_atendimentos(consultor_id):
    """Retorna todos os atendimentos de um consultor"""
    try:
        # Verificar se consultor existe
        consultor = db.session.query(Consultor)\
            .filter(Consultor.id == consultor_id)\
            .first()
        
        if not consultor:
            return jsonify({"error": "Consultor não encontrado"}), 404
        
        # Buscar atendimentos do consultor com joins
        atendimentos = db.session.query(Atendimento)\
            .filter(Atendimento.id_consultor == consultor_id)\
            .all()
        
        resultado = []
        for atend in atendimentos:
            # Verificar se status tem valor 'value' (para Enum) ou é string direta
            status_value = None
            if hasattr(atend.status, 'value'):
                status_value = atend.status.value
            else:
                status_value = str(atend.status)
            
            atend_dict = {
                "id": atend.id,
                "data_atendimento": atend.data_atendimento.isoformat() if atend.data_atendimento else None,
                "status": status_value,
                "empresa_id": atend.id_empresa,
                "ficha_id": atend.id_ficha
            }
            resultado.append(atend_dict)
        
        resposta = {
            "consultor_id": consultor_id,
            "consultor_nome": consultor.nome,
            "total_atendimentos": len(atendimentos),
            "atendimentos": resultado
        }
        
        logger.info(f"Retornados {len(atendimentos)} atendimentos para consultor {consultor_id}")
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atendimentos do consultor {consultor_id}: {e}")
        return jsonify({"error": "Erro interno ao buscar atendimentos do consultor"}), 500


@consultor_bp.route('/search', methods=['GET'])
def search_consultores():
    """Busca consultores por nome ou email"""
    try:
        query = request.args.get('q', '').strip()
        
        if not query or len(query) < 2:
            return jsonify([]), 200
        
        # Buscar consultores que correspondam à consulta
        consultores = db.session.query(Consultor)\
            .filter(
                db.or_(
                    Consultor.nome.ilike(f'%{query}%'),
                    Consultor.email.ilike(f'%{query}%')
                )
            )\
            .limit(10)\
            .all()
        
        resultado = []
        for cons in consultores:
            # Contar atendimentos
            total_atendimentos = db.session.query(Atendimento)\
                .filter(Atendimento.id_consultor == cons.id)\
                .count()
            
            consultor_dict = {
                "id": cons.id,
                "nome": cons.nome,
                "email": cons.email,
                "total_atendimentos": total_atendimentos
            }
            resultado.append(consultor_dict)
        
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro na busca de consultores: {e}")
        return jsonify({"error": "Erro interno na busca"}), 500


@consultor_bp.route('/ativos', methods=['GET'])
def get_consultores_ativos():
    """Retorna consultores que tiveram atendimentos recentes (últimos 30 dias)"""
    try:
        from datetime import timedelta
        
        data_limite = datetime.now().date() - timedelta(days=30)
        
        # Consultores com atendimentos nos últimos 30 dias
        consultores_ativos = db.session.query(Consultor)\
            .join(Atendimento, Consultor.id == Atendimento.id_consultor)\
            .filter(Atendimento.data_atendimento >= data_limite)\
            .distinct()\
            .all()
        
        resultado = []
        for cons in consultores_ativos:
            # Contar atendimentos recentes
            atendimentos_recentes = db.session.query(Atendimento)\
                .filter(
                    Atendimento.id_consultor == cons.id,
                    Atendimento.data_atendimento >= data_limite
                )\
                .count()
            
            consultor_dict = {
                "id": cons.id,
                "nome": cons.nome,
                "email": cons.email,
                "atendimentos_recentes": atendimentos_recentes
            }
            resultado.append(consultor_dict)
        
        logger.info(f"Encontrados {len(consultores_ativos)} consultores ativos")
        return jsonify(resultado), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar consultores ativos: {e}")
        return jsonify({"error": "Erro interno ao buscar consultores ativos"}), 500