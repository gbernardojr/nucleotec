import React, { useState } from 'react';
import { User, Lock, MapPin, Phone } from 'lucide-react';

const ConsultorForm = () => {
  const [consultor, setConsultor] = useState({
    nome: '', cpf: '', rg: '', dataNascimento: '',
    email: '', telefone: '', celular: '',
    cep: '', endereco: '', numero: '', cidade: '', uf: '',
    especialidade: '', registroProfissional: '', // Ex: CREA, CRM
    senha: '', confirmarSenha: '',
    status: 'Ativo'
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setConsultor({ ...consultor, [name]: value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Validação simples de senha
    if (consultor.senha !== consultor.confirmarSenha) {
      alert("As senhas não conferem!");
      return;
    }
    console.log("Consultor Cadastrado:", consultor);
    alert("Consultor salvo com sucesso!");
  };

  return (
    <div className="bg-white p-8 rounded-lg shadow-lg max-w-5xl mx-auto">
      <div className="flex items-center gap-3 mb-6 border-b pb-4">
        <div className="bg-purple-100 p-2 rounded-full text-purple-600">
          <User size={28} />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Cadastro de Consultor</h2>
          <p className="text-sm text-gray-500">Registre os profissionais que utilizarão o sistema</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-4 gap-6">
        
        {/* --- DADOS PESSOAIS --- */}
        <div className="col-span-full text-purple-800 font-semibold text-sm uppercase tracking-wide mt-2">Dados Pessoais</div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700">Nome Completo</label>
          <input type="text" name="nome" value={consultor.nome} onChange={handleChange} className="w-full border p-2 rounded focus:ring-2 focus:ring-purple-500 outline-none" required />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">CPF</label>
          <input type="text" name="cpf" value={consultor.cpf} onChange={handleChange} className="w-full border p-2 rounded" placeholder="000.000.000-00" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Data de Nasc.</label>
          <input type="date" name="dataNascimento" value={consultor.dataNascimento} onChange={handleChange} className="w-full border p-2 rounded" />
        </div>

        {/* --- DADOS PROFISSIONAIS --- */}
        <div className="col-span-full text-purple-800 font-semibold text-sm uppercase tracking-wide mt-4 border-t pt-4">Dados Profissionais</div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700">Especialidade / Cargo</label>
          <select name="especialidade" value={consultor.especialidade} onChange={handleChange} className="w-full border p-2 rounded bg-white">
            <option value="">Selecione...</option>
            <option value="TecnicoSeguranca">Técnico em Segurança do Trabalho</option>
            <option value="Engenheiro">Engenheiro</option>
            <option value="Medico">Médico do Trabalho</option>
            <option value="ConsultorAmbiental">Consultor Ambiental</option>
            <option value="Assistente">Assistente Administrativo</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Registro (CREA/MTE)</label>
          <input type="text" name="registroProfissional" value={consultor.registroProfissional} onChange={handleChange} className="w-full border p-2 rounded" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Status</label>
          <select name="status" value={consultor.status} onChange={handleChange} className="w-full border p-2 rounded bg-white">
            <option value="Ativo">Ativo</option>
            <option value="Ferias">Férias</option>
            <option value="Inativo">Inativo</option>
          </select>
        </div>

        {/* --- CONTATO --- */}
        <div className="col-span-full text-purple-800 font-semibold text-sm uppercase tracking-wide mt-4 border-t pt-4">Contato & Endereço</div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700">E-mail Profissional</label>
          <input type="email" name="email" value={consultor.email} onChange={handleChange} className="w-full border p-2 rounded" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Celular / WhatsApp</label>
          <input type="tel" name="celular" value={consultor.celular} onChange={handleChange} className="w-full border p-2 rounded" />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Cidade / UF (Base)</label>
          <input type="text" name="cidade" value={consultor.cidade} onChange={handleChange} className="w-full border p-2 rounded" placeholder="Ex: São Paulo - SP" />
        </div>

        {/* --- ACESSO AO SISTEMA --- */}
        <div className="col-span-full text-purple-800 font-semibold text-sm uppercase tracking-wide mt-4 border-t pt-4 flex items-center gap-2">
          <Lock size={16} /> Acesso ao Sistema
        </div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700">Definir Senha</label>
          <input type="password" name="senha" value={consultor.senha} onChange={handleChange} className="w-full border p-2 rounded bg-gray-50" />
        </div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-gray-700">Confirmar Senha</label>
          <input type="password" name="confirmarSenha" value={consultor.confirmarSenha} onChange={handleChange} className="w-full border p-2 rounded bg-gray-50" />
        </div>

        {/* --- BOTOES --- */}
        <div className="col-span-full mt-6 flex justify-end gap-4 border-t pt-6">
          <button type="button" className="px-6 py-2 border border-gray-300 rounded text-gray-700 hover:bg-gray-100 transition">
            Limpar
          </button>
          <button type="submit" className="bg-purple-600 text-white px-8 py-2 rounded font-semibold hover:bg-purple-700 transition shadow-md">
            Cadastrar Consultor
          </button>
        </div>

      </form>
    </div>
  );
};

export default ConsultorForm;