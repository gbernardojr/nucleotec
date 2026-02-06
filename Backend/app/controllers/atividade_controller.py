"""
Controller para operações de atividades (Blueprint Flask)
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.models import Atendimento, Empresa, Ficha
from sqlalchemy import func
from datetime import datetime
import logging
from app.models.models import Atividade  # ✅ Importa do models.py
# Importar e definir o modelo Atividade (se não existir em models.py)
from sqlalchemy import Column, Integer, Date, Text, DECIMAL, ForeignKey
from app.database import db

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para atividades
atividade_bp = Blueprint('atividade', __name__)



# ==========================================
# ROTAS CRUD PARA ATIVIDADES
# ==========================================

@atividade_bp.route('/', methods=['GET'])
def listar_atividades():
    """Lista todas as atividades com informações relacionadas"""
    try:
        # Busca atividades e faz join com Atendimento, Empresa e Ficha
        resultados = db.session.query(Atividade, Atendimento, Empresa, Ficha)\
            .join(Atendimento, Atividade.atendimento_id == Atendimento.id)\
            .join(Empresa, Atendimento.id_empresa == Empresa.id)\
            .join(Ficha, Atendimento.id_ficha == Ficha.id)\
            .all()
        
        lista_retorno = []
        
        for ativ, atend, emp, ficha in resultados:
            # Calcular horas acumuladas deste atendimento específico
            total_gasto = db.session.query(func.sum(Atividade.horas_gastas))\
                .filter(Atividade.atendimento_id == atend.id)\
                .scalar() or 0
            
            # Converter data para formato string se necessário
            data_str = ativ.data_atividade.isoformat() if ativ.data_atividade else None
            
            # Montar objeto de resposta
            atividade_dict = {
                "id": ativ.id,
                "atendimento_id": ativ.atendimento_id,
                "data_atividade": data_str,
                "descricao": ativ.descricao,
                "horas_gastas": float(ativ.horas_gastas) if ativ.horas_gastas else 0.0,
                
                # Dados Extras
                "nome_empresa": emp.razao_social,
                "nome_ficha": ficha.nome,
                
                # Horas (ajuste conforme seu modelo)
                "horas_totais_atendimento": float(getattr(atend, 'quantidade_horas', 0) or 0),
                "horas_acumuladas": float(total_gasto),
                "horas_restantes": float(getattr(atend, 'quantidade_horas', 0) or 0) - float(total_gasto),
                
                # Status do atendimento
                "status_atendimento": atend.status.value if hasattr(atend.status, 'value') else str(atend.status)
            }
            lista_retorno.append(atividade_dict)
        
        logger.info(f"Retornadas {len(resultados)} atividades")
        return jsonify(lista_retorno), 200
        
    except Exception as e:
        logger.error(f"Erro ao listar atividades: {e}")
        return jsonify({"error": "Erro interno ao listar atividades"}), 500


@atividade_bp.route('/', methods=['POST'])
def criar_atividade():
    """Cria uma nova atividade"""
    try:
        # Obter dados do request
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['atendimento_id', 'data_atividade', 'descricao', 'horas_gastas']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Campo obrigatório faltando: {field}"}), 400
        
        # Verifica se o atendimento existe
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == data['atendimento_id'])\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Verificar status do atendimento (ajuste conforme seu enum)
        status_atendimento = str(atendimento.status)
        if hasattr(atendimento.status, 'value'):
            status_atendimento = atendimento.status.value
            
        if status_atendimento in ['Finalizado', 'EXECUTADO']:
            return jsonify({"error": "Este atendimento já está finalizado."}), 400
        
        # Criar nova atividade
        nova_atividade = Atividade(
            atendimento_id=data['atendimento_id'],
            data_atividade=datetime.strptime(data['data_atividade'], '%Y-%m-%d').date(),
            descricao=data['descricao'],
            horas_gastas=data['horas_gastas']
        )
        
        # Salvar no banco
        db.session.add(nova_atividade)
        db.session.commit()
        db.session.refresh(nova_atividade)
        
        logger.info(f"Atividade criada: ID {nova_atividade.id} para atendimento {data['atendimento_id']}")
        
        # Retornar atividade criada
        resposta = {
            "id": nova_atividade.id,
            "atendimento_id": nova_atividade.atendimento_id,
            "data_atividade": nova_atividade.data_atividade.isoformat() if nova_atividade.data_atividade else None,
            "descricao": nova_atividade.descricao,
            "horas_gastas": float(nova_atividade.horas_gastas) if nova_atividade.horas_gastas else 0.0,
            "message": "Atividade criada com sucesso"
        }
        
        return jsonify(resposta), 201
        
    except ValueError as e:
        db.session.rollback()
        logger.error(f"Erro de formato de dados: {e}")
        return jsonify({"error": f"Erro de formato: {str(e)}"}), 400
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao criar atividade: {e}")
        return jsonify({"error": f"Erro interno ao criar atividade: {str(e)}"}), 500


@atividade_bp.route('/<int:atividade_id>', methods=['DELETE'])
def excluir_atividade(atividade_id):
    """Exclui uma atividade"""
    try:
        # Buscar atividade
        atividade = db.session.query(Atividade)\
            .filter(Atividade.id == atividade_id)\
            .first()
        
        if not atividade:
            return jsonify({"error": "Atividade não encontrada"}), 404
        
        # Excluir atividade
        db.session.delete(atividade)
        db.session.commit()
        
        logger.info(f"Atividade excluída: ID {atividade_id}")
        
        return jsonify({"message": "Atividade deletada com sucesso"}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir atividade {atividade_id}: {e}")
        return jsonify({"error": f"Erro interno ao excluir atividade: {str(e)}"}), 500


@atividade_bp.route('/atendimento/<int:atendimento_id>', methods=['GET'])
def listar_atividades_por_atendimento(atendimento_id):
    """Lista todas as atividades de um atendimento específico"""
    try:
        # Verificar se atendimento existe
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == atendimento_id)\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Buscar atividades do atendimento
        atividades = db.session.query(Atividade)\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .order_by(Atividade.data_atividade.desc())\
            .all()
        
        # Calcular totais
        total_horas = db.session.query(func.sum(Atividade.horas_gastas))\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .scalar() or 0
        
        # Preparar resposta
        lista_atividades = []
        for ativ in atividades:
            atividade_dict = {
                "id": ativ.id,
                "data_atividade": ativ.data_atividade.isoformat() if ativ.data_atividade else None,
                "descricao": ativ.descricao,
                "horas_gastas": float(ativ.horas_gastas) if ativ.horas_gastas else 0.0
            }
            lista_atividades.append(atividade_dict)
        
        resposta = {
            "atendimento_id": atendimento_id,
            "total_atividades": len(atividades),
            "total_horas": float(total_horas),
            "atividades": lista_atividades
        }
        
        logger.info(f"Retornadas {len(atividades)} atividades para atendimento {atendimento_id}")
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao listar atividades do atendimento {atendimento_id}: {e}")
        return jsonify({"error": "Erro interno ao listar atividades do atendimento"}), 500


@atividade_bp.route('/resumo/<int:atendimento_id>', methods=['GET'])
def resumo_atividades_atendimento(atendimento_id):
    """Retorna um resumo das atividades de um atendimento"""
    try:
        # Verificar se atendimento existe
        atendimento = db.session.query(Atendimento)\
            .filter(Atendimento.id == atendimento_id)\
            .first()
        
        if not atendimento:
            return jsonify({"error": "Atendimento não encontrado"}), 404
        
        # Buscar estatísticas
        total_atividades = db.session.query(func.count(Atividade.id))\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .scalar() or 0
        
        total_horas = db.session.query(func.sum(Atividade.horas_gastas))\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .scalar() or 0
        
        # Primeira e última atividade
        primeira = db.session.query(Atividade)\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .order_by(Atividade.data_atividade.asc())\
            .first()
        
        ultima = db.session.query(Atividade)\
            .filter(Atividade.atendimento_id == atendimento_id)\
            .order_by(Atividade.data_atividade.desc())\
            .first()
        
        resposta = {
            "atendimento_id": atendimento_id,
            "total_atividades": total_atividades,
            "total_horas": float(total_horas),
            "primeira_atividade": primeira.data_atividade.isoformat() if primeira else None,
            "ultima_atividade": ultima.data_atividade.isoformat() if ultima else None,
            "status_atendimento": atendimento.status.value if hasattr(atendimento.status, 'value') else str(atendimento.status)
        }
        
        return jsonify(resposta), 200
        
    except Exception as e:
        logger.error(f"Erro ao gerar resumo para atendimento {atendimento_id}: {e}")
        return jsonify({"error": "Erro interno ao gerar resumo"}), 500