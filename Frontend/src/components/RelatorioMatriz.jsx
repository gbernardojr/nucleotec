import React, { useState, useEffect } from 'react';
import { FileText, Download, Filter, RefreshCw } from 'lucide-react';

const RelatorioMatriz = () => {
  const API_URL = "http://localhost:8000/api";
  
  const [loading, setLoading] = useState(true);
  const [empresas, setEmpresas] = useState([]);
  const [fichas, setFichas] = useState([]);
  const [atendimentos, setAtendimentos] = useState([]);
  const [filtroEmpresa, setFiltroEmpresa] = useState('');

  // Carrega todos os dados necessários
  useEffect(() => {
    fetchDados();
  }, []);

  const fetchDados = async () => {
    setLoading(true);
    try {
      // Buscamos as 3 listas em paralelo para ser mais rápido
      const [empRes, fichasRes, atendRes] = await Promise.all([
        fetch(`${API_URL}/empresas`),
        fetch(`${API_URL}/fichas`),
        fetch(`${API_URL}/atendimentos`) // Assume que existe esta rota GET geral
      ]);

      if (!empRes.ok || !fichasRes.ok) throw new Error("Erro ao buscar dados básicos");

      const empData = await empRes.json();
      const fichasData = await fichasRes.json();
      
      // Se a rota de atendimentos não existir ou der erro, assumimos vazio para não quebrar a tela
      let atendData = [];
      if (atendRes.ok) {
        atendData = await atendRes.json();
      } else {
        console.warn("Rota /atendimentos não retornou dados ou não existe.");
      }

      setEmpresas(empData);
      setFichas(fichasData);
      setAtendimentos(atendData);

    } catch (error) {
      console.error("Erro no relatório:", error);
      alert("Erro ao carregar dados do relatório. Verifique se o backend está rodando.");
    } finally {
      setLoading(false);
    }
  };

  // Função auxiliar para formatar data (YYYY-MM-DD -> DD/MM/YYYY)
  const formatarData = (dataString) => {
    if (!dataString) return '';
    // Se vier com hora (ISO), pega só a parte da data
    const dataLimpa = dataString.split('T')[0];
    const [ano, mes, dia] = dataLimpa.split('-');
    return `${dia}/${mes}/${ano}`;
  };

  // Lógica principal: Criar um Mapa de Atendimentos para acesso rápido
  // Chave: "ID_EMPRESA-ID_FICHA" -> Valor: Data
  const mapaAtendimentos = {};
  atendimentos.forEach(att => {
    // Usamos o término previsto se existir, ou a data de atendimento padrão
    const dataFinal = att.termino_previsto || att.data_atendimento;
    // Chave única para cruzamento
    const chave = `${att.empresa_id || att.id_empresa}-${att.ficha_id || att.id_ficha}`;
    mapaAtendimentos[chave] = formatarData(dataFinal);
  });

  // Filtragem local
  const empresasFiltradas = empresas.filter(emp => 
    emp.razao_social?.toLowerCase().includes(filtroEmpresa.toLowerCase()) ||
    emp.indicacao_consultor?.toLowerCase().includes(filtroEmpresa.toLowerCase())
  );

  return (
    <div className="bg-gray-50 min-h-screen p-6">
      
      {/* Header do Relatório */}
      <div className="flex flex-col md:flex-row justify-between items-center mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
            <FileText className="text-blue-600" /> Relatório de Execução
          </h1>
          <p className="text-sm text-gray-500">Matriz de atendimentos por empresa e ficha técnica</p>
        </div>

        <div className="flex gap-2">
           <button 
            onClick={fetchDados} 
            className="p-2 text-gray-600 hover:bg-gray-200 rounded-lg transition" 
            title="Atualizar Dados"
          >
            <RefreshCw size={20} />
          </button>
          <button 
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 shadow-sm"
            onClick={() => alert('Funcionalidade de exportar para Excel seria implementada aqui.')}
          >
            <Download size={18} /> Exportar Excel
          </button>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white p-4 rounded-lg shadow-sm border border-gray-100 mb-4 flex items-center gap-3">
        <Filter className="text-gray-400" size={20} />
        <input 
          type="text"
          placeholder="Filtrar por Razão Social ou Consultor..."
          className="w-full md:w-1/3 outline-none text-gray-700 border-b border-transparent focus:border-blue-500 transition-colors"
          value={filtroEmpresa}
          onChange={(e) => setFiltroEmpresa(e.target.value)}
        />
      </div>

      {/* Tabela Matriz */}
      <div className="bg-white rounded-lg shadow-lg border border-gray-200 overflow-x-auto">
        {loading ? (
          <div className="p-8 text-center text-gray-500">Carregando dados da matriz...</div>
        ) : (
          <table className="w-full text-sm text-left border-collapse whitespace-nowrap">
            <thead className="bg-slate-800 text-white">
              <tr>
                <th className="p-4 border-r border-slate-700 sticky left-0 bg-slate-800 z-10 min-w-[250px]">
                  Razão Social
                </th>
                <th className="p-4 border-r border-slate-700 min-w-[150px]">
                  Consultor (Contato)
                </th>
                {/* Renderiza o cabeçalho com todas as fichas disponíveis */}
                {fichas.map(ficha => (
                  <th key={ficha.id} className="p-3 text-center border-r border-slate-700 min-w-[120px]" title={ficha.nome}>
                    <div className="flex flex-col">
                      <span className="font-bold text-yellow-400">{ficha.codigo}</span>
                      <span className="text-xs font-normal opacity-75 truncate max-w-[100px]">{ficha.nome}</span>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {empresasFiltradas.length === 0 ? (
                <tr>
                  <td colSpan={2 + fichas.length} className="p-6 text-center text-gray-500">
                    Nenhuma empresa encontrada.
                  </td>
                </tr>
              ) : (
                empresasFiltradas.map((emp, index) => (
                  <tr key={emp.id} className={index % 2 === 0 ? 'bg-white hover:bg-blue-50' : 'bg-gray-50 hover:bg-blue-50'}>
                    {/* Coluna Fixa: Empresa */}
                    <td className="p-3 font-medium text-gray-900 border-r border-gray-200 sticky left-0 bg-inherit z-10">
                      {emp.razao_social}
                    </td>
                    
                    {/* Coluna Consultor da Empresa */}
                    <td className="p-3 text-gray-600 border-r border-gray-200">
                      {emp.indicacao_consultor || '-'}
                    </td>

                    {/* Colunas Dinâmicas: Datas das Fichas */}
                    {fichas.map(ficha => {
                      // Procura a data no mapa pré-processado
                      const chave = `${emp.id}-${ficha.id}`;
                      const dataConclusao = mapaAtendimentos[chave];

                      return (
                        <td key={ficha.id} className="p-3 text-center border-r border-gray-100">
                          {dataConclusao ? (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                              {dataConclusao}
                            </span>
                          ) : (
                            <span className="text-gray-300">-</span>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        )}
      </div>
      
      <div className="mt-4 text-xs text-gray-500 flex justify-end">
        * As datas exibidas referem-se à Data de Término Previsto ou Data do Atendimento.
      </div>
    </div>
  );
};

export default RelatorioMatriz;