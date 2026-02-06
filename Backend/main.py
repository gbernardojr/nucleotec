"""
Ponto de entrada principal da aplicação NucleoTec - Backend Flask
"""
from app import create_app

# Cria a instância da aplicação Flask usando a fábrica
app = create_app()

if __name__ == '__main__':
    # Inicia o servidor de desenvolvimento
    # debug=True: Ativa recarregamento automático e mensagens de erro detalhadas
    # host='0.0.0.0': Torna o servidor acessível em todos os IPs da máquina
    # port=5000: Porta padrão do Flask (altere se necessário)
    app.run(
        debug=True, 
        host='0.0.0.0', 
        port=5000,
        use_reloader=True  # Recarrega automaticamente quando houver mudanças no código
    )