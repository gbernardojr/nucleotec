import React, { useState, useEffect } from 'react';
import { Plus, Edit, Trash2, Calendar, Clock, FileText } from 'lucide-react';
import AtendimentoForm from '../components/AtendimentoForm';

const Atendimentos = () => {
  const [atendimentos, setAtendimentos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingAtendimento, setEditingAtendimento] = useState(null);

  const API_URL = "http://localhost:8000/api";

  // Carregar atendimentos
  const loadAtendimentos = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_URL}/atendimentos`);
      const data = await response.json();
      setAtendimentos(data);
    } catch (error) {
      console.error("Erro ao carregar atendimentos:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAtendimentos();
  }, []);

  // Excluir atendimento
  const handleDelete = async (id) => {
    if (!confirm("Deseja realmente excluir este atendimento?")) return;

    try {
      const response = await fetch(`${API_URL}/atendimentos/${id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        alert("Atendimento excluído com sucesso!");
        loadAtendimentos();
      } else {
        const error = await response.json();
        alert(`Erro: ${error.detail}`);
      }
    } catch (error) {
      console.error("Erro ao excluir atendimento:", error);
      alert("Erro ao excluir atendimento.");
    }
  };

  // Abrir formulário para edição
  const handleEdit = (atendimento) => {
    setEditingAtendimento(atendimento);
    setShowForm(true);
  };

  // Abrir formulário para novo atendimento
  const handleNew = () => {
    setEditingAtendimento(null);
    setShowForm(true);
  };

  // Fechar formulário e recarregar lista
  const handleFormClose = () => {
    setShowForm(false);
    setEditingAtendimento(null);
    loadAtendimentos();
  };

  // Formatar data
  const formatDate = (dateString) => {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR');
  };

  // Badge de status
  const StatusBadge = ({ status }) => {
    const colors = {
      'Executado': 'bg-green-100 text-green-800',
      'Pendente': 'bg-yellow-100 text-yellow-800',
      'Rejeitado': 'bg-red-100 text-red-800'
    };

    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[status] || 'bg-gray-100 text-gray-800'}`}>
        {status}
      </span>
    );
  };

  if (showForm) {
    return (
      <AtendimentoForm 
        atendimento={editingAtendimento} 
        onClose={handleFormClose} 
      />
    );
  }

  return (
    <div className="space-y-6">
      {/* Cabeçalho */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Atendimentos</h2>
          <p className="text-slate-600 mt-1">Gerencie os atendimentos realizados</p>
        </div>
        <button
          onClick={handleNew}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
        >
          <Plus size={20} />
          Novo Atendimento
        </button>
      </div>

      {/* Tabela */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        {loading ? (
          <div className="p-12 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-slate-600 mt-4">Carregando atendimentos...</p>
          </div>
        ) : atendimentos.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="w-16 h-16 mx-auto text-slate-300 mb-4" />
            <h3 className="text-lg font-medium text-slate-900">Nenhum atendimento cadastrado</h3>
            <p className="text-slate-500 mt-2">Clique em "Novo Atendimento" para começar.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Empresa
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Ficha
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Consultor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Data Atendimento
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Término Previsto
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Horas
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Nº Demanda
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Ações
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-200">
                {atendimentos.map((atendimento) => (
                  <tr key={atendimento.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-slate-900">
                        {atendimento.empresa_nome || '-'}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {atendimento.ficha_nome || '-'}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {atendimento.consultor_nome || '-'}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-2 text-sm text-slate-600">
                        <Calendar size={14} />
                        {formatDate(atendimento.data_atendimento)}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-2 text-sm text-slate-600">
                        <Clock size={14} />
                        {formatDate(atendimento.termino_previsto)}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {atendimento.quantidade_horas ? `${atendimento.quantidade_horas}h` : '-'}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <StatusBadge status={atendimento.status} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {atendimento.numero_demanda || '-'}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex justify-end gap-2">
                        <button
                          onClick={() => handleEdit(atendimento)}
                          className="text-blue-600 hover:text-blue-900 transition-colors"
                          title="Editar"
                        >
                          <Edit size={18} />
                        </button>
                        <button
                          onClick={() => handleDelete(atendimento.id)}
                          className="text-red-600 hover:text-red-900 transition-colors"
                          title="Excluir"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default Atendimentos;
