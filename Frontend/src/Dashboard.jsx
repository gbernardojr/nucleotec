import React, { useState } from 'react';
import { Menu, X } from 'lucide-react';

// --- IMPORTAÇÃO DOS MÓDULOS ---
// Certifique-se que os arquivos existem nessas pastas
import DashboardHome from './components/DashboardHome';
import EmpresaForm from './components/EmpresaForm';       // Módulo de Empresas
import ConsultorModule from './components/ConsultorForm'; // Módulo de Consultores (Caminho corrigido)
import Fichas from './pages/Fichas';                      // Módulo de Fichas (Ou FichaModule)
import Atendimentos from './pages/Atendimentos';          // Módulo de Atendimentos
import RelatorioMatriz from './components/RelatorioMatriz'; // Relatório
import ApontamentoModule from './pages/ApontamentoModule';  // NOVO MÓDULO

// Importação da Sidebar atualizada
import Sidebar from './components/Sidebar'; 

const Dashboard = () => {
  const [activeScreen, setActiveScreen] = useState('home');
  const [isSidebarOpen, setSidebarOpen] = useState(false); // Mobile: começa fechado

  // --- LÓGICA DE RENDERIZAÇÃO ---
  const renderContent = () => {
    switch (activeScreen) {
      case 'home': 
        return <DashboardHome onChangeScreen={setActiveScreen} />;
      case 'empresa': 
        return <EmpresaForm />;
      case 'consultor': 
        return <ConsultorModule />;
      case 'ficha': 
        return <Fichas />;
      case 'atendimento':
        return <Atendimentos />;
      case 'atividades': // Rota do Novo Módulo
        return <ApontamentoModule />;
      case 'relatorio': 
        return <RelatorioMatriz />;
      default: 
        return <DashboardHome onChangeScreen={setActiveScreen} />;
    }
  };

  // --- TÍTULO DO CABEÇALHO ---
  const getHeaderTitle = () => {
    switch (activeScreen) {
      case 'home': return 'Painel de Controle';
      case 'empresa': return 'Gestão de Empresas';
      case 'consultor': return 'Gestão de Consultores';
      case 'ficha': return 'Gestão de Fichas Técnicas';
      case 'atendimento': return 'Controle de Atendimentos';
      case 'atividades': return 'Apontamento de Horas'; // Título novo
      case 'relatorio': return 'Relatório de Execução';
      default: return 'Sistema de Gestão';
    }
  };

  return (
    <div className="flex h-screen bg-gray-100 font-sans overflow-hidden">
      
      {/* Componente Sidebar */}
      <Sidebar 
        activeTab={activeScreen} 
        setActiveTab={setActiveScreen} 
        isOpen={isSidebarOpen} 
        setIsOpen={setSidebarOpen} 
      />

      {/* --- ÁREA PRINCIPAL --- */}
      <div className="flex-1 flex flex-col min-w-0">
        
        {/* Header Superior */}
        <header className="bg-white shadow-sm p-4 flex justify-between items-center h-16 shrink-0 z-10 relative">
          
          <div className="flex items-center gap-3">
            {/* Botão Menu (Mobile) */}
            <button 
              onClick={() => setSidebarOpen(!isSidebarOpen)} 
              className="p-2 hover:bg-gray-100 rounded text-gray-600 lg:hidden focus:outline-none"
            >
              {isSidebarOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
            
            <h2 className="text-xl font-bold text-gray-800 truncate">
              {getHeaderTitle()}
            </h2>
          </div>
          
          {/* Perfil do Usuário (Canto Direito) */}
          <div className="flex items-center space-x-4">
            <div className="text-right hidden sm:block">
              <p className="text-sm font-bold text-gray-800">Administrador</p>
              <p className="text-xs text-green-600 font-medium">● Online</p>
            </div>
            <div className="h-10 w-10 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold text-lg shadow-md cursor-pointer hover:bg-blue-700 transition">
              A
            </div>
          </div>
        </header>

        {/* Conteúdo Dinâmico (Com Scroll) */}
        <main className="flex-1 overflow-y-auto p-4 md:p-6 scroll-smooth bg-gray-100">
          <div className="mx-auto max-w-[1600px] animate-fade-in">
            {renderContent()}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Dashboard;