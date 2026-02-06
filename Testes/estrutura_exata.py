# estrutura_exata_corrigida.py
import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

print("=== ESTRUTURA REAL DA TABELA 'empresas' ===\n")

try:
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "10.110.132.11"),
        user=os.getenv("DB_USER", "admin"),
        password=os.getenv("DB_PASSWORD", "Admin@123"),
        database=os.getenv("DB_NAME", "consultoria_db"),
        charset='utf8mb4'  # Adiciona charset
    )
    
    cursor = conn.cursor()
    
    # 1. Obter estrutura EXATA (método seguro)
    cursor.execute("DESCRIBE empresas")
    colunas = cursor.fetchall()
    
    print("📋 COLUNAS DA TABELA (EXATAMENTE COMO ESTÃO NO BANCO):")
    print("-" * 80)
    
    for i, col in enumerate(colunas, 1):
        # Converte bytes para string se necessário
        def safe_str(val):
            if isinstance(val, bytes):
                return val.decode('utf-8', errors='ignore')
            return str(val)
        
        nome = safe_str(col[0])
        tipo = safe_str(col[1])
        nulo = safe_str(col[2])
        chave = safe_str(col[3])
        padrao = safe_str(col[4]) if col[4] is not None else "NULL"
        extra = safe_str(col[5]) if col[5] else ""
        
        print(f"{i:2}. {nome:25} | Tipo: {tipo:20} | Nulo: {nulo:4} | Chave: {chave:8}")
    
    # 2. Ver dados reais
    cursor.execute("SELECT COUNT(*) FROM empresas")
    total = cursor.fetchone()[0]
    print(f"\n📊 TOTAL DE REGISTROS: {total}")
    
    if total > 0:
        print("\n🔍 NOMES DAS COLUNAS:")
        cursor.execute("SHOW COLUMNS FROM empresas")
        nomes_colunas = []
        for col in cursor.fetchall():
            nome = col[0]
            if isinstance(nome, bytes):
                nome = nome.decode('utf-8', errors='ignore')
            nomes_colunas.append(nome)
        
        print(f"   {', '.join(nomes_colunas)}")
        
        print("\n🔍 AMOSTRA DE DADOS (3 primeiros registros):")
        cursor.execute("SELECT * FROM empresas LIMIT 3")
        registros = cursor.fetchall()
        
        for i, registro in enumerate(registros, 1):
            print(f"\n  --- Registro {i} ---")
            for j, valor in enumerate(registro):
                if j < len(nomes_colunas):
                    nome_col = nomes_colunas[j]
                    if valor is not None:
                        # Converte valor para string
                        if isinstance(valor, bytes):
                            valor_str = valor.decode('utf-8', errors='ignore')
                        else:
                            valor_str = str(valor)
                        
                        # Limita tamanho se for muito longo
                        if len(valor_str) > 50:
                            valor_str = valor_str[:47] + "..."
                        
                        print(f"    {nome_col:25}: {valor_str}")
    
    # 3. Versão SIMPLES para copiar/colar
    print("\n" + "="*80)
    print("📝 LISTA SIMPLES DAS COLUNAS (para models.py):")
    print("="*80)
    
    cursor.execute("DESCRIBE empresas")
    colunas_simples = []
    for col in cursor.fetchall():
        nome = col[0]
        if isinstance(nome, bytes):
            nome = nome.decode('utf-8', errors='ignore')
        colunas_simples.append(nome)
    
    print("\nCOLUNAS = [")
    for nome in colunas_simples:
        print(f"    '{nome}',")
    print("]")
    
    # 4. Gerar código do models.py automaticamente
    print("\n" + "="*80)
    print("🤖 CÓDIGO PARA models.py (Empresa class):")
    print("="*80)
    
    print("""
class Empresa(db.Model):
    __tablename__ = 'empresas'
    __table_args__ = {'extend_existing': True}
    
    # Colunas (ajuste os tipos conforme necessário)""")
    
    cursor.execute("DESCRIBE empresas")
    for col in cursor.fetchall():
        nome = col[0]
        if isinstance(nome, bytes):
            nome = nome.decode('utf-8', errors='ignore')
        
        tipo = col[1]
        if isinstance(tipo, bytes):
            tipo = tipo.decode('utf-8', errors='ignore')
        
        nulo = col[2]
        if isinstance(nulo, bytes):
            nulo = nulo.decode('utf-8', errors='ignore')
        
        # Mapeia tipos MySQL para SQLAlchemy
        tipo_sqlalchemy = "db.String"
        tipo_param = ""
        
        if "int" in tipo.lower():
            tipo_sqlalchemy = "db.Integer"
        elif "varchar" in tipo.lower():
            # Extrai tamanho: varchar(255) -> 255
            import re
            match = re.search(r'\((\d+)\)', tipo)
            if match:
                tipo_param = f"({match.group(1)})"
        elif "date" in tipo.lower() or "datetime" in tipo.lower():
            tipo_sqlalchemy = "db.Date"
        elif "decimal" in tipo.lower() or "numeric" in tipo.lower():
            tipo_sqlalchemy = "db.Numeric"
            # Extrai precisão: decimal(10,2) -> (10, 2)
            import re
            match = re.search(r'\((\d+),(\d+)\)', tipo)
            if match:
                tipo_param = f"({match.group(1)}, {match.group(2)})"
        elif "float" in tipo.lower() or "double" in tipo.lower():
            tipo_sqlalchemy = "db.Float"
        elif "text" in tipo.lower():
            tipo_sqlalchemy = "db.Text"
        
        # Define nullable
        nullable_str = "nullable=True" if nulo == "YES" else "nullable=False"
        
        # Primary key?
        pk_str = ""
        if nome.lower() == "id":
            pk_str = "primary_key=True, index=True"
        
        # Monta linha
        params = []
        if pk_str:
            params.append(pk_str)
        if tipo_param:
            params.append(tipo_sqlalchemy + tipo_param)
        else:
            params.append(tipo_sqlalchemy)
        params.append(nullable_str)
        
        print(f"    {nome} = db.Column({', '.join(params)})")
    
    print("""    
    # Relacionamentos
    atendimentos = db.relationship("Atendimento", back_populates="empresa")""")
    
    conn.close()
    
except Exception as e:
    print(f"❌ ERRO: {e}")
    import traceback
    traceback.print_exc()