"""
Script de Build - Cria executável Windows (.exe) da aplicação
"""
import PyInstaller.__main__
import shutil
import os
from pathlib import Path

def clean_build():
    """Remove diretórios de builds anteriores"""
    print("🧹 A limpar builds anteriores...")
    folders = ['build', 'dist']
    for folder in folders:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"   ✓ Removido: {folder}/")
    
    # Remove arquivos .spec antigos
    for spec_file in Path('.').glob('*.spec'):
        spec_file.unlink()
        print(f"   ✓ Removido: {spec_file}")

def build_executable():
    """Cria o executável usando PyInstaller"""
    print("\n📦 A criar executável Windows...")
    print("   (Isto pode demorar alguns minutos...)\n")
    
    PyInstaller.__main__.run([
        'launcher.py',                           # Script principal
        '--name=CalculadoraCustos',              # Nome do executável
        '--onefile',                             # Gera um único arquivo .exe
        '--windowed',                            # Sem janela de console (modo GUI)
        '--icon=NONE',                           # Sem ícone (pode adicionar .ico depois)
        
        # Adiciona diretórios necessários
        '--add-data=backend;backend',            # Inclui pasta backend
        '--add-data=ui;ui',                      # Inclui pasta ui
        '--add-data=restaurant_costs.db;.',      # Inclui base de dados (se existir)
        
        # Hooks para Streamlit e FastAPI
        '--hidden-import=uvicorn.logging',
        '--hidden-import=uvicorn.loops',
        '--hidden-import=uvicorn.loops.auto',
        '--hidden-import=uvicorn.protocols',
        '--hidden-import=uvicorn.protocols.http',
        '--hidden-import=uvicorn.protocols.http.auto',
        '--hidden-import=uvicorn.protocols.websockets',
        '--hidden-import=uvicorn.protocols.websockets.auto',
        '--hidden-import=uvicorn.lifespan',
        '--hidden-import=uvicorn.lifespan.on',
        '--hidden-import=streamlit.runtime.scriptrunner.magic_funcs',
        '--hidden-import=streamlit.components.v1',
        '--hidden-import=sqlalchemy.sql.default_comparator',
        
        # Coleta todos os submodules
        '--collect-all=streamlit',
        '--collect-all=fastapi',
        '--collect-all=uvicorn',
        '--collect-all=sqlalchemy',
        
        # Opções de otimização
        '--noconfirm',                           # Não pede confirmação
        '--clean',                               # Limpa cache antes de construir
    ])

def create_installer_package():
    """Cria pasta de distribuição com todos os arquivos necessários"""
    print("\n📂 A criar pacote de instalação...")
    
    dist_folder = Path('dist')
    package_folder = dist_folder / 'CalculadoraCustos_Setup'
    package_folder.mkdir(exist_ok=True)
    
    # Copia executável
    exe_file = dist_folder / 'CalculadoraCustos.exe'
    if exe_file.exists():
        shutil.copy(exe_file, package_folder / 'CalculadoraCustos.exe')
        print(f"   ✓ Copiado: CalculadoraCustos.exe")
    
    # Cria README de instalação
    readme_content = """
╔════════════════════════════════════════════════════════════╗
║   CALCULADORA DE CUSTOS DE RESTAURANTE                     ║
║   Instalação para Windows                                  ║
╚════════════════════════════════════════════════════════════╝

📦 INSTALAÇÃO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Copie a pasta "CalculadoraCustos_Setup" para uma localização 
   permanente no seu PC (ex: C:\\Programas\\CalculadoraCustos)

2. Não mova ou elimine arquivos dentro da pasta

3. Duplo-clique em "CalculadoraCustos.exe" para executar


🚀 PRIMEIRA EXECUÇÃO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• A primeira execução pode demorar 10-15 segundos
• Uma janela do navegador abrirá automaticamente
• A base de dados com produtos exemplo será criada automaticamente


💻 UTILIZAÇÃO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

A aplicação inicia dois servidores locais:
  • Interface Web: http://localhost:8501
  • API Backend: http://127.0.0.1:8000

Para FECHAR a aplicação:
  • Feche a janela de console que aparece
  • Ou prima CTRL+C na janela de console


📁 DADOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Todos os dados ficam guardados em "restaurant_costs.db"
• Este arquivo é criado na mesma pasta do executável
• FAÇA BACKUP REGULAR deste arquivo para não perder dados


⚠️  RESOLUÇÃO DE PROBLEMAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problema: "Porta já em uso"
Solução: Feche outras aplicações que possam usar portas 8000 ou 8501

Problema: Navegador não abre
Solução: Abra manualmente http://localhost:8501 no seu navegador

Problema: Windows Defender/Antivírus bloqueia
Solução: Adicione exceção para o arquivo .exe


📞 SUPORTE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Para suporte técnico, contacte o desenvolvedor.

Versão: 1.0
Data: Janeiro 2026
"""
    
    readme_file = package_folder / 'LEIA-ME.txt'
    readme_file.write_text(readme_content, encoding='utf-8')
    print(f"   ✓ Criado: LEIA-ME.txt")
    
    # Cria script de atalho
    shortcut_bat = package_folder / 'Executar_CalculadoraCustos.bat'
    shortcut_bat.write_text(
        '@echo off\n'
        'start "" "%~dp0CalculadoraCustos.exe"\n',
        encoding='utf-8'
    )
    print(f"   ✓ Criado: Executar_CalculadoraCustos.bat")
    
    print(f"\n✅ Pacote criado em: {package_folder.absolute()}")

def main():
    """Executa o processo completo de build"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  BUILD - CALCULADORA DE CUSTOS DE RESTAURANTE             ║")
    print("║  Criação de Executável Windows (.exe)                     ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    try:
        # Passo 1: Limpar builds anteriores
        clean_build()
        
        # Passo 2: Criar executável
        build_executable()
        
        # Passo 3: Criar pacote de instalação
        create_installer_package()
        
        print("\n" + "=" * 60)
        print("✅ BUILD CONCLUÍDO COM SUCESSO!")
        print("=" * 60)
        print("\n📦 Arquivos prontos para distribuição:")
        print("   • dist/CalculadoraCustos_Setup/")
        print("     ├── CalculadoraCustos.exe")
        print("     ├── LEIA-ME.txt")
        print("     └── Executar_CalculadoraCustos.bat")
        print("\n📋 PRÓXIMOS PASSOS:")
        print("   1. Teste o executável em dist/CalculadoraCustos_Setup/")
        print("   2. Comprima a pasta para enviar ao cliente")
        print("   3. Cliente descomprime e executa CalculadoraCustos.exe")
        print("\n⚠️  IMPORTANTE:")
        print("   • Teste em sistema Windows limpo antes de distribuir")
        print("   • O cliente precisa de Windows 10 ou superior")
        print("   • Primeira execução pode acionar Windows Defender")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERRO durante o build: {str(e)}")
        print("\nVerifique:")
        print("  • PyInstaller instalado: pip install pyinstaller")
        print("  • Todas as dependências instaladas")
        print("  • Nenhum processo usando os arquivos")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
