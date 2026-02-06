import React from 'react';

const StatCard = ({ stat }) => (
  <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-100">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-slate-500">{stat.label}</p>
        <p className="text-2xl font-bold text-slate-800 mt-1">{stat.value}</p>
      </div>
      {/* Verificação de segurança caso o ícone venha nulo */}
      {stat.icon && (
        <div className={`p-3 rounded-lg ${stat.color} bg-opacity-10`}>
          <stat.icon className={`w-6 h-6 ${stat.color.replace('bg-', 'text-')}`} />
        </div>
      )}
    </div>
  </div>
);

export default StatCard;