import { Briefcase, CheckCircle, Users } from 'lucide-react';

const API_URL = "http://localhost:5000/api";

export const api = {
  getStats: async () => {
    try {
      const res = await fetch(`${API_URL}/dashboard/stats`);
      const data = await res.json();
      
      // Mapper para converter string do backend em ícone do Lucide React
      const iconMap = { briefcase: Briefcase, check: CheckCircle, users: Users };
      
      return data.stats.map(s => ({ 
        ...s, 
        icon: iconMap[s.icon] || Briefcase 
      }));
    } catch (error) {
      console.error("Erro ao buscar stats:", error);
      return [];
    }
  },
  
  getMatrix: async () => {
    try {
      const res = await fetch(`${API_URL}/dashboard/matrix`);
      const json = await res.json();
      return json.data || []; 
    } catch (error) {
      console.error("Erro ao buscar matriz:", error);
      return [];
    }
  },

  getEmpresas: async () => {
    try {
      const res = await fetch(`${API_URL}/empresas`);
      return await res.json();
    } catch (error) {
      console.error("Erro ao buscar empresas:", error);
      return [];
    }
  }
};