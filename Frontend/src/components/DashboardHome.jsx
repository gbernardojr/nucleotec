import React, { useState, useEffect } from 'react';
import { 
  Building, Users, FileText, Activity, 
  ArrowRight, Clock, CheckCircle, AlertTriangle 
} from 'lucide-react';

const DashboardHome = ({ onChangeScreen }) => {
  const API_URL = "http://localhost:8000/api";
  
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    empresas: 0,
    consultores: 0,
    atendimentosAbertos: 0,
    horasNoMes: 0
  });
  const [ultimasAtividades, setUltimasAtividades] = useState([]);

  // --- BUSCA DE DADOS ---
  useEffect(() => {
    async function carregarDados() {
      try {
        // Buscamos tudo em paralelo para ser rápido
        const [resEmp, resCons, resAtt, resAtiv] = await Promise.all([
          fetch(`${API_URL}/empresas`),
          fetch(`${API_URL}/consultores`),
          fetch(`${API_URL}/atendimentos`),
          fetch(`${API_URL}/atividades`)
        ]);

        const empresas = await resEmp.json();
        const consultores = await resCons.json();
        const atendimentos = await resAtt.json();
        const atividades = await resAtiv.json();

        // 1. Cálculos de Estatísticas
        const empresasAtivas = Array.isArray(empresas) ? empresas.length : 0;
        const consultoresAtivos = Array.isArray(consultores) ? consultores.filter(c => c.status === 'Ativo').length : 0;
        const attAbertos = Array.isArray(atendimentos) ? atendimentos.filter(a => a.status !== 'Finalizado').length : 0;

        // Calcular horas apontadas no mês atual
        const hoje = new Date();
        const mesAtual = hoje.getMonth();
        const anoAtual = hoje.getFullYear();
        
        let horasMes = 0;
        let atividadesRecentes = [];

        if (Array.isArray(atividades)) {
          // Soma horas do mês
          horasMes = atividades.reduce((acc, curr) => {
            const dataAtiv = new Date(curr.data_atividade);
            if (dataAtiv.getMonth() === mesAtual && dataAtiv.getFullYear() === anoAtual) {
              return acc + (parseFloat(curr.horas_gastas) || 0);
            }
            return acc;
          }, 0);

          // Pega as 5 últimas atividades (Ordenando por ID decrescente ou data)
          // Assumindo que IDs maiores são mais recentes
          atividadesRecentes = [...atividades]
            .sort((a, b) => b.id - a.id) // Do maior ID para o menor
            .slice(0, 5); // Pega só as 5 primeiras
        }

        setStats({
          empresas: empresasAtivas,
          consultores: consultoresAtivos,
          atendimentosAbertos: attAbertos,
          horasNoMes: horasMes.toFixed(1)
        });

        setUltimasAtividades(atividadesRecentes);

      } catch (error) {
        console.error("Erro ao carregar dashboard:", error);
      } finally {
        setLoading(false);
      }
    }

    carregarDados();
  }, []);

  if (loading) {
    return <div className="p-8 text-center text-gray-500">Carregando indicadores...</div>;
  }

  return (
    <div>
      {/* Cabeçalho de Boas Vindas */}
      <div className="mb-8 flex justify-between items-end">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Visão Geral</h2>
          <p className="text-gray-500 text-sm">Resumo da operação em {new Date().toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}</p>
        </div>
        <div className="text-right">
          <span className="bg-blue-100 text-blue-800 text-xs font-semibold px-3 py-1 rounded-full">
            Sistema Online
          </span>
        </div>
      </div>

      {/* --- CARDS DE ESTATÍSTICAS --- */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        
        {/* Card 1: Empresas */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-500 text-xs font-bold uppercase tracking-wider">Empresas</p>
              <h3 className="text-3xl font-bold text-gray-800 mt-2">{stats.empresas}</h3>
            </div>
            <div className="p-3 bg-blue-50 text-blue-600 rounded-lg">
              <Building size={24} />
            </div>
          </div>
          <p className="text-xs text-green-600 mt-4 font-medium flex items-center">
            <CheckCircle size={12} className="mr-1"/> Base de clientes ativa
          </p>
        </div>

        {/* Card 2: Atendimentos (Projetos) */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-500 text-xs font-bold uppercase tracking-wider">Projetos Abertos</p>
              <h3 className="text-3xl font-bold text-gray-800 mt-2">{stats.atendimentosAbertos}</h3>
            </div>
            <div className="p-3 bg-orange-50 text-orange-600 rounded-lg">
              <FileText size={24} />
            </div>
          </div>
          <p className="text-xs text-orange-600 mt-4 font-medium flex items-center">
            <AlertTriangle size={12} className="mr-1"/> Necessitam atenção
          </p>
        </div>

        {/* Card 3: Consultores */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-500 text-xs font-bold uppercase tracking-wider">Consultores</p>
              <h3 className="text-3xl font-bold text-gray-800 mt-2">{stats.consultores}</h3>
            </div>
            <div className="p-3 bg-purple-50 text-purple-600 rounded-lg">
              <Users size={24} />
            </div>
          </div>
          <p className="text-xs text-gray-400 mt-4 font-medium">
            Equipe técnica ativa
          </p>
        </div>

        {/* Card 4: Produtividade */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-gray-500 text-xs font-bold uppercase tracking-wider">Horas no Mês</p>
              <h3 className="text-3xl font-bold text-gray-800 mt-2">{stats.horasNoMes}h</h3>
            </div>
            <div className="p-3 bg-green-50 text-green-600 rounded-lg">
              <Activity size={24} />
            </div>
          </div>
          <p className="text-xs text-green-600 mt-4 font-medium flex items-center">
            <Clock size={12} className="mr-1"/> Produtividade mensal
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* --- ÚLTIMAS ATIVIDADES (FEED) --- */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-lg font-bold text-gray-800">Últimos Apontamentos</h3>
            <button 
              onClick={() => onChangeScreen('atividades')}
              className="text-sm text-blue-600 hover:text-blue-700 font-medium"
            >
              Ver todos
            </button>
          </div>

          <div className="space-y-4">
            {ultimasAtividades.length === 0 ? (
              <p className="text-gray-400 text-sm text-center py-4">Nenhuma atividade recente encontrada.</p>
            ) : (
              ultimasAtividades.map((item) => (
                <div key={item.id} className="flex items-start pb-4 border-b border-gray-50 last:border-0 last:pb-0">
                  <div className="bg-blue-50 p-2 rounded-full mr-4 text-blue-600">
                    <Clock size={16} />
                  </div>
                  <div className="flex-1">
                    <div className="flex justify-between">
                      <p className="text-sm font-bold text-gray-800">{item.nome_empresa || 'Empresa'}</p>
                      <span className="text-xs text-gray-400">
                        {new Date(item.data_atividade).toLocaleDateString('pt-BR')}
                      </span>
                    </div>
                    <p className="text-xs text-blue-600 font-semibold mb-1">{item.nome_ficha || 'Serviço'}</p>
                    <p className="text-sm text-gray-600 italic">"{item.descricao}"</p>
                  </div>
                  <div className="ml-4 text-right">
                    <span className="block font-bold text-gray-800">{item.horas_gastas}h</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* --- AÇÕES RÁPIDAS (ATALHOS) --- */}
        <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
          <h3 className="text-lg font-bold text-gray-800 mb-4">Acesso Rápido</h3>
          <div className="space-y-3">
            <button 
              onClick={() => onChangeScreen('atividades')}
              className="w-full bg-white p-4 rounded-lg shadow-sm border border-gray-200 hover:border-orange-500 hover:shadow-md transition flex items-center justify-between group"
            >
              <div className="flex items-center gap-3">
                <div className="bg-orange-100 p-2 rounded text-orange-600">
                  <Clock size={18} /> 
                </div>
                <span className="font-medium text-gray-700">Apontar Horas</span>
              </div>
              <ArrowRight size={16} className="text-gray-400 group-hover:text-orange-500 transition"/>
            </button>

            <button 
              onClick={() => onChangeScreen('empresa')}
              className="w-full bg-white p-4 rounded-lg shadow-sm border border-gray-200 hover:border-blue-500 hover:shadow-md transition flex items-center justify-between group"
            >
              <div className="flex items-center gap-3">
                <div className="bg-blue-100 p-2 rounded text-blue-600">
                  <Building size={18} /> 
                </div>
                <span className="font-medium text-gray-700">Nova Empresa</span>
              </div>
              <ArrowRight size={16} className="text-gray-400 group-hover:text-blue-500 transition"/>
            </button>

            <button 
              onClick={() => onChangeScreen('relatorio')}
              className="w-full bg-white p-4 rounded-lg shadow-sm border border-gray-200 hover:border-teal-500 hover:shadow-md transition flex items-center justify-between group"
            >
              <div className="flex items-center gap-3">
                <div className="bg-teal-100 p-2 rounded text-teal-600">
                  <FileText size={18} /> 
                </div>
                <span className="font-medium text-gray-700">Ver Relatório</span>
              </div>
              <ArrowRight size={16} className="text-gray-400 group-hover:text-teal-500 transition"/>
            </button>
          </div>
        </div>

      </div>
    </div>
  );
};

export default DashboardHome;