"""
Lançador da Aplicação - Calculadora de Custos de Restaurante
Inicia automaticamente o backend (FastAPI) e frontend (Streamlit)
"""
import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

def get_base_path():
    """Obtém o caminho base da aplicação (funciona com PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Executando como .exe empacotado
        return Path(sys._MEIPASS)
    else:
        # Executando como script Python
        return Path(__file__).parent

def check_database():
    """Verifica se a base de dados existe, caso contrário cria-a"""
    base_path = get_base_path()
    db_path = base_path / "restaurant_costs.db"
    
    if not db_path.exists():
        print("📦 Base de dados não encontrada. A criar base de dados inicial...")
        seed_script = base_path / "backend" / "seed_data.py"
        if seed_script.exists():
            subprocess.run([sys.executable, str(seed_script)], check=True)
            print("✅ Base de dados criada com sucesso!")
        else:
            print("⚠️  Script de seed não encontrado. Base de dados vazia será criada automaticamente.")
    return db_path

def start_backend():
    """Inicia o servidor FastAPI"""
    base_path = get_base_path()
    
    # Configura variáveis de ambiente
    env = os.environ.copy()
    env['PYTHONPATH'] = str(base_path)
    
    print("🚀 A iniciar backend (FastAPI)...")
    backend_cmd = [
        sys.executable, "-m", "uvicorn",
        "backend.main:app",
        "--host", "127.0.0.1",
        "--port", "8000",
        "--log-level", "warning"
    ]
    
    backend_process = subprocess.Popen(
        backend_cmd,
        env=env,
        cwd=str(base_path),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    # Aguarda o backend iniciar
    time.sleep(3)
    
    if backend_process.poll() is None:
        print("✅ Backend iniciado em http://127.0.0.1:8000")
        return backend_process
    else:
        print("❌ Erro ao iniciar backend")
        return None

def start_frontend():
    """Inicia a interface Streamlit"""
    base_path = get_base_path()
    
    print("🚀 A iniciar frontend (Streamlit)...")
    frontend_cmd = [
        sys.executable, "-m", "streamlit", "run",
        str(base_path / "ui" / "app.py"),
        "--server.port", "8501",
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
        "--logger.level", "error"
    ]
    
    frontend_process = subprocess.Popen(
        frontend_cmd,
        cwd=str(base_path),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    # Aguarda o frontend iniciar
    time.sleep(5)
    
    if frontend_process.poll() is None:
        print("✅ Frontend iniciado em http://localhost:8501")
        return frontend_process
    else:
        print("❌ Erro ao iniciar frontend")
        return None

def main():
    """Função principal - inicia toda a aplicação"""
    print("=" * 60)
    print("  Calculadora de Custos de Restaurante")
    print("  A iniciar aplicação...")
    print("=" * 60)
    print()
    
    try:
        # Verifica/cria base de dados
        db_path = check_database()
        print(f"📁 Base de dados: {db_path}")
        print()
        
        # Inicia backend
        backend_process = start_backend()
        if not backend_process:
            print("\n❌ Falha ao iniciar o backend. A encerrar...")
            sys.exit(1)
        
        # Inicia frontend
        frontend_process = start_frontend()
        if not frontend_process:
            print("\n❌ Falha ao iniciar o frontend. A encerrar...")
            backend_process.terminate()
            sys.exit(1)
        
        # Abre navegador
        print("\n🌐 A abrir navegador...")
        time.sleep(2)
        webbrowser.open("http://localhost:8501")
        
        print("\n" + "=" * 60)
        print("  ✅ APLICAÇÃO A EXECUTAR!")
        print("=" * 60)
        print("\n  URLs:")
        print("    • Frontend: http://localhost:8501")
        print("    • Backend API: http://127.0.0.1:8000")
        print("    • API Docs: http://127.0.0.1:8000/docs")
        print("\n  Para fechar a aplicação, prima CTRL+C nesta janela")
        print("  ou feche esta janela para encerrar ambos os servidores.")
        print("=" * 60)
        print()
        
        # Mantém a aplicação em execução
        try:
            backend_process.wait()
        except KeyboardInterrupt:
            print("\n\n⏹️  A encerrar aplicação...")
    
    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        sys.exit(1)
    
    finally:
        # Encerra processos
        print("🛑 A parar servidores...")
        if 'backend_process' in locals() and backend_process:
            backend_process.terminate()
            print("   ✓ Backend parado")
        if 'frontend_process' in locals() and frontend_process:
            frontend_process.terminate()
            print("   ✓ Frontend parado")
        print("\n✅ Aplicação encerrada.")

if __name__ == "__main__":
    main()
