import React, { useState, useEffect } from 'react';
import { 
  ClipboardList, Plus, Trash2, Calendar, 
  Clock, ArrowLeft, Copy, Filter, Search 
} from 'lucide-react';

const ApontamentoModule = () => {
  const API_URL = "http://localhost:5000/api";

  // --- ESTADOS ---
  const [view, setView] = useState('list'); // 'list' ou 'form'
  const [loading, setLoading] = useState(false);
  const [atividades, setAtividades] = useState([]);
  const [atendimentosAbertos, setAtendimentosAbertos] = useState([]); 
  
  // --- NOVOS ESTADOS PARA FILTROS ---
  const [filtroEmpresa, setFiltroEmpresa] = useState('');
  const [dataInicio, setDataInicio] = useState('');
  const [dataFim, setDataFim] = useState('');

  const initialData = {
    id: null,
    atendimento_id: '',
    data_atividade: new Date().toISOString().split('T')[0], // Data de hoje
    descricao: '',
    horas_gastas: ''
  };
  const [form, setForm] = useState(initialData);

  // --- EFEITOS ---
  useEffect(() => {
    fetchAtividades();
    fetchAtendimentosAbertos();
  }, []);

  // --- API CALLS ---
  const fetchAtividades = async () => {
    try {
      const res = await fetch(`${API_URL}/atividades`);
      const data = await res.json();
      if (Array.isArray(data)) setAtividades(data);
    } catch (error) {
      console.error("Erro ao buscar atividades", error);
    }
  };

  const fetchAtendimentosAbertos = async () => {
    try {
      // Busca dados auxiliares para montar o select bonito
      const resEmp = await fetch(`${API_URL}/empresas`);
      const empresas = await resEmp.json();
      
      const resFichas = await fetch(`${API_URL}/fichas`);
      const fichas = await resFichas.json();

      const res = await fetch(`${API_URL}/atendimentos`);
      const data = await res.json();
      
      if (Array.isArray(data)) {
        // Filtra apenas os NÃO FINALIZADOS
        const abertos = data.filter(a => a.status !== 'Finalizado').map(att => {
          const emp = empresas.find(e => e.id === att.id_empresa);
          const fic = fichas.find(f => f.id === att.id_ficha);
          return {
            ...att,
            label: `${emp?.razao_social || 'Empresa ???'} - ${fic?.nome || 'Ficha ???'} (Total: ${att.quantidade_horas}h)`
          };
        });
        setAtendimentosAbertos(abertos);
      }
    } catch (error) {
      console.error("Erro ao buscar atendimentos", error);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Excluir este apontamento?")) return;
    try {
      await fetch(`${API_URL}/atividades/${id}`, { method: 'DELETE' });
      fetchAtividades();
    } catch (error) { alert("Erro ao excluir"); }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    const url = `${API_URL}/atividades` + (form.id ? `/${form.id}` : '');
    const method = form.id ? 'PUT' : 'POST';

    if (form.id) {
       alert("Edição ainda não implementada no backend, delete e crie novamente.");
       setLoading(false);
       return;
    }

    try {
      const response = await fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });

      if (response.ok) {
        alert("Apontamento registrado!");
        fetchAtividades();
        setView('list');
        setForm(initialData);
      } else {
        const err = await response.json();
        alert("Erro: " + (err.detail || "Verifique os dados"));
      }
    } catch (error) {
      alert("Erro de conexão");
    } finally {
      setLoading(false);
    }
  };

  // --- LÓGICA DE FILTRO ---
  const atividadesFiltradas = atividades.filter(item => {
    // Filtro por Empresa (busca parcial, case insensitive)
    const matchEmpresa = !filtroEmpresa || 
      (item.nome_empresa && item.nome_empresa.toLowerCase().includes(filtroEmpresa.toLowerCase()));

    // Filtro por Data
    const itemData = item.data_atividade; // YYYY-MM-DD
    const matchInicio = !dataInicio || itemData >= dataInicio;
    const matchFim = !dataFim || itemData <= dataFim;

    return matchEmpresa && matchInicio && matchFim;
  });

  // --- LÓGICA DE COPIAR PARA ÁREA DE TRANSFERÊNCIA ---
  const handleCopyTable = () => {
    if (atividadesFiltradas.length === 0) {
      alert("Não há dados na tabela para copiar.");
      return;
    }

    // Cria o cabeçalho
    let textoCopia = "Data\tEmpresa\tFicha\tDescrição\tHoras\tStatus\n";

    // Adiciona as linhas
    atividadesFiltradas.forEach(item => {
      const dataFormatada = new Date(item.data_atividade).toLocaleDateString('pt-BR');
      // Substitui quebras de linha na descrição para não quebrar o Excel
      const descricaoLimpa = item.descricao ? item.descricao.replace(/(\r\n|\n|\r)/gm, " ") : "";
      
      textoCopia += `${dataFormatada}\t${item.nome_empresa}\t${item.nome_ficha}\t${descricaoLimpa}\t${item.horas_gastas.toString().replace('.', ',')}\t${item.horas_restantes >= 0 ? 'No Prazo' : 'Estourado'}\n`;
    });

    // Copia para o clipboard
    navigator.clipboard.writeText(textoCopia)
      .then(() => alert("✅ Tabela copiada! Pode colar no Excel (Ctrl+V)."))
      .catch(() => alert("❌ Erro ao copiar."));
  };

  // --- RENDER: LISTA ---
  if (view === 'list') {
    return (
      <div className="p-6 bg-gray-50 min-h-screen">
        
        {/* Header Principal */}
        <div className="flex flex-col md:flex-row justify-between items-center mb-6 gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
              <ClipboardList className="text-orange-600" /> Apontamento de Atividades
            </h1>
            <p className="text-sm text-gray-500">Registre e controle as horas trabalhadas</p>
          </div>
          <button onClick={() => { setForm(initialData); setView('form'); }} className="bg-orange-600 hover:bg-orange-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 transition shadow-sm">
            <Plus size={18} /> Nova Atividade
          </button>
        </div>

        {/* --- BARRA DE FILTROS --- */}
        <div className="bg-white p-4 rounded-lg shadow-sm border border-gray-200 mb-4 flex flex-col md:flex-row items-end gap-4">
          
          <div className="w-full md:w-1/3">
            <label className="text-xs font-semibold text-gray-500 mb-1 flex items-center gap-1">
              <Search size={12}/> Filtrar Empresa
            </label>
            <input 
              type="text" 
              placeholder="Digite o nome da empresa..." 
              className="w-full border p-2 rounded text-sm outline-none focus:border-orange-500"
              value={filtroEmpresa}
              onChange={(e) => setFiltroEmpresa(e.target.value)}
            />
          </div>

          <div className="w-full md:w-1/4">
            <label className="text-xs font-semibold text-gray-500 mb-1 flex items-center gap-1">
              <Calendar size={12}/> De (Data)
            </label>
            <input 
              type="date" 
              className="w-full border p-2 rounded text-sm outline-none focus:border-orange-500"
              value={dataInicio}
              onChange={(e) => setDataInicio(e.target.value)}
            />
          </div>

          <div className="w-full md:w-1/4">
            <label className="text-xs font-semibold text-gray-500 mb-1 flex items-center gap-1">
              <Calendar size={12}/> Até (Data)
            </label>
            <input 
              type="date" 
              className="w-full border p-2 rounded text-sm outline-none focus:border-orange-500"
              value={dataFim}
              onChange={(e) => setDataFim(e.target.value)}
            />
          </div>

          <div className="w-full md:w-auto flex gap-2">
            <button 
              onClick={() => { setFiltroEmpresa(''); setDataInicio(''); setDataFim(''); }}
              className="px-3 py-2 text-sm text-gray-500 border rounded hover:bg-gray-50"
              title="Limpar Filtros"
            >
              Limpar
            </button>
            <button 
              onClick={handleCopyTable}
              className="px-4 py-2 text-sm bg-green-600 text-white rounded hover:bg-green-700 flex items-center gap-2 shadow-sm transition"
              title="Copiar dados visíveis para Excel"
            >
              <Copy size={16} /> Copiar Tabela
            </button>
          </div>
        </div>

        {/* Tabela */}
        <div className="bg-white rounded-lg shadow border overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm whitespace-nowrap">
              <thead className="bg-orange-50 text-orange-900 uppercase font-semibold">
                <tr>
                  <th className="p-4">Data</th>
                  <th className="p-4">Projeto / Atividade</th>
                  <th className="p-4 text-center">Horas</th>
                  <th className="p-4 text-center">Progresso (Acumulado)</th>
                  <th className="p-4 text-center">Saldo</th>
                  <th className="p-4 text-right">Ações</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {atividadesFiltradas.length === 0 ? (
                  <tr><td colSpan="6" className="p-8 text-center text-gray-500">Nenhum apontamento encontrado para estes filtros.</td></tr>
                ) : (
                  atividadesFiltradas.map((item) => (
                    <tr key={item.id} className="hover:bg-gray-50 transition">
                      <td className="p-4">
                        <div className="flex items-center gap-2 font-medium text-gray-700">
                          {new Date(item.data_atividade).toLocaleDateString('pt-BR')}
                        </div>
                      </td>
                      <td className="p-4 whitespace-normal min-w-[300px]">
                        <div className="font-bold text-gray-800">{item.nome_empresa}</div>
                        <div className="text-xs text-orange-600 font-semibold mb-1">{item.nome_ficha}</div>
                        <div className="text-gray-500 text-xs italic bg-gray-50 p-1 rounded border border-gray-100">
                          "{item.descricao}"
                        </div>
                      </td>
                      <td className="p-4 text-center font-bold text-lg text-gray-700">
                        {item.horas_gastas.toString().replace('.', ',')}h
                      </td>
                      <td className="p-4 text-center min-w-[200px]">
                        <div className="flex justify-between text-xs text-gray-500 mb-1">
                          <span>{item.horas_acumuladas}h gastas</span>
                          <span>Total: {item.horas_totais_atendimento}h</span>
                        </div>
                        {/* Barra de Progresso */}
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div 
                            className={`h-2 rounded-full transition-all duration-500 ${item.horas_acumuladas > item.horas_totais_atendimento ? 'bg-red-500' : 'bg-green-500'}`}
                            style={{ width: `${Math.min((item.horas_acumuladas / item.horas_totais_atendimento) * 100, 100)}%` }}
                          ></div>
                        </div>
                      </td>
                      <td className="p-4 text-center">
                        <span className={`px-2 py-1 rounded text-xs font-bold ${item.horas_restantes < 0 ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'}`}>
                          {item.horas_restantes.toFixed(2).replace('.', ',')}h
                        </span>
                      </td>
                      <td className="p-4 text-right">
                        <button onClick={() => handleDelete(item.id)} className="text-red-500 hover:bg-red-50 p-2 rounded transition" title="Excluir">
                          <Trash2 size={18}/>
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
        
        <div className="mt-2 text-right text-xs text-gray-400">
          Exibindo {atividadesFiltradas.length} registros
        </div>
      </div>
    );
  }

  // --- RENDER: FORMULÁRIO ---
  return (
    <div className="p-6 bg-gray-50 min-h-screen flex justify-center items-start">
      <div className="bg-white p-8 rounded-lg shadow-lg w-full max-w-2xl border-t-4 border-orange-500">
        <div className="flex items-center gap-4 mb-6 border-b pb-4">
          <button onClick={() => setView('list')} className="hover:bg-gray-100 p-2 rounded-full transition"><ArrowLeft/></button>
          <h2 className="text-2xl font-bold text-gray-800">Novo Apontamento</h2>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-1">Selecione o Atendimento (Projeto) *</label>
            <select 
              className="w-full border p-3 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none bg-white"
              value={form.atendimento_id}
              onChange={(e) => setForm({...form, atendimento_id: e.target.value})}
              required
            >
              <option value="">Selecione...</option>
              {atendimentosAbertos.map(att => (
                <option key={att.id} value={att.id}>
                  {att.label}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-bold text-gray-700 mb-1">Data da Atividade *</label>
              <input 
                type="date" 
                className="w-full border p-3 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                value={form.data_atividade}
                onChange={(e) => setForm({...form, data_atividade: e.target.value})}
                required
              />
            </div>
            <div>
              <label className="block text-sm font-bold text-gray-700 mb-1">Horas Trabalhadas *</label>
              <div className="relative">
                <Clock size={18} className="absolute left-3 top-3.5 text-gray-400"/>
                <input 
                  type="number" 
                  step="0.1"
                  placeholder="Ex: 2.5"
                  className="w-full border p-3 pl-10 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
                  value={form.horas_gastas}
                  onChange={(e) => setForm({...form, horas_gastas: e.target.value})}
                  required
                />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-sm font-bold text-gray-700 mb-1">Descrição do Serviço *</label>
            <textarea 
              rows="4"
              className="w-full border p-3 rounded-lg focus:ring-2 focus:ring-orange-500 outline-none"
              placeholder="Descreva detalhadamente o que foi realizado..."
              value={form.descricao}
              onChange={(e) => setForm({...form, descricao: e.target.value})}
              required
            ></textarea>
          </div>

          <div className="flex justify-end gap-3 pt-4 border-t">
            <button type="button" onClick={() => setView('list')} className="px-6 py-2 border rounded text-gray-600 hover:bg-gray-50">Cancelar</button>
            <button type="submit" disabled={loading} className="px-6 py-2 bg-orange-600 text-white rounded font-bold hover:bg-orange-700 shadow-md transition">
              {loading ? 'Salvando...' : 'Registrar Atividade'}
            </button>
          </div>

        </form>
      </div>
    </div>
  );
};

export default ApontamentoModule;