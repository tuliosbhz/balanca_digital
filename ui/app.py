import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import ui.utils as api

st.set_page_config(
    page_title="Calculadora de Custos",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Calculadora de Custos de Restaurante")
st.markdown("---")

# Check API connection
if not api.check_api_connection():
    st.error("⚠️ Não foi possível conectar à API do backend. Por favor, certifique-se de que o backend está em execução em http://127.0.0.1:8000")
    st.info("Iniciar o backend com: `python -m uvicorn backend.main:app`")
    st.stop()

st.success("✅ Conectado à API do backend")

st.markdown("""
## Bem-vindo à Calculadora de Custos de Restaurante!

Esta aplicação ajuda você a calcular quanto cada produto custa com base nos preços dos seus ingredientes.

### Como usar:

1. **Ingredientes** - Adicione seus ingredientes e seus preços (atual e referência)
2. **Produtos** - Crie seus produtos
3. **Editor de Receitas** - Defina quais ingredientes compõem cada produto
4. **Resumo** - Visualize todos os custos e totais

### Primeiros Passos:

- Use a barra lateral para navegar entre as páginas
- Comece adicionando ingredientes na página **Ingredientes**
- Em seguida, crie produtos na página **Produtos**
- Finalmente, monte as receitas na página **Editor de Receitas**

---

**Estatísticas Rápidas:**
""")

col1, col2, col3 = st.columns(3)

try:
    ingredients = api.get_ingredients()
    products = api.get_products()
    summary = api.get_costs_summary()
    
    with col1:
        st.metric("Total de Ingredientes", len(ingredients))
    
    with col2:
        st.metric("Total de Produtos", len(products))
    
    with col3:
        grand_total = summary.get('grand_total', 0)
        st.metric("Custo Total Geral", f"${grand_total:.2f}" if grand_total else "N/A")

except Exception as e:
    st.warning(f"Não foi possível carregar as estatísticas: {str(e)}")

st.markdown("""
---
### Precisa de Ajuda?

- Certifique-se de que todos os ingredientes têm preços atuais definidos
- Garanta que as receitas usam as mesmas unidades das unidades base dos ingredientes
- Use a página de Resumo para ver uma visão geral de todos os custos
""")
