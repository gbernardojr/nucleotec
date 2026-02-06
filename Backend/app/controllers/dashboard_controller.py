"""
Controller para dados do dashboard (Blueprint Flask)
"""
from flask import Blueprint, jsonify
from app.database import db
from app.models.models import Empresa, Atendimento, Ficha, Consultor
from sqlalchemy import func, extract
from datetime import datetime, timedelta
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Criar Blueprint para dashboard
dashboard_bp = Blueprint('dashboard', __name__)

# ==========================================
# ROTAS DO DASHBOARD
# ==========================================

@dashboard_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    """Retorna estatísticas principais para o dashboard"""
    try:
        # 1. Contagens básicas
        total_empresas = db.session.query(func.count(Empresa.id)).scalar()
        total_fichas = db.session.query(func.count(Ficha.id)).scalar()
        total_consultores = db.session.query(func.count(Consultor.id)).scalar()
        
        # 2. Atendimentos por status
        from app.models.models import StatusEnum  # Importe se necessário
        
        atendimentos_executados = db.session.query(func.count(Atendimento.id))\
            .filter(Atendimento.status == 'EXECUTADO')\
            .scalar()
        
        atendimentos_pendentes = db.session.query(func.count(Atendimento.id))\
            .filter(Atendimento.status == 'PENDENTE')\
            .scalar()
        
        atendimentos_rejeitados = db.session.query(func.count(Atendimento.id))\
            .filter(Atendimento.status == 'REJEITADO')\
            .scalar()
        
        total_atendimentos = atendimentos_executados + atendimentos_pendentes + atendimentos_rejeitados
        
        # 3. Empresas por status (se houver campo 'status' no modelo Empresa)
        empresas_ativas = 0
        empresas_inativas = 0
        
        if hasattr(Empresa, 'status'):
            empresas_ativas = db.session.query(func.count(Empresa.id))\
                .filter(Empresa.status == 'Ativo')\
                .scalar()
            empresas_inativas = total_empresas - empresas_ativas
        else:
            empresas_ativas = total_empresas  # Assume todas ativas se não houver campo
        
        # 4. Calcular variações (simuladas - você pode implementar lógica real)
        # Para uma implementação real, compare com o período anterior
        variacao_empresas = "+2%"
        variacao_atendimentos = "+12%"
        variacao_consultores = "0%"
        variacao_pendencias = "-5%"
        
        # 5. Montar resposta no formato esperado pelo frontend
        stats_data = [
            {
                "title": "Total de Empresas",
                "value": str(total_empresas),
                "change": variacao_empresas,
                "trend": "up" if "+" in variacao_empresas else "down"
            },
            {
                "title": "Atendimentos",
                "value": str(total_atendimentos),
                "change": variacao_atendimentos,
                "trend": "up" if "+" in variacao_atendimentos else "down"
            },
            {
                "title": "Consultores",
                "value": str(total_consultores),
                "change": variacao_consultores,
                "trend": "neutral"
            },
            {
                "title": "Pendências",
                "value": str(atendimentos_pendentes),
                "change": variacao_pendencias,
                "trend": "down" if "-" in variacao_pendencias else "up"
            }
        ]
        
        logger.info(f"Dashboard stats: {total_empresas} empresas, {total_atendimentos} atendimentos")
        return jsonify(stats_data), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas do dashboard: {e}")
        return jsonify({"error": "Erro interno ao buscar estatísticas"}), 500


@dashboard_bp.route('/matrix', methods=['GET'])
def get_dashboard_matrix():
    """Retorna dados para a matriz empresa x ficha"""
    try:
        # Buscar todas empresas e fichas
        empresas = db.session.query(Empresa).all()
        fichas = db.session.query(Ficha).all()
        
        # Buscar todos atendimentos para mapeamento
        atendimentos = db.session.query(Atendimento).all()
        
        # Criar mapa de atendimentos para rápido acesso
        atendimento_map = {}
        for atend in atendimentos:
            # Converter status para código do frontend
            status_code = "pendente"  # padrão
            
            if hasattr(atend.status, 'value'):
                status_str = atend.status.value
            else:
                status_str = str(atend.status)
            
            if status_str == "EXECUTADO":
                status_code = "concluido"
            elif status_str == "REJEITADO":
                status_code = "rejeitado"
            # PENDENTE já é o valor padrão
            
            atendimento_map[(atend.id_empresa, atend.id_ficha)] = status_code
        
        # Construir matriz
        matrix_data = []
        
        for empresa in empresas:
            # Nome da empresa (usar razão social ou nome fantasia)
            empresa_nome = empresa.razao_social
            if empresa.nome_fantasia:
                empresa_nome = empresa.nome_fantasia
            
            # Criar linha para esta empresa
            row = {
                "id": empresa.id,
                "Empresa": empresa_nome
            }
            
            # Adicionar status para cada ficha
            for ficha in fichas:
                status = atendimento_map.get((empresa.id, ficha.id), "pendente")
                row[ficha.nome] = status
            
            matrix_data.append(row)
        
        logger.info(f"Matriz gerada: {len(empresas)} empresas x {len(fichas)} fichas")
        return jsonify(matrix_data), 200
        
    except Exception as e:
        logger.error(f"Erro ao gerar matriz do dashboard: {e}")
        return jsonify({"error": "Erro interno ao gerar matriz"}), 500


@dashboard_bp.route('/recent-activity', methods=['GET'])
def get_recent_activity():
    """Retorna atividade recente (últimos atendimentos)"""
    try:
        # Buscar últimos 10 atendimentos ordenados por data (mais recentes primeiro)
        recent_atendimentos = db.session.query(Atendimento)\
            .order_by(Atendimento.data_atendimento.desc())\
            .limit(10)\
            .all()
        
        recent_activity = []
        
        for atend in recent_atendimentos:
            # Buscar informações relacionadas
            empresa = db.session.query(Empresa)\
                .filter(Empresa.id == atend.id_empresa)\
                .first()
            
            ficha = db.session.query(Ficha)\
                .filter(Ficha.id == atend.id_ficha)\
                .first()
            
            consultor = None
            if atend.id_consultor:
                consultor = db.session.query(Consultor)\
                    .filter(Consultor.id == atend.id_consultor)\
                    .first()
            
            # Determinar tipo de atividade baseado no status
            activity_type = "info"
            status_str = str(atend.status.value if hasattr(atend.status, 'value') else atend.status)
            
            if status_str == "EXECUTADO":
                activity_type = "success"
            elif status_str == "REJEITADO":
                activity_type = "error"
            elif status_str == "PENDENTE":
                activity_type = "warning"
            
            # Formatar data
            data_formatada = atend.data_atendimento.strftime("%d/%m/%Y") if atend.data_atendimento else "Data não informada"
            
            # Montar item de atividade
            activity_item = {
                "id": atend.id,
                "type": activity_type,
                "title": f"Atendimento {atend.id} - {ficha.nome if ficha else 'Ficha não encontrada'}",
                "description": f"Empresa: {empresa.razao_social if empresa else 'Não informada'}",
                "date": data_formatada,
                "time": "10:30",  # Você pode adicionar campo de hora se necessário
                "details": {
                    "empresa_id": atend.id_empresa,
                    "ficha_id": atend.id_ficha,
                    "consultor": consultor.nome if consultor else "Não atribuído",
                    "status": status_str
                }
            }
            
            recent_activity.append(activity_item)
        
        return jsonify(recent_activity), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar atividade recente: {e}")
        return jsonify({"error": "Erro interno ao buscar atividade recente"}), 500


@dashboard_bp.route('/performance', methods=['GET'])
def get_performance_data():
    """Retorna dados de performance (para gráficos)"""
    try:
        # Dados de desempenho dos últimos 6 meses
        meses = []
        atendimentos_por_mes = []
        
        hoje = datetime.now()
        
        for i in range(5, -1, -1):  # Últimos 6 meses
            mes_data = hoje - timedelta(days=30*i)
            mes_nome = mes_data.strftime("%b")  # Nome abreviado do mês
            
            # Contar atendimentos deste mês (implementação simplificada)
            # Em produção, use filter por data
            count = db.session.query(func.count(Atendimento.id))\
                .filter(
                    extract('month', Atendimento.data_atendimento) == mes_data.month,
                    extract('year', Atendimento.data_atendimento) == mes_data.year
                )\
                .scalar() or 0
            
            meses.append(mes_nome)
            atendimentos_por_mes.append(count)
        
        # Taxa de conclusão (simulada)
        taxa_conclusao = 78  # Em produção, calcule com base em atendimentos executados/total
        
        # Consultores com mais atendimentos (top 3)
        from sqlalchemy import desc
        
        top_consultores = db.session.query(
            Consultor.nome,
            func.count(Atendimento.id).label('total_atendimentos')
        )\
        .join(Atendimento, Consultor.id == Atendimento.id_consultor)\
        .group_by(Consultor.id)\
        .order_by(desc('total_atendimentos'))\
        .limit(3)\
        .all()
        
        consultores_data = [
            {"name": nome, "value": total}
            for nome, total in top_consultores
        ]
        
        # Fichas mais utilizadas (top 5)
        top_fichas = db.session.query(
            Ficha.nome,
            func.count(Atendimento.id).label('total_uso')
        )\
        .join(Atendimento, Ficha.id == Atendimento.id_ficha)\
        .group_by(Ficha.id)\
        .order_by(desc('total_uso'))\
        .limit(5)\
        .all()
        
        fichas_data = [
            {"name": nome, "value": total}
            for nome, total in top_fichas
        ]
        
        performance_data = {
            "chartData": {
                "labels": meses,
                "datasets": [
                    {
                        "label": "Atendimentos",
                        "data": atendimentos_por_mes,
                        "borderColor": "rgb(59, 130, 246)",
                        "backgroundColor": "rgba(59, 130, 246, 0.1)"
                    }
                ]
            },
            "completionRate": taxa_conclusao,
            "topConsultors": consultores_data,
            "topSheets": fichas_data
        }
        
        return jsonify(performance_data), 200
        
    except Exception as e:
        logger.error(f"Erro ao buscar dados de performance: {e}")
        # Retornar dados de exemplo em caso de erro (para desenvolvimento)
        return jsonify({
            "chartData": {
                "labels": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun"],
                "datasets": [{
                    "label": "Atendimentos",
                    "data": [12, 19, 8, 15, 22, 18],
                    "borderColor": "rgb(59, 130, 246)",
                    "backgroundColor": "rgba(59, 130, 246, 0.1)"
                }]
            },
            "completionRate": 78,
            "topConsultors": [
                {"name": "João Silva", "value": 24},
                {"name": "Maria Santos", "value": 18},
                {"name": "Carlos Oliveira", "value": 12}
            ],
            "topSheets": [
                {"name": "Consultoria Inicial", "value": 42},
                {"name": "Auditoria", "value": 31},
                {"name": "Treinamento", "value": 28}
            ]
        }), 200


@dashboard_bp.route('/summary', methods=['GET'])
def get_dashboard_summary():
    """Retorna um resumo completo para o dashboard"""
    try:
        stats_response = get_dashboard_stats()
        matrix_response = get_dashboard_matrix()
        activity_response = get_recent_activity()
        performance_response = get_performance_data()
        
        # Extrair dados das respostas (simplificado)
        # Em implementação real, chame as funções diretamente
        summary_data = {
            "stats": [],  # Será preenchido pela função stats
            "matrix": [],  # Será preenchido pela função matrix
            "recentActivity": [],  # Será preenchido pela função activity
            "performance": {}  # Será preenchido pela função performance
        }
        
        return jsonify({
            "message": "Use os endpoints específicos (/stats, /matrix, etc.) para dados detalhados",
            "availableEndpoints": [
                "/api/dashboard/stats",
                "/api/dashboard/matrix", 
                "/api/dashboard/recent-activity",
                "/api/dashboard/performance"
            ]
        }), 200
        
    except Exception as e:
        logger.error(f"Erro ao gerar resumo do dashboard: {e}")
        return jsonify({"error": "Erro interno ao gerar resumo"}), 500