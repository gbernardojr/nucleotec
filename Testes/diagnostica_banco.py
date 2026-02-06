# diagnostica_banco.py CORRIGIDO
import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

load_dotenv()

def verificar_tabela():
    print("=== VERIFICANDO ESTRUTURA DA TABELA empresas ===\n")
    
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "10.110.132.11"),
            user=os.getenv("DB_USER", "admin"),
            password=os.getenv("DB_PASSWORD", "Admin@123"),
            database=os.getenv("DB_NAME", "consultoria_db"),
            charset='utf8'  # Adiciona charset
        )
        
        cursor = connection.cursor()
        
        # 1. Verificar se tabela existe
        cursor.execute("SHOW TABLES LIKE 'empresas'")
        resultado = cursor.fetchone()
        if not resultado:
            print("❌ Tabela 'empresas' não existe!")
            
            # Mostrar todas as tabelas disponíveis
            cursor.execute("SHOW TABLES")
            tabelas = cursor.fetchall()
            print(f"\n📋 Tabelas disponíveis no banco {os.getenv('DB_NAME')}:")
            for tabela in tabelas:
                print(f"   - {tabela[0]}")
            return
        
        print("✅ Tabela 'empresas' encontrada!")
        
        # 2. Verificar estrutura da tabela
        print("\n📋 ESTRUTURA DA TABELA 'empresas':")
        cursor.execute("DESCRIBE empresas")
        colunas = cursor.fetchall()
        
        for coluna in colunas:
            # Converter bytes para string se necessário
            nome = coluna[0].decode('utf-8') if isinstance(coluna[0], bytes) else str(coluna[0])
            tipo = coluna[1].decode('utf-8') if isinstance(coluna[1], bytes) else str(coluna[1])
            nulo = coluna[2].decode('utf-8') if isinstance(coluna[2], bytes) else str(coluna[2])
            
            print(f"   {nome:30} {tipo:20} {'NULL' if nulo == 'YES' else 'NOT NULL':10}")
        
        # 3. Contar registros
        cursor.execute("SELECT COUNT(*) FROM empresas")
        count = cursor.fetchone()[0]
        print(f"\n📊 Total de registros: {count}")
        
        # 4. Verificar primeiros registros
        if count > 0:
            print("\n🔍 PRIMEIROS REGISTROS (exemplo):")
            cursor.execute("SELECT id, cnpj, razao_social FROM empresas LIMIT 5")
            registros = cursor.fetchall()
            for reg in registros:
                # Converter bytes para string
                id_val = reg[0]
                cnpj = reg[1].decode('utf-8') if isinstance(reg[1], bytes) else str(reg[1])
                razao = reg[2].decode('utf-8') if isinstance(reg[2], bytes) else str(reg[2])
                print(f"   ID: {id_val}, CNPJ: {cnpj}, Razão Social: {razao}")
        
        # 5. Comparar com estrutura do modelo Flask
        print("\n🔬 COMPARAÇÃO COM MODELO FLASK:")
        print("   (Modelo esperado em app/models/models.py)")
        
        # Estrutura esperada pelo seu modelo atual
        modelo_esperado = [
            "id", "cnpj", "razao_social", "nome_fantasia", "cnes",
            "endereco", "bairro", "cidade", "estado", "cep",
            "email", "telefone", "responsavel_nome", "responsavel_cpf",
            "responsavel_rg", "responsavel_estado_civil", "responsavel_nascimento",
            "indicacao_consultor", "status"
        ]
        
        colunas_banco = [col[0].decode('utf-8') if isinstance(col[0], bytes) else str(col[0]) 
                        for col in colunas]
        
        print(f"\n   Colunas no banco: {len(colunas_banco)}")
        print(f"   Colunas no modelo: {len(modelo_esperado)}")
        
        # Verificar diferenças
        faltando_no_banco = [col for col in modelo_esperado if col not in colunas_banco]
        extras_no_banco = [col for col in colunas_banco if col not in modelo_esperado]
        
        if faltando_no_banco:
            print(f"\n   ⚠️  Colunas FALTANDO no banco (não encontradas):")
            for col in faltando_no_banco:
                print(f"      - {col}")
        
        if extras_no_banco:
            print(f"\n   ⚠️  Colunas EXTRAS no banco (não no modelo):")
            for col in extras_no_banco:
                print(f"      - {col}")
        
        if not faltando_no_banco and not extras_no_banco:
            print(f"\n   ✅ Estruturas COMPATÍVEIS!")
        
        connection.close()
        
    except Error as e:
        print(f"❌ Erro: {e}")
        print(f"\n🔧 Detalhes do erro:")
        print(f"   Host: {os.getenv('DB_HOST')}")
        print(f"   Usuário: {os.getenv('DB_USER')}")
        print(f"   Banco: {os.getenv('DB_NAME')}")

if __name__ == "__main__":
    verificar_tabela()