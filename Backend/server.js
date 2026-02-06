const express = require('express');
const mysql = require('mysql2');
const cors = require('cors');
const bodyParser = require('body-parser');
require('dotenv').config(); // Carrega as variáveis do .env

const app = express();
app.use(cors());
app.use(bodyParser.json());

// --- CONEXÃO COM O BANCO ---
const db = mysql.createPool({
  host: process.env.DB_HOST,      // Lê do .env
  user: process.env.DB_USER,      // Lê do .env
  password: process.env.DB_PASSWORD, // Lê do .env
  database: process.env.DB_NAME,  // Lê do .env
  port: process.env.DB_PORT || 3306,
  waitForConnections: true,
  connectionLimit: 10,
  queueLimit: 0
});

// Teste de conexão ao iniciar
db.getConnection((err, connection) => {
  if (err) {
    console.error("❌ ERRO CRÍTICO: Não foi possível conectar ao MySQL.");
    console.error(`Tentando conectar em: ${process.env.DB_HOST}:${process.env.DB_PORT}`);
    console.error(`Erro detalhado: ${err.message}`);
  } else {
    console.log(`✅ Conectado com sucesso ao MySQL em ${process.env.DB_HOST}!`);
    connection.release();
  }
});

// --- ROTA: LISTAR (GET) ---
app.get('/empresas', (req, res) => {
  const sql = "SELECT * FROM empresas ORDER BY id DESC";
  db.query(sql, (err, result) => {
    if (err) {
      console.error(err);
      return res.status(500).json({ error: "Erro ao buscar dados." });
    }
    res.json(result);
  });
});

// --- ROTA: CADASTRAR (POST) ---
app.post('/empresas', (req, res) => {
  const {
    cnpj, razao_social, nome_fantasia, cnes, endereco, bairro, cidade, estado, cep,
    responsavel_nome, responsavel_cpf, responsavel_rg, responsavel_estado_civil,
    responsavel_nascimento, email, telefone, indicacao_consultor, status
  } = req.body;

  const sql = `
    INSERT INTO empresas (
      cnpj, razao_social, nome_fantasia, cnes, endereco, bairro, cidade, estado, cep,
      responsavel_nome, responsavel_cpf, responsavel_rg, responsavel_estado_civil,
      responsavel_nascimento, email, telefone, indicacao_consultor, status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `;

  // Se a data vier vazia, envia NULL para o banco
  const dataNasc = responsavel_nascimento ? responsavel_nascimento : null;

  const values = [
    cnpj, razao_social, nome_fantasia, cnes, endereco, bairro, cidade, estado, cep,
    responsavel_nome, responsavel_cpf, responsavel_rg, responsavel_estado_civil,
    dataNasc, email, telefone, indicacao_consultor, status
  ];

  db.query(sql, values, (err, result) => {
    if (err) {
      console.error("Erro no INSERT:", err);
      return res.status(500).json({ error: "Erro ao cadastrar empresa." });
    }
    res.status(201).json({ message: "Sucesso!", id: result.insertId });
  });
});

// --- ROTA: ATUALIZAR (PUT) ---
app.put('/empresas/:id', (req, res) => {
  const { id } = req.params;
  const {
    cnpj, razao_social, nome_fantasia, cnes, endereco, bairro, cidade, estado, cep,
    responsavel_nome, responsavel_cpf, responsavel_rg, responsavel_estado_civil,
    responsavel_nascimento, email, telefone, indicacao_consultor, status
  } = req.body;

  const sql = `
    UPDATE empresas SET
      cnpj=?, razao_social=?, nome_fantasia=?, cnes=?, endereco=?, bairro=?, cidade=?, estado=?, cep=?,
      responsavel_nome=?, responsavel_cpf=?, responsavel_rg=?, responsavel_estado_civil=?,
      responsavel_nascimento=?, email=?, telefone=?, indicacao_consultor=?, status=?
    WHERE id = ?
  `;

  const dataNasc = responsavel_nascimento ? responsavel_nascimento : null;

  const values = [
    cnpj, razao_social, nome_fantasia, cnes, endereco, bairro, cidade, estado, cep,
    responsavel_nome, responsavel_cpf, responsavel_rg, responsavel_estado_civil,
    dataNasc, email, telefone, indicacao_consultor, status,
    id
  ];

  db.query(sql, values, (err, result) => {
    if (err) {
      console.error("Erro no UPDATE:", err);
      return res.status(500).json({ error: "Erro ao atualizar." });
    }
    res.json({ message: "Atualizado com sucesso." });
  });
});

// --- ROTA: EXCLUIR (DELETE) ---
app.delete('/empresas/:id', (req, res) => {
  const { id } = req.params;
  db.query("DELETE FROM empresas WHERE id = ?", [id], (err, result) => {
    if (err) return res.status(500).json({ error: "Erro ao excluir." });
    res.json({ message: "Excluído com sucesso." });
  });
});

// --- INICIAR ---
const PORT = 3001;
app.listen(PORT, () => {
  console.log(`🚀 Servidor rodando na porta ${PORT}`);
});