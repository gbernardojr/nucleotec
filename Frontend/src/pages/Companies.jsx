import React from 'react';
import { Briefcase } from 'lucide-react';
// Aqui você importaria api.getEmpresas() no futuro

const Companies = () => {
  return (
    <div className="bg-white p-12 rounded-xl text-center border border-dashed border-slate-300">
      <Briefcase className="w-16 h-16 mx-auto text-slate-300 mb-4" />
      <h3 className="text-lg font-medium text-slate-900">Módulo de Empresas</h3>
      <p className="text-slate-500 mt-2">Aqui será implementada a tabela de gestão de empresas.</p>
    </div>
  );
};

export default Companies;