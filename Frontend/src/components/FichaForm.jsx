import React, { useState, useEffect } from 'react';
import { X, Save, FileText, Clock } from 'lucide-react';

const FichaForm = ({ ficha, onClose }) => {
  const API_URL = "http://localhost:8000/api";
  const isEditing = !!ficha;

  const [formData, setFormData] = useState({
    codigo: '',
    nome: '',
    horas_me: '',
    horas_epp: ''
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isEditing) {
      setFormData({
        codigo: ficha.codigo || '',
        nome: ficha.nome || '',
        horas_me: ficha.horas_me || '',
        horas_epp: ficha.horas_epp || ''
      });
    }
  }, [ficha, isEditing]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    // Validações básicas
    if (!formData.codigo || !formData.nome || !formData.horas_me || !formData.horas_epp) {
      alert("Preencha todos os campos obrigatórios.");
      setLoading(false);
      return;
    }

    try {
      const payload = {
        codigo: formData.codigo,
        nome: formData.nome,
        horas_me: parseFloat(formData.horas_me),
        horas_epp: parseFloat(formData.horas_epp)
      };

      const url = isEditing 
        ? `${API_URL}/fichas/${ficha.id}` 
        : `${API_URL}/fichas`;
      
      const method = isEditing ? 'PUT' : 'POST';

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        alert(isEditing ? "Ficha atualizada com sucesso!" : "Ficha criada com sucesso!");
        onClose();
      } else {
        const error = await response.json();
        alert(`Erro: ${error.detail}`);
      }
    } catch (error) {
      console.error("Erro ao salvar ficha:", error);
      alert("Erro ao salvar ficha.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Cabeçalho */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">
            {isEditing ? 'Editar Ficha' : 'Nova Ficha'}
          </h2>
          <p className="text-slate-600 mt-1">
            {isEditing ? 'Atualize as informações da ficha' : 'Preencha os dados da nova ficha'}
          </p>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="text-slate-400 hover:text-slate-600 transition-colors"
        >
          <X size={24} />
        </button>
      </div>

      {/* Formulário */}
      <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          {/* Código */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Código da Ficha *
            </label>
            <input
              type="text"
              name="codigo"
              value={formData.codigo}
              onChange={handleChange}
              required
              placeholder="Ex: F001"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Nome */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Nome da Ficha *
            </label>
            <input
              type="text"
              name="nome"
              value={formData.nome}
              onChange={handleChange}
              required
              placeholder="Ex: Diagnóstico Inicial"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Horas ME */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Clock size={16} />
              Horas para ME *
            </label>
            <input
              type="number"
              step="0.01"
              name="horas_me"
              value={formData.horas_me}
              onChange={handleChange}
              required
              placeholder="Ex: 4.0"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Horas EPP */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Clock size={16} />
              Horas para EPP *
            </label>
            <input
              type="number"
              step="0.01"
              name="horas_epp"
              value={formData.horas_epp}
              onChange={handleChange}
              required
              placeholder="Ex: 8.0"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

        </div>

        {/* Botões */}
        <div className="flex justify-end gap-3 mt-6 pt-6 border-t border-slate-200">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-slate-700 bg-slate-100 rounded-lg hover:bg-slate-200 transition-colors"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Save size={18} />
            {loading ? 'Salvando...' : (isEditing ? 'Atualizar' : 'Criar')}
          </button>
        </div>
      </form>
    </div>
  );
};

export default FichaForm;
