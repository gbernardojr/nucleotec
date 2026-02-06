import React, { useState, useEffect } from 'react';
import { Loader2 } from 'lucide-react';
import { api } from '../services/api'; // Importando o serviço
import StatCard from '../components/StatCard'; // Importando componente

// Pequeno componente auxiliar local para badge
const StatusBadge = ({ status }) => {
  if (status === 'rejeitado') return <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">Rejeitado</span>;
  if (status === 'pendente') return <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-400">-</span>;
  return <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">{status}</span>;
};

const Dashboard = () => {
  const [stats, setStats] = useState([]);
  const [matrix, setMatrix] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsData, matrixData] = await Promise.all([api.getStats(), api.getMatrix()]);
        setStats(statsData);
        setMatrix(matrixData);
      } catch (error) {
        console.error("Erro ao carregar dashboard:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) return <div className="flex h-full items-center justify-center"><Loader2 className="animate-spin text-blue-600 w-8 h-8"/></div>;

  const columns = matrix.length > 0 ? Object.keys(matrix[0]).filter(k => k !== 'id' && k !== 'Empresa') : [];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, idx) => <StatCard key={idx} stat={stat} />)}
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-100 overflow-hidden">
        <div className="p-6 border-b border-slate-100">
          <h3 className="text-lg font-bold text-slate-800">Matriz de Execução</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50 border-b">
              <tr>
                <th className="px-6 py-3 font-medium">Empresa</th>
                {columns.map(col => <th key={col} className="px-6 py-3 font-medium">{col}</th>)}
              </tr>
            </thead>
            <tbody>
              {matrix.map((row, idx) => (
                <tr key={idx} className="border-b hover:bg-slate-50">
                  <td className="px-6 py-4 font-medium text-slate-900">{row.Empresa}</td>
                  {columns.map(col => (
                    <td key={col} className="px-6 py-4"><StatusBadge status={row[col]} /></td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;