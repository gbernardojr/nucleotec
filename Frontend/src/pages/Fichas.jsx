import React, { useState, useEffect } from 'react';
import { Plus, Edit, Trash2, FileText } from 'lucide-react';
import FichaForm from '../components/FichaForm';

const Fichas = () => {
  const [fichas, setFichas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingFicha, setEditingFicha] = useState(null);

  const API_URL = "http://localhost:5000/api";

  // Carregar fichas
  const loadFichas = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_URL}/fichas`);
      const data = await response.json();
      setFichas(data);
    } catch (error) {
      console.error("Erro ao carregar fichas:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFichas();
  }, []);

  // Excluir ficha
  const handleDelete = async (id) => {
    if (!confirm("Deseja realmente excluir esta ficha? Isso pode afetar atendimentos vinculados.")) return;

    try {
      const response = await fetch(`${API_URL}/fichas/${id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        alert("Ficha excluída com sucesso!");
        loadFichas();
      } else {
        const error = await response.json();
        alert(`Erro: ${error.detail}`);
      }
    } catch (error) {
      console.error("Erro ao excluir ficha:", error);
      alert("Erro ao excluir ficha.");
    }
  };

  // Abrir formulário para edição
  const handleEdit = (ficha) => {
    setEditingFicha(ficha);
    setShowForm(true);
  };

  // Abrir formulário para nova ficha
  const handleNew = () => {
    setEditingFicha(null);
    setShowForm(true);
  };

  // Fechar formulário e recarregar lista
  const handleFormClose = () => {
    setShowForm(false);
    setEditingFicha(null);
    loadFichas();
  };

  if (showForm) {
    return (
      <FichaForm 
        ficha={editingFicha} 
        onClose={handleFormClose} 
      />
    );
  }

  return (
    <div className="space-y-6">
      {/* Cabeçalho */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Gestão de Fichas</h2>
          <p className="text-slate-600 mt-1">Crie e gerencie as fichas técnicas de atendimento</p>
        </div>
        <button
          onClick={handleNew}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
        >
          <Plus size={20} />
          Nova Ficha
        </button>
      </div>

      {/* Tabela */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        {loading ? (
          <div className="p-12 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-slate-600 mt-4">Carregando fichas...</p>
          </div>
        ) : fichas.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="w-16 h-16 mx-auto text-slate-300 mb-4" />
            <h3 className="text-lg font-medium text-slate-900">Nenhuma ficha cadastrada</h3>
            <p className="text-slate-500 mt-2">Clique em "Nova Ficha" para começar.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Código
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Nome da Ficha
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Horas ME
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Horas EPP
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Ações
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-200">
                {fichas.map((ficha) => (
                  <tr key={ficha.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-slate-900">
                        {ficha.codigo}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {ficha.nome}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {ficha.horas_me}h
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-slate-600">
                        {ficha.horas_epp}h
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex justify-end gap-2">
                        <button
                          onClick={() => handleEdit(ficha)}
                          className="text-blue-600 hover:text-blue-900 transition-colors"
                          title="Alterar"
                        >
                          <Edit size={18} />
                        </button>
                        <button
                          onClick={() => handleDelete(ficha.id)}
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

export default Fichas;
