import React from 'react';
import { LayoutDashboard, Users, FileText, Briefcase, Table, ClipboardList } from 'lucide-react';

const Sidebar = ({ activeTab, setActiveTab, isOpen, setIsOpen }) => {
  // Lista de itens do menu
  const menuItems = [
    { id: 'home', label: 'Visão Geral', icon: LayoutDashboard },
    { id: 'empresa', label: 'Empresas', icon: Briefcase },
    { id: 'consultor', label: 'Consultores', icon: Users },
    { id: 'ficha', label: 'Fichas Técnicas', icon: FileText },
    { id: 'atendimento', label: 'Atendimentos', icon: FileText },
    { id: 'atividades', label: 'Apontamentos', icon: ClipboardList }, // NOVO ITEM
    { id: 'relatorio', label: 'Relatório Matriz', icon: Table },
  ];

  return (
    <>
      {/* Fundo escuro para celular (Mobile Overlay) */}
      <div 
        className={`fixed inset-0 z-20 bg-black/50 transition-opacity lg:hidden ${isOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'}`}
        onClick={() => setIsOpen(false)}
      />

      {/* Barra Lateral */}
      <aside className={`fixed inset-y-0 left-0 z-30 w-64 bg-slate-900 text-white transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0 ${isOpen ? 'translate-x-0' : '-translate-x-full'}`}>
        
        {/* Logo */}
        <div className="flex items-center justify-center h-16 bg-slate-800 shadow-md">
          <h1 className="text-xl font-bold tracking-wider">Nucleo<span className="text-orange-500">Tec</span></h1>
        </div>

        {/* Navegação */}
        <div className="p-4 overflow-y-auto h-[calc(100%-4rem)]">
          <nav className="space-y-1">
            {menuItems.map((item) => (
              <button
                key={item.id}
                onClick={() => { setActiveTab(item.id); setIsOpen(false); }}
                className={`flex items-center w-full px-4 py-3 text-sm font-medium rounded-lg transition-colors group ${
                  activeTab === item.id 
                    ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/30' 
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`}
              >
                <item.icon className={`w-5 h-5 mr-3 ${activeTab === item.id ? 'text-white' : 'text-slate-500 group-hover:text-white'}`} />
                {item.label}
              </button>
            ))}
          </nav>

          {/* Botão Sair (Fixo no final da lista) */}
          <div className="mt-8 border-t border-slate-800 pt-4">
             <button className="flex items-center w-full px-4 py-3 text-sm font-medium text-red-400 hover:bg-slate-800 hover:text-red-300 rounded-lg transition-colors">
               <span className="w-5 h-5 mr-3">🚪</span> Sair do Sistema
             </button>
          </div>
        </div>
      </aside>
    </>
  );
};

export default Sidebar;