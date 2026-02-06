import React, { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, ArrowLeft, Building, Search, User, MapPin } from 'lucide-react';

const EmpresaModule = () => {
  // --- CONFIGURAÇÃO DA API ---
  // Alterado de 3001 para 8000 para conectar com o Python/FastAPI
  // Se suas rotas no Python tiverem prefixo (ex: /api/empresas), ajuste aqui.
  const API_URL = 'http://localhost:5000/api/empresas'; 

  // --- ESTADOS ---
  const [view, setView] = useState('list');
  const [loading, setLoading] = useState(false);
  const [listaEmpresas, setListaEmpresas] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');

  // Estado inicial
  const initialData = {
    id: null,
    cnpj: '', razao_social: '', nome_fantasia: '', cnes: '',
    endereco: '', bairro: '', cidade: '', estado: '', cep: '',
    responsavel_nome: '', responsavel_cpf: '', responsavel_rg: '',
    responsavel_estado_civil: '', responsavel_nascimento: '',
    email: '', telefone: '', indicacao_consultor: '', status: 'Ativo'
  };

  const [empresa, setEmpresa] = useState(initialData);

  // --- EFEITOS ---
  useEffect(() => {
    fetchEmpresas();
  }, []);

  // --- FUNÇÕES DE API ---
  const fetchEmpresas = async () => {
    try {
      const response = await fetch(API_URL);
      if (!response.ok) throw new Error('Falha ao buscar dados');
      
      const data = await response.json();
      
      // --- DEBUG: OLHE NO CONSOLE (F12) DO NAVEGADOR ---
      console.log("DADOS RECEBIDOS DO BACKEND:", data); 
      // ------------------------------------------------
      
      if (Array.isArray(data)) {
        setListaEmpresas(data);
      } else {
        setListaEmpresas([]);
      }
    } catch (error) {
      console.error("Erro ao buscar empresas:", error);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Tem certeza que deseja excluir esta empresa?")) return;

    try {
      await fetch(`${API_URL}/${id}`, { method: 'DELETE' });
      fetchEmpresas();
      alert("Empresa excluída!");
    } catch (error) {
      console.error("Erro ao excluir:", error);
      alert("Erro ao excluir.");
    }
  };

  // --- HANDLERS ---
  const handleChange = (e) => {
    const { name, value } = e.target;
    setEmpresa({ ...empresa, [name]: value });
  };

  const handleNew = () => {
    setEmpresa(initialData);
    setView('form');
  };

  const handleEdit = (item) => {
    // Tratamento de data (ISO para yyyy-mm-dd)
    let dataNascimento = item.responsavel_nascimento || '';
    if (dataNascimento && dataNascimento.includes('T')) {
      dataNascimento = dataNascimento.split('T')[0];
    }

    setEmpresa({
      ...item,
      responsavel_nascimento: dataNascimento
    });
    setView('form');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    // TRATAMENTO DE DADOS ANTES DE ENVIAR
    // O Python reclama se enviarmos data como string vazia "". Tem que ser null.
    const dadosParaEnviar = {
      ...empresa,
      responsavel_nascimento: empresa.responsavel_nascimento ? empresa.responsavel_nascimento : null,
      // Se houver campos numéricos que não podem ser string, converta aqui também
      // ex: numero: empresa.numero ? parseInt(empresa.numero) : null
    };

    const isEditing = !!empresa.id;
    const url = isEditing 
      ? `${API_URL}/${empresa.id}` 
      : API_URL;
    
    const method = isEditing ? 'PUT' : 'POST';

    try {
      const response = await fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(dadosParaEnviar), // Envia os dados tratados
      });

      if (response.ok) {
        alert(isEditing ? "✅ Empresa atualizada!" : "✅ Empresa cadastrada!");
        fetchEmpresas();
        setView('list');
      } else {
        // TRATAMENTO DE ERRO MELHORADO
        const errorData = await response.json().catch(() => ({}));
        
        // Se o erro for uma lista de validações (comum no FastAPI)
        if (errorData.detail && Array.isArray(errorData.detail)) {
          const mensagens = errorData.detail.map(err => 
            `• Campo '${err.loc[1]}': ${err.msg}`
          ).join('\n');
          alert(`❌ Erro de Validação:\n${mensagens}`);
        } 
        // Se for uma mensagem simples
        else {
          const msg = errorData.detail || JSON.stringify(errorData);
          alert(`❌ Erro ao salvar: ${msg}`);
        }
      }
    } catch (error) {
      console.error("Erro:", error);
      alert("❌ Erro de conexão com o servidor.");
    } finally {
      setLoading(false);
    }
  };

  // Filtragem local
  const safeList = Array.isArray(listaEmpresas) ? listaEmpresas : [];
  const filteredEmpresas = safeList.filter(item => 
    (item.razao_social && item.razao_social.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (item.nome_fantasia && item.nome_fantasia.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (item.cnpj && item.cnpj.includes(searchTerm))
  );

  // --- RENDERIZAÇÃO: LISTAGEM ---
  if (view === 'list') {
    return (
      <div className="p-6 bg-gray-50 min-h-screen">
        <div className="flex justify-between items-center mb-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
              <Building className="text-blue-600" /> Gestão de Empresas
            </h1>
            <p className="text-gray-500 text-sm">Gerencie seus cadastros (API Python: 8000)</p>
          </div>
          <button onClick={handleNew} className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 shadow-sm">
            <Plus size={18} /> Nova Empresa
          </button>
        </div>

        <div className="bg-white p-4 rounded-lg shadow-sm border border-gray-100 mb-4 flex gap-2">
          <Search className="text-gray-400" />
          <input 
            placeholder="Buscar por Razão Social, Fantasia ou CNPJ..." 
            className="w-full outline-none text-gray-600" 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left border-collapse">
            <thead className="bg-gray-50 text-gray-600 uppercase text-xs font-semibold">
              <tr>
                <th className="p-4 border-b">Empresa</th>
                <th className="p-4 border-b">CNPJ / CNES</th>
                <th className="p-4 border-b">Responsável</th>
                <th className="p-4 border-b">Status</th>
                <th className="p-4 border-b text-right">Ações</th>
              </tr>
            </thead>
            <tbody className="text-gray-700 text-sm">
              {filteredEmpresas.length === 0 ? (
                <tr><td colSpan="5" className="p-4 text-center text-gray-500">Nenhuma empresa encontrada.</td></tr>
              ) : (
                filteredEmpresas.map((item) => (
                  <tr key={item.id} className="hover:bg-blue-50 transition border-b last:border-0">
                    <td className="p-4">
                      <div className="font-bold text-gray-900">{item.nome_fantasia || item.razao_social}</div>
                      <div className="text-xs text-gray-500">{item.razao_social}</div>
                    </td>
                    <td className="p-4 font-mono text-xs">
                      <div>CNPJ: {item.cnpj}</div>
                      {item.cnes && <div className="text-gray-500">CNES: {item.cnes}</div>}
                    </td>
                    <td className="p-4">
                      {item.responsavel_nome}
                      <div className="text-xs text-gray-400">{item.telefone}</div>
                    </td>
                    <td className="p-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${item.status === 'Ativo' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                        {item.status || 'N/A'}
                      </span>
                    </td>
                    <td className="p-4 text-right">
                      <button onClick={() => handleEdit(item)} className="p-2 text-blue-600 hover:bg-blue-100 rounded mr-2" title="Editar">
                        <Edit2 size={18} />
                      </button>
                      <button onClick={() => handleDelete(item.id)} className="p-2 text-red-600 hover:bg-red-100 rounded" title="Excluir">
                        <Trash2 size={18} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  // --- RENDERIZAÇÃO: FORMULÁRIO ---
  return (
    <div className="bg-gray-50 min-h-screen p-6">
      <div className="max-w-5xl mx-auto bg-white p-8 rounded-lg shadow-md">
        
        <div className="flex items-center gap-4 mb-6 border-b pb-4">
          <button onClick={() => setView('list')} className="p-2 hover:bg-gray-100 rounded-full text-gray-600">
            <ArrowLeft size={24} />
          </button>
          <h2 className="text-2xl font-bold text-blue-800">
            {empresa.id ? 'Alterar Empresa' : 'Nova Empresa'}
          </h2>
        </div>
        
        <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          
          {/* SEÇÃO 1: EMPRESA */}
          <div className="col-span-full flex items-center gap-2 mt-2 text-blue-700 font-semibold text-sm bg-blue-50 p-2 rounded">
            <Building size={16}/> Dados da Empresa
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700">CNPJ</label>
            <input name="cnpj" value={empresa.cnpj} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" placeholder="00.000.000/0000-00" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Razão Social</label>
            <input name="razao_social" value={empresa.razao_social} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" required />
          </div>
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Nome Fantasia</label>
            <input name="nome_fantasia" value={empresa.nome_fantasia} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">CNES</label>
            <input name="cnes" value={empresa.cnes} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Status</label>
            <select name="status" value={empresa.status} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none bg-white">
              <option value="Ativo">Ativo</option>
              <option value="Inativo">Inativo</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Indicação Consultor</label>
            <input name="indicacao_consultor" value={empresa.indicacao_consultor} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          {/* SEÇÃO 2: RESPONSÁVEL */}
          <div className="col-span-full flex items-center gap-2 mt-4 text-blue-700 font-semibold text-sm bg-blue-50 p-2 rounded">
            <User size={16}/> Dados do Responsável
          </div>

          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Nome do Responsável</label>
            <input name="responsavel_nome" value={empresa.responsavel_nome} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">CPF</label>
            <input name="responsavel_cpf" value={empresa.responsavel_cpf} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">RG</label>
            <input name="responsavel_rg" value={empresa.responsavel_rg} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Estado Civil</label>
            <input name="responsavel_estado_civil" value={empresa.responsavel_estado_civil} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Data de Nascimento</label>
            <input type="date" name="responsavel_nascimento" value={empresa.responsavel_nascimento} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          {/* SEÇÃO 3: ENDEREÇO */}
          <div className="col-span-full flex items-center gap-2 mt-4 text-blue-700 font-semibold text-sm bg-blue-50 p-2 rounded">
            <MapPin size={16}/> Endereço e Contato
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">CEP</label>
            <input name="cep" value={empresa.cep} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Endereço Completo</label>
            <input name="endereco" value={empresa.endereco} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" placeholder="Rua, Número, Complemento" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Bairro</label>
            <input name="bairro" value={empresa.bairro} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Cidade</label>
            <input name="cidade" value={empresa.cidade} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Estado (UF)</label>
            <input name="estado" value={empresa.estado} onChange={handleChange} maxLength="2" className="w-full border p-2 rounded uppercase focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">E-mail</label>
            <input type="email" name="email" value={empresa.email} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Telefone</label>
            <input name="telefone" value={empresa.telefone} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none" />
          </div>

          {/* BOTÕES */}
          <div className="col-span-full mt-6 flex gap-3 border-t pt-4">
            <button 
              type="button"
              onClick={() => setView('list')}
              className="w-1/3 py-3 px-4 rounded border border-gray-300 text-gray-700 hover:bg-gray-50 font-semibold"
            >
              Cancelar
            </button>
            <button 
              type="submit" 
              disabled={loading}
              className={`w-2/3 font-bold py-3 px-4 rounded text-white transition shadow-md flex justify-center items-center gap-2 ${loading ? 'bg-gray-400' : 'bg-blue-600 hover:bg-blue-700'}`}
            >
              {loading ? 'Salvando...' : (empresa.id ? 'Atualizar Dados' : 'Salvar Empresa')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EmpresaModule;