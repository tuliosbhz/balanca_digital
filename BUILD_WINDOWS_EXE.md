# 🏗️ Criar Executável Windows (.exe)

Este guia explica como criar um executável Windows autónomo da Calculadora de Custos de Restaurante.

## 📋 Pré-requisitos

### No Sistema de Desenvolvimento (Pode ser Mac/Linux/Windows)

```bash
# 1. Certifique-se que todas as dependências estão instaladas
pip install -r requirements.txt

# 2. Verifique que PyInstaller está instalado
pip install pyinstaller>=6.15.0
```

## 🚀 Criar o Executável

### Opção 1: Script Automático (Recomendado)

```bash
# Execute o script de build
python build_exe.py
```

Este script irá:
1. ✅ Limpar builds anteriores
2. ✅ Criar o executável com todas as dependências
3. ✅ Empacotar tudo numa pasta pronta para distribuição
4. ✅ Criar documentação de instalação

### Opção 2: Manual com PyInstaller

```bash
# Comando completo
pyinstaller launcher.py \
  --name=CalculadoraCustos \
  --onefile \
  --windowed \
  --add-data=backend:backend \
  --add-data=ui:ui \
  --add-data=restaurant_costs.db:. \
  --collect-all=streamlit \
  --collect-all=fastapi \
  --collect-all=uvicorn \
  --hidden-import=uvicorn.logging \
  --hidden-import=streamlit.runtime.scriptrunner.magic_funcs \
  --noconfirm \
  --clean
```

## 📦 Resultado do Build

Após o build, encontrará:

```
dist/
└── CalculadoraCustos_Setup/
    ├── CalculadoraCustos.exe          # Executável principal
    ├── LEIA-ME.txt                    # Instruções para o cliente
    └── Executar_CalculadoraCustos.bat # Atalho de execução
```

## 🧪 Testar o Executável

### Antes de distribuir ao cliente:

1. **Copie a pasta para outra localização**
   ```
   C:\Temp\Teste_CalculadoraCustos\
   ```

2. **Execute o .exe**
   - Duplo-clique em `CalculadoraCustos.exe`
   - Deve abrir janela de console e navegador automaticamente

3. **Verifique funcionalidades**
   - ✅ Backend inicia em http://127.0.0.1:8000
   - ✅ Frontend abre em http://localhost:8501
   - ✅ Base de dados criada automaticamente
   - ✅ Produtos exemplo carregados
   - ✅ Todas as páginas funcionam
   - ✅ CRUD de ingredientes funciona
   - ✅ Criação de receitas funciona

4. **Teste com Windows Defender**
   - Windows pode alertar na primeira execução
   - Clique "Mais informações" → "Executar mesmo assim"

## 📤 Distribuir ao Cliente

### Método 1: Pasta ZIP

```bash
# Comprima a pasta completa
zip -r CalculadoraCustos_v1.0.zip dist/CalculadoraCustos_Setup/
```

**Instruções para o cliente:**
1. Descompacte o ZIP
2. Copie a pasta para `C:\Programas\CalculadoraCustos\`
3. Execute `CalculadoraCustos.exe`

### Método 2: Instalador (Opcional)

Use ferramentas como:
- **Inno Setup** (gratuito): https://jrsoftware.org/isinfo.php
- **NSIS**: https://nsis.sourceforge.io/

Exemplo de script Inno Setup básico:

```iss
[Setup]
AppName=Calculadora de Custos de Restaurante
AppVersion=1.0
DefaultDirName={pf}\CalculadoraCustos
DefaultGroupName=Calculadora de Custos
OutputBaseFilename=CalculadoraCustos_Installer

[Files]
Source: "dist\CalculadoraCustos_Setup\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{group}\Calculadora de Custos"; Filename: "{app}\CalculadoraCustos.exe"
Name: "{commondesktop}\Calculadora de Custos"; Filename: "{app}\CalculadoraCustos.exe"
```

## ⚙️ Configurações Avançadas

### Adicionar Ícone Personalizado

1. Crie/obtenha um ficheiro `.ico` (256x256 recomendado)
2. Edite `build_exe.py`:
   ```python
   '--icon=icon.ico',  # Em vez de '--icon=NONE'
   ```

### Reduzir Tamanho do Executável

O executável pode ter 80-150MB devido a todas as dependências. Para reduzir:

```python
# Em build_exe.py, adicione:
'--exclude-module=matplotlib',    # Se não usar gráficos
'--exclude-module=PIL',           # Se não usar imagens
```

### Modo Console vs Windowed

**Atual (windowed):** Sem janela de console
```python
'--windowed',
```

**Alternativa (console):** Mostra janela com logs
```python
'--console',
```

## 🐛 Resolução de Problemas

### Erro: "Failed to execute script"

**Causa:** Dependências faltando
**Solução:** Adicione hidden imports em `build_exe.py`

```python
'--hidden-import=nome_do_modulo',
```

### Erro: "No module named 'streamlit'"

**Causa:** Streamlit não foi empacotado corretamente
**Solução:** Já incluído no script com `--collect-all=streamlit`

### Executável muito grande (>200MB)

**Causa:** PyInstaller inclui muitas bibliotecas
**Solução:** Normal para aplicações Streamlit/FastAPI. Para reduzir:
- Use virtual environment limpo
- Remova dependências não usadas
- Use `--exclude-module` para pacotes grandes

### Windows Defender bloqueia executável

**Causa:** Executáveis PyInstaller podem acionar falsos positivos
**Soluções:**
1. **Assinatura digital** (requer certificado de código)
2. **Whitelist manual** pelo cliente
3. **Enviar para Microsoft** para análise (https://www.microsoft.com/en-us/wdsi/filesubmission)

### Porta 8000/8501 já em uso

**Causa:** Outro serviço usando as portas
**Solução:** Altere portas em `launcher.py`:

```python
"--port", "8002",  # Backend
"--server.port", "8503",  # Frontend
```

## 📊 Tamanhos Esperados

| Componente | Tamanho Aproximado |
|------------|-------------------|
| Executável (.exe) | 80-150 MB |
| Base de dados | < 1 MB |
| Pacote ZIP completo | 80-150 MB |

## 🔄 Atualizações Futuras

Para criar nova versão:

1. Faça alterações no código
2. Atualize versão em `build_exe.py`:
   ```python
   AppVersion=1.1
   ```
3. Execute `python build_exe.py`
4. Teste completamente
5. Distribua nova versão ao cliente

**⚠️ IMPORTANTE:** Cliente precisa substituir pasta completa, não apenas o .exe

## 📝 Checklist de Distribuição

Antes de enviar ao cliente:

- [ ] Build completo sem erros
- [ ] Testado em Windows 10/11 limpo
- [ ] Todas as funcionalidades testadas
- [ ] Base de dados seed funciona
- [ ] LEIA-ME.txt atualizado
- [ ] Versão documentada
- [ ] ZIP criado e testado
- [ ] Windows Defender testado
- [ ] Instruções claras incluídas

## 🆘 Suporte ao Cliente

Forneça ao cliente:

1. **LEIA-ME.txt** (gerado automaticamente)
2. **Este guia** (se necessário)
3. **Contacto para suporte**
4. **Instruções de backup da base de dados**

### Backup da Base de Dados

Instrua o cliente a fazer backup regular de:
```
C:\Programas\CalculadoraCustos\restaurant_costs.db
```

## 🎯 Resumo Rápido

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Criar executável
python build_exe.py

# 3. Testar
cd dist/CalculadoraCustos_Setup
./CalculadoraCustos.exe

# 4. Distribuir
zip -r CalculadoraCustos_v1.0.zip dist/CalculadoraCustos_Setup/
```

---

✅ **Pronto!** O cliente terá uma aplicação Windows completa, autónoma e fácil de usar.
