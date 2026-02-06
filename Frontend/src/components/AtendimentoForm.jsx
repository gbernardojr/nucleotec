import React, { useState, useEffect } from 'react';
import { X, Save, Calendar, Clock, FileText, Building, User, Clipboard } from 'lucide-react';

const AtendimentoForm = ({ atendimento, onClose }) => {
  const API_URL = "http://localhost:8000/api";
  const isEditing = !!atendimento;

  // Estados do formulário
  const [formData, setFormData] = useState({
    empresa_id: '',
    ficha_id: '',
    consultor_id: '',
    data_atendimento: '',
    data_inicio: '',
    termino_previsto: '',
    quantidade_horas: '',
    status: 'Pendente',
    numero_demanda: '',
    numero_proposta: '',
    numero_movimento: ''
  });

  // Listas para selects
  const [empresas, setEmpresas] = useState([]);
  const [fichas, setFichas] = useState([]);
  const [consultores, setConsultores] = useState([]);
  const [loading, setLoading] = useState(false);

  // Carregar dados iniciais
  useEffect(() => {
    loadSelectData();
    
    if (isEditing) {
      setFormData({
        empresa_id: atendimento.id_empresa || '',
        ficha_id: atendimento.id_ficha || '',
        consultor_id: atendimento.id_consultor || '',
        data_atendimento: atendimento.data_atendimento || '',
        data_inicio: atendimento.data_inicio || '',
        termino_previsto: atendimento.termino_previsto || '',
        quantidade_horas: atendimento.quantidade_horas || '',
        status: atendimento.status || 'Pendente',
        numero_demanda: atendimento.numero_demanda || '',
        numero_proposta: atendimento.numero_proposta || '',
        numero_movimento: atendimento.numero_movimento || ''
      });
    }
  }, []);

  // Carregar empresas, fichas e consultores
  const loadSelectData = async () => {
    try {
      const [empresasRes, fichasRes, consultoresRes] = await Promise.all([
        fetch(`${API_URL}/empresas`),
        fetch(`${API_URL}/fichas`),
        fetch(`${API_URL}/consultores`)
      ]);

      const empresasData = await empresasRes.json();
      const fichasData = await fichasRes.json();
      const consultoresData = await consultoresRes.json();

      setEmpresas(empresasData);
      setFichas(fichasData);
      setConsultores(consultoresData);
    } catch (error) {
      console.error("Erro ao carregar dados:", error);
      alert("Erro ao carregar dados necessários para o formulário.");
    }
  };

  // Atualizar campo do formulário
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // Submeter formulário
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    // Validações básicas
    if (!formData.empresa_id || !formData.ficha_id || !formData.data_atendimento) {
      alert("Preencha os campos obrigatórios: Empresa, Ficha e Data do Atendimento.");
      setLoading(false);
      return;
    }

    try {
      // Preparar dados para envio
      const payload = {
        empresa_id: parseInt(formData.empresa_id),
        ficha_id: parseInt(formData.ficha_id),
        consultor_id: formData.consultor_id ? parseInt(formData.consultor_id) : null,
        data_atendimento: formData.data_atendimento,
        data_inicio: formData.data_inicio || null,
        termino_previsto: formData.termino_previsto || null,
        quantidade_horas: formData.quantidade_horas ? parseFloat(formData.quantidade_horas) : null,
        status: formData.status,
        numero_demanda: formData.numero_demanda || null,
        numero_proposta: formData.numero_proposta || null,
        numero_movimento: formData.numero_movimento || null
      };

      const url = isEditing 
        ? `${API_URL}/atendimentos/${atendimento.id}` 
        : `${API_URL}/atendimentos`;
      
      const method = isEditing ? 'PUT' : 'POST';

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        alert(isEditing ? "Atendimento atualizado com sucesso!" : "Atendimento criado com sucesso!");
        onClose();
      } else {
        const error = await response.json();
        alert(`Erro: ${error.detail}`);
      }
    } catch (error) {
      console.error("Erro ao salvar atendimento:", error);
      alert("Erro ao salvar atendimento.");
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
            {isEditing ? 'Editar Atendimento' : 'Novo Atendimento'}
          </h2>
          <p className="text-slate-600 mt-1">
            {isEditing ? 'Atualize as informações do atendimento' : 'Preencha os dados do novo atendimento'}
          </p>
        </div>
        <button
          onClick={onClose}
          className="text-slate-400 hover:text-slate-600 transition-colors"
        >
          <X size={24} />
        </button>
      </div>

      {/* Formulário */}
      <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          {/* Empresa */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Building size={16} />
              Empresa *
            </label>
            <select
              name="empresa_id"
              value={formData.empresa_id}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">Selecione uma empresa</option>
              {empresas.map(emp => (
                <option key={emp.id} value={emp.id}>
                  {emp.name || emp.razao_social}
                </option>
              ))}
            </select>
          </div>

          {/* Ficha */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Ficha *
            </label>
            <select
              name="ficha_id"
              value={formData.ficha_id}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">Selecione uma ficha</option>
              {fichas.map(ficha => (
                <option key={ficha.id} value={ficha.id}>
                  {ficha.codigo} - {ficha.nome}
                </option>
              ))}
            </select>
          </div>

          {/* Consultor */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <User size={16} />
              Consultor
            </label>
            <select
              name="consultor_id"
              value={formData.consultor_id}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">Selecione um consultor (opcional)</option>
              {consultores.map(cons => (
                <option key={cons.id} value={cons.id}>
                  {cons.nome}
                </option>
              ))}
            </select>
          </div>

          {/* Status */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Clipboard size={16} />
              Status *
            </label>
            <select
              name="status"
              value={formData.status}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="Pendente">Pendente</option>
              <option value="Executado">Executado</option>
              <option value="Rejeitado">Rejeitado</option>
            </select>
          </div>

          {/* Data do Atendimento */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Calendar size={16} />
              Data do Atendimento *
            </label>
            <input
              type="date"
              name="data_atendimento"
              value={formData.data_atendimento}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Data de Início */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Calendar size={16} />
              Data de Início
            </label>
            <input
              type="date"
              name="data_inicio"
              value={formData.data_inicio}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Término Previsto */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Clock size={16} />
              Término Previsto
            </label>
            <input
              type="date"
              name="termino_previsto"
              value={formData.termino_previsto}
              onChange={handleChange}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Quantidade de Horas */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <Clock size={16} />
              Quantidade de Horas
            </label>
            <input
              type="number"
              step="0.01"
              name="quantidade_horas"
              value={formData.quantidade_horas}
              onChange={handleChange}
              placeholder="Ex: 8.5"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Número da Demanda */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Número da Demanda
            </label>
            <input
              type="text"
              name="numero_demanda"
              value={formData.numero_demanda}
              onChange={handleChange}
              placeholder="Ex: DEM-2024-001"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Número da Proposta */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Número da Proposta
            </label>
            <input
              type="text"
              name="numero_proposta"
              value={formData.numero_proposta}
              onChange={handleChange}
              placeholder="Ex: PROP-2024-001"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Número do Movimento */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
              <FileText size={16} />
              Número do Movimento
            </label>
            <input
              type="text"
              name="numero_movimento"
              value={formData.numero_movimento}
              onChange={handleChange}
              placeholder="Ex: MOV-2024-001"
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

export default AtendimentoForm;
