import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import ui.utils as api
from datetime import datetime

st.set_page_config(page_title="Produtos", page_icon="📦", layout="wide")

st.title("📦 Gestão de Produtos")
st.markdown("---")

# Check API connection
if not api.check_api_connection():
    st.error("⚠️ Não é possível conectar à API do backend")
    st.stop()

# Price mode selector at the top
st.markdown("### Modo de Preço")
mode = st.radio("Selecione o modo de preço:", options=["current", "reference"], 
                format_func=lambda x: "Atual" if x == "current" else "Referência",
                horizontal=True, help="Atual = preços de mercado atuais, Referência = preços base/comparação")

st.markdown("---")

# Tabs
tab1, tab2 = st.tabs(["📋 Todos os Produtos", "➕ Adicionar Novo Produto"])

# ==================== Tab 1: List Products ====================
with tab1:
    mode_label = "Atual" if mode == "current" else "Referência"
    st.subheader(f"Todos os Produtos (Preços {mode_label})")
    
    try:
        products = api.get_products(mode=mode)
        
        if not products:
            st.info("Ainda não há produtos. Adicione o seu primeiro produto na aba 'Adicionar Novo Produto'!")
        else:
            # Display products in a table
            df_data = []
            for prod in products:
                cost = prod.get("calculated_cost")
                cost_str = f"${cost:.2f}" if cost is not None else "N/A"
                
                df_data.append({
                    "ID": prod["id"],
                    "Nome do Produto": prod["name"],
                    "Custo": cost_str,
                    "Ativo": "✅" if prod["is_active"] else "❌",
                    "Criado": datetime.fromisoformat(prod["created_at"].replace("Z", "+00:00")).strftime("%Y-%m-%d")
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            # Show total cost
            total_cost = sum(p.get("calculated_cost", 0) or 0 for p in products if p["is_active"])
            st.metric("Custo Total (Produtos Ativos)", f"${total_cost:.2f}")
            
            st.markdown("---")
            st.subheader("Detalhes do Produto")
            
            # Select product to view details
            product_names = {p["name"]: p for p in products}
            selected_name = st.selectbox("Selecione o produto para ver os detalhes:", list(product_names.keys()))
            
            if selected_name:
                selected_prod = product_names[selected_name]
                product_id = selected_prod["id"]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"### {selected_name}")
                    st.markdown(f"**Estado:** {'Ativo ✅' if selected_prod['is_active'] else 'Inativo ❌'}")
                
                with col2:
                    cost = selected_prod.get("calculated_cost")
                    if cost is not None:
                        st.metric("Custo", f"${cost:.2f}")
                    else:
                        st.warning("Sem custo calculado")
                
                # Get recipe
                try:
                    recipe = api.get_product_recipe(product_id)
                    
                    if recipe:
                        st.markdown("#### Receita")
                        recipe_df = []
                        for item in recipe:
                            recipe_df.append({
                                "Ingrediente": item["ingredient_name"],
                                "Quantidade": f"{item['quantity']:.2f}",
                                "Unidade": item["unit"]
                            })
                        st.dataframe(pd.DataFrame(recipe_df), use_container_width=True)
                        
                        # Get cost breakdown
                        try:
                            cost_data = api.get_product_cost(product_id, mode=mode)
                            
                            st.markdown("#### Divisão de Custos")
                            breakdown_df = []
                            for item in cost_data.get("breakdown", []):
                                item_cost = item.get("item_cost")
                                unit_cost = item.get("unit_cost")
                                
                                breakdown_df.append({
                                    "Ingrediente": item["ingredient_name"],
                                    "Quantidade": f"{item['quantity']:.2f} {item['unit']}",
                                    "Custo Unitário": f"${unit_cost:.4f}" if unit_cost is not None else "N/A",
                                    "Custo do Item": f"${item_cost:.2f}" if item_cost is not None else "N/A"
                                })
                            
                            if breakdown_df:
                                st.dataframe(pd.DataFrame(breakdown_df), use_container_width=True)
                                
                                total = cost_data.get("total_cost")
                                if total is not None:
                                    st.success(f"**Custo Total:** ${total:.2f}")
                                else:
                                    st.warning("Alguns ingredientes não têm preços definidos")
                        
                        except Exception as e:
                            st.error(f"Erro ao carregar divisão de custos: {str(e)}")
                    else:
                        st.info("Ainda não há receita definida. Vá ao Editor de Receitas para adicionar ingredientes.")
                
                except Exception as e:
                    st.error(f"Erro ao carregar receita: {str(e)}")
                
                # Edit product
                st.markdown("---")
                st.markdown("#### Editar Produto")
                
                with st.form(key=f"edit_product_{product_id}"):
                    new_name = st.text_input("Nome do Produto", value=selected_prod["name"])
                    new_active = st.checkbox("Ativo", value=selected_prod["is_active"])
                    
                    if st.form_submit_button("Atualizar Produto"):
                        try:
                            api.update_product(
                                product_id,
                                name=new_name if new_name != selected_prod["name"] else None,
                                is_active=new_active if new_active != selected_prod["is_active"] else None
                            )
                            st.success("Produto atualizado!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erro: {str(e)}")
    
    except Exception as e:
        st.error(f"Erro ao carregar produtos: {str(e)}")

# ==================== Tab 2: Add New Product ====================
with tab2:
    st.subheader("Adicionar Novo Produto")
    
    with st.form("add_product_form"):
        name = st.text_input("Nome do Produto *", placeholder="ex: Bolo de Chocolate, Café Expresso")
        
        st.markdown("**Nota:** Após criar o produto, vá ao Editor de Receitas para adicionar ingredientes.")
        
        submitted = st.form_submit_button("Adicionar Produto")
        
        if submitted:
            if not name:
                st.error("Por favor, insira o nome do produto")
            else:
                try:
                    product = api.create_product(name=name)
                    st.success(f"✅ Produto '{product['name']}' criado com sucesso!")
                    st.info("Vá ao Editor de Receitas para definir a receita.")
                except Exception as e:
                    st.error(f"Erro ao criar produto: {str(e)}")
