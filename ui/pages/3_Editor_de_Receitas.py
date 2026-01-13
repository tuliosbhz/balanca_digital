import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import ui.utils as api

st.set_page_config(page_title="Editor de Receitas", page_icon="📝", layout="wide")

st.title("📝 Editor de Receitas")
st.markdown("---")

# Check API connection
if not api.check_api_connection():
    st.error("⚠️ Não é possível conectar à API do backend")
    st.stop()

# Price mode selector
mode = st.radio("Modo de Preço:", options=["current", "reference"],
                format_func=lambda x: "Atual" if x == "current" else "Referência",
                horizontal=True, help="Visualizar custos usando preços atuais ou de referência")

st.markdown("---")

try:
    # Load products and ingredients
    products = api.get_products()
    ingredients = api.get_ingredients()
    
    if not products:
        st.warning("Não há produtos disponíveis. Por favor, adicione produtos primeiro na página de Produtos.")
        st.stop()
    
    if not ingredients:
        st.warning("Não há ingredientes disponíveis. Por favor, adicione ingredientes primeiro na página de Ingredientes.")
        st.stop()
    
    # Select product
    product_dict = {p["name"]: p for p in products}
    selected_product_name = st.selectbox("Selecione o Produto para Editar:", list(product_dict.keys()))
    
    if selected_product_name:
        selected_product = product_dict[selected_product_name]
        product_id = selected_product["id"]
        
        st.markdown(f"## Editando: {selected_product_name}")
        
        # Get current recipe
        recipe = api.get_product_recipe(product_id)
        
        # Create ingredient lookup
        ingredient_dict = {ing["id"]: ing for ing in ingredients}
        ingredient_names = {ing["name"]: ing for ing in ingredients}
        
        # Initialize session state for recipe items
        if "recipe_items" not in st.session_state or st.session_state.get("current_product_id") != product_id:
            st.session_state.recipe_items = [
                {
                    "ingredient_id": item["ingredient_id"],
                    "ingredient_name": item["ingredient_name"],
                    "quantity": item["quantity"],
                    "unit": item["unit"]
                }
                for item in recipe
            ]
            st.session_state.current_product_id = product_id
        
        # Display current recipe
        st.markdown("### Receita Atual")
        
        if st.session_state.recipe_items:
            # Show recipe table
            recipe_data = []
            for idx, item in enumerate(st.session_state.recipe_items):
                recipe_data.append({
                    "": idx,
                    "Ingrediente": item["ingredient_name"],
                    "Quantidade": f"{item['quantity']:.2f}",
                    "Unidade": item["unit"]
                })
            
            st.dataframe(pd.DataFrame(recipe_data).drop(columns=[""]), use_container_width=True)
            
            # Live cost calculation
            try:
                cost_data = api.get_product_cost(product_id, mode=mode)
                
                st.markdown("### Divisão de Custos")
                breakdown_data = []
                for item in cost_data.get("breakdown", []):
                    unit_cost = item.get("unit_cost")
                    item_cost = item.get("item_cost")
                    
                    breakdown_data.append({
                        "Ingrediente": item["ingredient_name"],
                        "Quantidade": f"{item['quantity']:.2f} {item['unit']}",
                        "Custo Unitário": f"${unit_cost:.4f}" if unit_cost is not None else "Sem preço",
                        "Total": f"${item_cost:.2f}" if item_cost is not None else "N/A"
                    })
                
                st.dataframe(pd.DataFrame(breakdown_data), use_container_width=True)
                
                total = cost_data.get("total_cost")
                mode_label = "Atual" if mode == "current" else "Referência"
                if total is not None:
                    st.success(f"### Custo Total ({mode_label}): ${total:.2f}")
                else:
                    st.warning("Alguns ingredientes não têm preços definidos. Defina os preços na página de Ingredientes.")
            
            except Exception as e:
                st.error(f"Erro ao calcular custo: {str(e)}")
        else:
            st.info("Ainda não há ingredientes na receita.")
        
        st.markdown("---")
        
        # Edit recipe
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### Adicionar Ingrediente")
            
            with st.form("add_ingredient_form"):
                available_ingredients = [name for name in ingredient_names.keys()]
                selected_ing_name = st.selectbox("Selecione o Ingrediente:", available_ingredients)
                
                if selected_ing_name:
                    selected_ing = ingredient_names[selected_ing_name]
                    base_unit = selected_ing["base_unit"]
                    
                    st.info(f"Unidade base para {selected_ing_name}: **{base_unit}**")
                    
                    quantity = st.number_input(f"Quantidade ({base_unit})", min_value=0.01, step=0.01, value=1.0)
                    
                    if st.form_submit_button("Adicionar à Receita"):
                        # Check if ingredient already in recipe
                        if any(item["ingredient_id"] == selected_ing["id"] for item in st.session_state.recipe_items):
                            st.error("Este ingrediente já está na receita. Remova-o primeiro para alterar a quantidade.")
                        else:
                            st.session_state.recipe_items.append({
                                "ingredient_id": selected_ing["id"],
                                "ingredient_name": selected_ing["name"],
                                "quantity": quantity,
                                "unit": base_unit
                            })
                            st.rerun()
        
        with col2:
            st.markdown("### Remover Ingrediente")
            
            if st.session_state.recipe_items:
                with st.form("remove_ingredient_form"):
                    item_names = [item["ingredient_name"] for item in st.session_state.recipe_items]
                    remove_name = st.selectbox("Selecione para Remover:", item_names)
                    
                    if st.form_submit_button("Remover"):
                        st.session_state.recipe_items = [
                            item for item in st.session_state.recipe_items 
                            if item["ingredient_name"] != remove_name
                        ]
                        st.rerun()
            else:
                st.info("Não há ingredientes para remover")
        
        st.markdown("---")
        
        # Save recipe
        col_save1, col_save2, col_save3 = st.columns([1, 1, 2])
        
        with col_save1:
            if st.button("💾 Guardar Receita", type="primary", use_container_width=True):
                try:
                    items = [
                        {
                            "ingredient_id": item["ingredient_id"],
                            "quantity": item["quantity"],
                            "unit": item["unit"]
                        }
                        for item in st.session_state.recipe_items
                    ]
                    
                    api.update_product_recipe(product_id, items)
                    st.success("✅ Receita guardada com sucesso!")
                    
                except Exception as e:
                    st.error(f"Erro ao guardar receita: {str(e)}")
        
        with col_save2:
            if st.button("🔄 Reiniciar", use_container_width=True):
                # Reload from API
                recipe = api.get_product_recipe(product_id)
                st.session_state.recipe_items = [
                    {
                        "ingredient_id": item["ingredient_id"],
                        "ingredient_name": item["ingredient_name"],
                        "quantity": item["quantity"],
                        "unit": item["unit"]
                    }
                    for item in recipe
                ]
                st.rerun()
        
        with col_save3:
            st.info("💡 Não se esqueça de guardar as suas alterações!")

except Exception as e:
    st.error(f"Erro: {str(e)}")
