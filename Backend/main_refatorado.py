"""
Sistema Nucleotec - Backend Refatorado com Arquitetura MVC
============================================================

Este arquivo substitui o main.py original, organizando o código
seguindo a arquitetura MVC com separação de responsabilidades.

Para usar este arquivo:
1. Renomeie main.py para main_old.py (backup)
2. Renomeie este arquivo para main.py
3. Execute: uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importar configuração do banco de dados
from app.database import init_db

# Importar controllers (routers)
from app.controllers.empresa_controller import router as empresa_router
from app.controllers.ficha_controller import router as ficha_router
from app.controllers.consultor_controller import router as consultor_router
from app.controllers.atendimento_controller import router as atendimento_router
#from app.controllers.dashboard_controller import router as dashboard_router
from app.controllers.atividade_controller import router as atividade_router


# ==========================================
# CONFIGURAÇÃO DA APLICAÇÃO
# ==========================================

app = FastAPI(
    title="Nucleotec - Consultoria Pro API",
    description="API para gerenciamento de consultorias e atendimentos",
    version="2.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# REGISTRAR ROUTERS
# ==========================================

#app.include_router(dashboard_router)
app.include_router(empresa_router)
app.include_router(ficha_router)
app.include_router(consultor_router)
app.include_router(atendimento_router)
app.include_router(atividade_router)

# ==========================================
# EVENTOS DE INICIALIZAÇÃO
# ==========================================

@app.on_event("startup")
async def startup_event():
    """Inicializa o banco de dados ao iniciar a aplicação"""
    print("🚀 Iniciando aplicação Nucleotec...")
    init_db()
    print("✅ Aplicação iniciada com sucesso!")

# ==========================================
# ROTA RAIZ
# ==========================================

@app.get("/")
def read_root():
    """Rota raiz da API"""
    return {
        "message": "Bem-vindo à API Nucleotec",
        "version": "2.0.0",
        "docs": "/docs",
        "status": "online"
    }

# ==========================================
# EXECUTAR APLICAÇÃO
# ==========================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
