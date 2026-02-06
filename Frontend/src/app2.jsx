import React, { useState, useEffect } from 'react';
import { 
  LayoutDashboard, Building2, FileText, Users, Settings, LogOut, Menu, X, Loader2, 
  TrendingUp, TrendingDown, Minus, Search, Plus, MoreVertical, Bell, AlertCircle, 
  Code, Check, Briefcase, MapPin, User, Phone
} from 'lucide-react';

// --- CONFIGURAÇÃO DA API ---
const API_URL = "http://127.0.0.1:8000/api";

const api = {
  getStats: async () => {
    const res = await fetch(`${API_URL}/dashboard/stats`);
    if (!res.ok) throw new Error('Falha stats');
    return await res.json();
  },
  getMatrix: async () => {
    const res = await fetch(`${API_URL}/dashboard/matrix`);
    if (!res.ok) throw new Error('Falha matrix');
    return await res.json();
  },
  getCompanies: async () => {
    const res = await fetch(`${API_URL}/empresas`);
    if (!res.ok) throw new Error('Falha empresas');
    return await res.json();
  },
  createCompany: async (data) => {
    const res = await fetch(`${API_URL}/empresas`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      throw new Error(errorData.detail || 'Falha ao criar empresa');
    }
    return await res.json();
  }
};

// --- COMPONENTES UI ---

const Modal = ({ isOpen, onClose, title, children }) => {
  if (!isOpen) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div 
        className="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity" 
        onClick={onClose}
      ></div>
      <div className="relative bg-white rounded-xl shadow-2xl w-full max-w-3xl max-h-[90vh] overflow-y-auto p-6 transform transition-all animate-fade-in z-10">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-slate-600 transition-colors">
          <X className="w-5 h-5" />
        </button>
        <h3 className="text-xl font-bold text-slate-900 mb-6 border-b border-slate-100 pb-2">{title}</h3>
        {children}
      </div>
    </div>
  );
};

const ErrorMessage = ({ message, onRetry }) => (
  <div className="flex flex-col items-center justify-center p-8 text-center bg-red-50 rounded-xl border border-red-100 my-4">
    <AlertCircle className="w-8 h-8 text-red-600 mb-3" />
    <p className="text-red-700 mb-4 text-sm">{message}</p>
    <button onClick={onRetry} className="px-4 py-2 bg-white border border-red-200 text-red-700 rounded-lg text-sm font-medium hover:bg-red-50">
      Tentar Novamente
    </button>
  </div>
);

const StatCard = ({ stat }) => {
  const getTrendIcon = (trend) => trend === 'up' ? <TrendingUp className="w-4 h-4 text-green-500"/> : trend === 'down' ? <TrendingDown className="w-4 h-4 text-red-500"/> : <Minus className="w-4 h-4 text-slate-400"/>;
  const getTrendColor = (trend) => trend === 'up' ? 'text-green-600 bg-green-50' : trend === 'down' ? 'text-red-600 bg-red-50' : 'text-slate-600 bg-slate-50';
  
  return (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start">
        <div><p className="text-sm font-medium text-slate-500">{stat.title}</p><h3 className="text-2xl font-bold text-slate-800 mt-2">{stat.value}</h3></div>
        <div className={`p-2 rounded-lg ${getTrendColor(stat.trend)} bg-opacity-50`}>{getTrendIcon(stat.trend)}</div>
      </div>
      <div className="mt-4 flex items-center text-xs">
        <span className={`font-medium ${stat.trend === 'up' ? 'text-green-600' : stat.trend === 'down' ? 'text-red-600' : 'text-slate-500'}`}>
          {stat.change}
        </span>
        <span className="text-slate-400 ml-2">vs. mês anterior</span>
      </div>
    </div>
  );
};

const StatusBadge = ({ status }) => {
  const styles = { concluido: "bg-green-100 text-green-800 border-green-200", pendente: "bg-slate-100 text-slate-500 border-slate-200", rejeitado: "bg-red-100 text-red-800 border-red-200", Ativo: "bg-green-100 text-green-800 border-green-200" };
  const s = status ? status.toLowerCase() : 'pendente';
  return <span className={`px-2.5 py-1 rounded-full text-xs font-medium border ${styles[s] || styles.pendente} whitespace-nowrap`}>{status}</span>;
};

// CORREÇÃO: InputGroup movido para fora do componente CompaniesPage para evitar perda de foco
const InputGroup = ({ label, name, value, onChange, type = "text", required = false, width = "col-span-1", placeholder = "" }) => (
  <div className={width}>
    <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">
      {label} {required && <span className="text-red-500">*</span>}
    </label>
    <input 
      type={type} 
      name={name}
      required={required}
      className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all text-sm placeholder:text-slate-400"
      placeholder={placeholder}
      value={value}
      onChange={onChange}
    />
  </div>
);

// --- PÁGINAS ---

const CompaniesPage = () => {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const initialFormState = {
    cnpj: '', razao_social: '', nome_fantasia: '', cnes: '',
    endereco: '', bairro: '', cidade: '', estado: '', cep: '',
    email: '', telefone: '',
    responsavel_nome: '', responsavel_cpf: '', responsavel_rg: '', 
    responsavel_estado_civil: '', responsavel_nascimento: '',
    indicacao_consultor: ''
  };
  const [formData, setFormData] = useState(initialFormState);

  const fetchCompanies = async () => {
    setLoading(true); setError(null);
    try {
      const data = await api.getCompanies();
      setCompanies(data);
    } catch (err) {
      setError("Erro ao carregar empresas. O backend pode estar offline.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchCompanies(); }, []);

  // Handler genérico para inputs
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const payload = { ...formData };
      if (!payload.responsavel_nascimento) delete payload.responsavel_nascimento;

      await api.createCompany(payload);
      setIsModalOpen(false);
      setFormData(initialFormState);
      fetchCompanies(); 
      alert("Empresa cadastrada com sucesso!");
    } catch (err) {
      alert(`Erro: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading && !companies.length) return <div className="flex h-96 items-center justify-center"><Loader2 className="animate-spin text-blue-600 w-10 h-10"/></div>;
  if (error) return <ErrorMessage message={error} onRetry={fetchCompanies} />;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Empresas</h1>
          <p className="text-slate-500 mt-1">Gerencie a base cadastral completa</p>
        </div>
        <button 
          onClick={() => setIsModalOpen(true)}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 flex items-center gap-2 text-sm font-medium transition-colors shadow-sm shadow-blue-200"
        >
          <Plus className="w-4 h-4" /> Adicionar Empresa
        </button>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50/50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">Empresa / Fantasia</th>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">CNPJ</th>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">Localização</th>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">Responsável</th>
                <th className="px-6 py-4 font-semibold whitespace-nowrap text-center">Projetos</th>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">Status</th>
                <th className="px-6 py-4 font-semibold text-right">Ações</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {companies.map((company) => (
                <tr key={company.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="px-6 py-4">
                    <div className="font-medium text-slate-900">{company.name}</div>
                    <div className="text-xs text-slate-500">Saúde</div>
                  </td>
                  <td className="px-6 py-4 text-slate-600 font-mono text-xs whitespace-nowrap">{company.cnpj || '-'}</td>
                  <td className="px-6 py-4 text-slate-600 whitespace-nowrap">{company.cidade || '-'}</td>
                  <td className="px-6 py-4 text-slate-600 whitespace-nowrap">{company.contact}</td>
                  <td className="px-6 py-4 text-slate-600 text-center">{company.projects}</td>
                  <td className="px-6 py-4 whitespace-nowrap"><StatusBadge status={company.status} /></td>
                  <td className="px-6 py-4 text-right">
                    <button className="p-1 rounded-md hover:bg-slate-100 text-slate-400 hover:text-blue-600 transition-colors">
                      <MoreVertical className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
              {companies.length === 0 && (
                 <tr>
                    <td colSpan="7" className="p-12 text-center text-slate-500">
                       Nenhuma empresa cadastrada. Clique em "Adicionar Empresa".
                    </td>
                 </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Cadastro Completo de Empresa">
        <form onSubmit={handleCreate} className="space-y-6">
          
          <div>
            <div className="flex items-center gap-2 mb-3 pb-1 border-b border-slate-100">
              <Building2 className="w-4 h-4 text-blue-600" />
              <h4 className="text-sm font-bold text-slate-700">Dados da Empresa</h4>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <InputGroup label="CNPJ" name="cnpj" required placeholder="00.000.000/0000-00" value={formData.cnpj} onChange={handleChange} />
              <InputGroup label="CNES Principal" name="cnes" value={formData.cnes} onChange={handleChange} />
              <InputGroup label="Razão Social" name="razao_social" width="col-span-2" required value={formData.razao_social} onChange={handleChange} />
              <InputGroup label="Nome Fantasia" name="nome_fantasia" width="col-span-2" value={formData.nome_fantasia} onChange={handleChange} />
            </div>
          </div>

          <div>
            <div className="flex items-center gap-2 mb-3 pb-1 border-b border-slate-100">
              <MapPin className="w-4 h-4 text-blue-600" />
              <h4 className="text-sm font-bold text-slate-700">Localização e Contato</h4>
            </div>
            <div className="grid grid-cols-6 gap-4">
              <InputGroup label="CEP" name="cep" width="col-span-2" value={formData.cep} onChange={handleChange} />
              <InputGroup label="Endereço" name="endereco" width="col-span-4" value={formData.endereco} onChange={handleChange} />
              <InputGroup label="Bairro" name="bairro" width="col-span-2" value={formData.bairro} onChange={handleChange} />
              <InputGroup label="Cidade" name="cidade" width="col-span-3" value={formData.cidade} onChange={handleChange} />
              <InputGroup label="UF" name="estado" width="col-span-1" placeholder="SP" value={formData.estado} onChange={handleChange} />
              <InputGroup label="Email" name="email" type="email" width="col-span-3" value={formData.email} onChange={handleChange} />
              <InputGroup label="Telefone" name="telefone" width="col-span-3" value={formData.telefone} onChange={handleChange} />
            </div>
          </div>

          <div>
            <div className="flex items-center gap-2 mb-3 pb-1 border-b border-slate-100">
              <User className="w-4 h-4 text-blue-600" />
              <h4 className="text-sm font-bold text-slate-700">Responsável Legal</h4>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <InputGroup label="Nome Completo" name="responsavel_nome" width="col-span-2" required value={formData.responsavel_nome} onChange={handleChange} />
              <InputGroup label="CPF" name="responsavel_cpf" value={formData.responsavel_cpf} onChange={handleChange} />
              <InputGroup label="RG" name="responsavel_rg" value={formData.responsavel_rg} onChange={handleChange} />
              <InputGroup label="Data Nascimento" name="responsavel_nascimento" type="date" value={formData.responsavel_nascimento} onChange={handleChange} />
              <InputGroup label="Estado Civil" name="responsavel_estado_civil" value={formData.responsavel_estado_civil} onChange={handleChange} />
            </div>
          </div>

          <div>
            <div className="flex items-center gap-2 mb-3 pb-1 border-b border-slate-100">
              <Briefcase className="w-4 h-4 text-blue-600" />
              <h4 className="text-sm font-bold text-slate-700">Informações Adicionais</h4>
            </div>
            <div className="grid grid-cols-1 gap-4">
              <InputGroup label="Indicado pelo Consultor" name="indicacao_consultor" value={formData.indicacao_consultor} onChange={handleChange} />
            </div>
          </div>
          
          <div className="flex gap-3 pt-4 mt-6 border-t border-slate-100">
            <button 
              type="button" 
              onClick={() => setIsModalOpen(false)}
              className="flex-1 px-4 py-2 border border-slate-200 text-slate-700 rounded-lg hover:bg-slate-50 font-medium transition-colors"
            >
              Cancelar
            </button>
            <button 
              type="submit" 
              disabled={submitting}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors flex items-center justify-center gap-2 shadow-sm shadow-blue-200 disabled:opacity-70 disabled:cursor-not-allowed"
            >
              {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
              {submitting ? 'Salvando...' : 'Salvar Cadastro'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

// --- RESTO DA APLICAÇÃO (DASHBOARD E LAYOUT) ---

const DashboardPage = () => {
  const [stats, setStats] = useState([]);
  const [matrix, setMatrix] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [s, m] = await Promise.all([api.getStats(), api.getMatrix()]);
        setStats(s); setMatrix(m);
      } catch (e) { console.error(e); } finally { setLoading(false); }
    };
    load();
  }, []);

  if (loading) return <div className="flex h-96 items-center justify-center"><Loader2 className="animate-spin text-blue-600 w-10 h-10"/></div>;

  const cols = matrix.length > 0 ? Object.keys(matrix[0]).filter(k => k!=='id' && k!=='Empresa') : [];

  return (
    <div className="space-y-8 animate-fade-in">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard de Execução</h1>
          <p className="text-slate-500 mt-1">Visão geral do progresso dos projetos</p>
        </div>
        <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium shadow-sm shadow-blue-200 flex items-center gap-2">
          <FileText className="w-4 h-4" /> Nova Exportação
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((s,i)=><StatCard key={i} stat={s}/>)}
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-white">
          <h3 className="text-lg font-bold text-slate-800">Matriz de Acompanhamento</h3>
          <div className="flex gap-2 items-center">
            <span className="w-2 h-2 rounded-full bg-green-500 inline-block"></span>
            <span className="text-xs text-slate-500">Atualizado agora</span>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50/50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold whitespace-nowrap">Empresa</th>
                {cols.map(c=><th key={c} className="px-6 py-4 font-semibold text-center whitespace-nowrap">{c}</th>)}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {matrix.map((r,i)=>(
                <tr key={i} className="hover:bg-slate-50/80 transition-colors">
                  <td className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap">{r.Empresa}</td>
                  {cols.map(c=><td key={c} className="px-6 py-4 text-center"><StatusBadge status={r[c]}/></td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

const App = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const renderContent = () => {
    if (activeTab === 'dashboard') return <DashboardPage />;
    if (activeTab === 'companies') return <CompaniesPage />;
    return <div className="flex flex-col items-center justify-center h-[60vh] text-slate-400 animate-fade-in"><Briefcase className="w-12 h-12 mb-4 text-slate-300"/><p>Módulo em desenvolvimento</p></div>;
  };

  return (
    <div className="flex min-h-screen bg-slate-50 font-sans text-slate-900">
      {/* Sidebar Overlay */}
      {isSidebarOpen && (
        <div className="fixed inset-0 bg-black/50 z-20 md:hidden backdrop-blur-sm transition-opacity" onClick={() => setIsSidebarOpen(false)}/>
      )}
      
      {/* Sidebar */}
      <div className={`fixed md:static inset-y-0 left-0 z-30 w-64 bg-slate-900 text-slate-300 flex flex-col transform transition-transform duration-300 ${isSidebarOpen?'translate-x-0':'-translate-x-full md:translate-x-0'} shadow-xl md:shadow-none`}>
        <div className="p-6 flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center gap-3"><div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold shadow-lg shadow-blue-900/50">N</div><span className="text-white font-bold text-lg tracking-wide">Nexus</span></div>
          <button className="md:hidden text-slate-400 hover:text-white" onClick={()=>setIsSidebarOpen(false)}><X className="w-5 h-5"/></button>
        </div>
        <nav className="flex-1 px-4 py-6 space-y-1">
          {[
            {id:'dashboard',icon:LayoutDashboard,l:'Dashboard'},{id:'companies',icon:Building2,l:'Empresas'},
            {id:'reports',icon:FileText,l:'Relatórios'},{id:'users',icon:Users,l:'Usuários'},{id:'settings',icon:Settings,l:'Configurações'}
          ].map(i => (
            <button key={i.id} onClick={()=>{setActiveTab(i.id);setIsSidebarOpen(false)}} className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${activeTab===i.id?'bg-blue-600 text-white shadow-lg shadow-blue-900/20 translate-x-1':'hover:bg-slate-800 text-slate-400 hover:text-slate-100 hover:translate-x-1'}`}>
              <i.icon className="w-5 h-5"/><span>{i.l}</span>
            </button>
          ))}
        </nav>
        <div className="p-4 border-t border-slate-800 bg-slate-900">
           <button className="w-full flex items-center gap-3 px-3 py-2 text-slate-400 hover:text-red-400 hover:bg-slate-800 rounded-lg transition-all group">
             <LogOut className="w-5 h-5 group-hover:text-red-400 transition-colors" />
             <span className="font-medium text-sm">Sair</span>
           </button>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 transition-all duration-300">
        <header className="bg-white border-b border-slate-200 sticky top-0 z-10 px-6 py-3 flex items-center justify-between md:justify-end shadow-sm">
          <button className="md:hidden p-2 -ml-2 text-slate-500 hover:bg-slate-100 rounded-lg" onClick={()=>setIsSidebarOpen(true)}><Menu className="w-6 h-6"/></button>
          <div className="flex items-center gap-4">
            <button className="p-2 text-slate-400 hover:bg-slate-50 hover:text-slate-600 rounded-full relative transition-colors">
               <Bell className="w-5 h-5" />
               <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border border-white ring-1 ring-white"></span>
            </button>
            <div className="flex items-center gap-3 pl-4 border-l border-slate-100">
               <div className="text-right hidden sm:block">
                  <p className="text-sm font-medium text-slate-700">João Consultor</p>
                  <p className="text-xs text-slate-500">Administrador</p>
               </div>
               <div className="h-9 w-9 rounded-full bg-blue-100 border border-blue-200 flex items-center justify-center text-blue-700 font-bold text-sm shadow-sm">JC</div>
            </div>
          </div>
        </header>
        <main className="flex-1 p-6 md:p-8 overflow-y-auto">{renderContent()}</main>
      </div>
    </div>
  );
};

export default App;