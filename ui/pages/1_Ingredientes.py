import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import ui.utils as api
from datetime import datetime

st.set_page_config(page_title="Ingredientes", page_icon="🥕", layout="wide")

st.title("🥕 Gestão de Ingredientes")
st.markdown("---")

# Check API connection
if not api.check_api_connection():
    st.error("⚠️ Não é possível conectar à API do backend")
    st.stop()

# Tabs for different sections
tab1, tab2 = st.tabs(["📋 Todos os Ingredientes", "➕ Adicionar Novo Ingrediente"])

# ==================== Tab 1: List Ingredients ====================
with tab1:
    st.subheader("Todos os Ingredientes")
    
    try:
        ingredients = api.get_ingredients()
        
        if not ingredients:
            st.info("Ainda não há ingredientes. Adicione o seu primeiro ingrediente na aba 'Adicionar Novo Ingrediente'!")
        else:
            # Display ingredients in a table
            df_data = []
            for ing in ingredients:
                df_data.append({
                    "ID": ing["id"],
                    "Nome": ing["name"],
                    "Unidade Base": ing["base_unit"],
                    "Ativo": "✅" if ing["is_active"] else "❌",
                    "Criado": datetime.fromisoformat(ing["created_at"].replace("Z", "+00:00")).strftime("%Y-%m-%d")
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            st.markdown("---")
            st.subheader("Gerir Preços e Ingredientes")
            
            # Select ingredient to manage prices
            ingredient_names = {ing["name"]: ing for ing in ingredients}
            selected_name = st.selectbox("Selecione o ingrediente para gerir:", list(ingredient_names.keys()))
            
            if selected_name:
                selected_ing = ingredient_names[selected_name]
                ingredient_id = selected_ing["id"]
                base_unit = selected_ing["base_unit"]
                
                st.markdown(f"**Selecionado:** {selected_name} (Unidade base: {base_unit})")
                
                # Delete button
                col_delete, col_spacer = st.columns([1, 3])
                with col_delete:
                    if st.button("🗑️ Eliminar Ingrediente", type="secondary", use_container_width=True):
                        if st.session_state.get(f"confirm_delete_{ingredient_id}", False):
                            try:
                                api.delete_ingredient(ingredient_id)
                                st.success(f"✅ Ingrediente '{selected_name}' eliminado com sucesso!")
                                st.session_state[f"confirm_delete_{ingredient_id}"] = False
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro ao eliminar ingrediente: {str(e)}")
                        else:
                            st.session_state[f"confirm_delete_{ingredient_id}"] = True
                            st.warning("⚠️ Clique novamente para confirmar a eliminação")
                            st.rerun()
                
                # Get current prices
                prices = api.get_ingredient_prices(ingredient_id)
                
                # Display current and reference prices
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### Preço Atual")
                    current_price = next((p for p in prices if p["price_type"] == "current" and p["is_active"]), None)
                    
                    if current_price:
                        st.success(f"**Custo Unitário:** ${current_price['unit_cost']:.4f} por {base_unit}")
                        st.text(f"Embalagem: ${current_price['pack_price']:.2f} para {current_price['pack_quantity']:.2f} {current_price['pack_unit']}")
                        if current_price.get("supplier_name"):
                            st.text(f"Fornecedor: {current_price['supplier_name']}")
                    else:
                        st.warning("Sem preço atual definido")
                    
                    # Form to set current price
                    with st.form(key=f"current_price_{ingredient_id}"):
                        st.markdown("**Definir Novo Preço Atual**")
                        pack_price_current = st.number_input("Preço da Embalagem ($)", min_value=0.0, step=0.01, key=f"pp_cur_{ingredient_id}")
                        pack_qty_current = st.number_input(f"Quantidade da Embalagem ({base_unit})", min_value=0.01, step=0.01, key=f"pq_cur_{ingredient_id}")
                        supplier_current = st.text_input("Fornecedor (opcional)", key=f"sup_cur_{ingredient_id}")
                        
                        if st.form_submit_button("Definir Preço Atual"):
                            try:
                                api.create_ingredient_price(
                                    ingredient_id,
                                    pack_price=pack_price_current,
                                    pack_quantity=pack_qty_current,
                                    pack_unit=base_unit,
                                    price_type="current",
                                    supplier_name=supplier_current if supplier_current else None
                                )
                                st.success("Preço atual atualizado!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro: {str(e)}")
                
                with col2:
                    st.markdown("### Preço de Referência")
                    ref_price = next((p for p in prices if p["price_type"] == "reference" and p["is_active"]), None)
                    
                    if ref_price:
                        st.info(f"**Custo Unitário:** ${ref_price['unit_cost']:.4f} por {base_unit}")
                        st.text(f"Embalagem: ${ref_price['pack_price']:.2f} para {ref_price['pack_quantity']:.2f} {ref_price['pack_unit']}")
                        if ref_price.get("supplier_name"):
                            st.text(f"Fornecedor: {ref_price['supplier_name']}")
                    else:
                        st.warning("Sem preço de referência definido")
                    
                    # Form to set reference price
                    with st.form(key=f"ref_price_{ingredient_id}"):
                        st.markdown("**Definir Novo Preço de Referência**")
                        pack_price_ref = st.number_input("Preço da Embalagem ($)", min_value=0.0, step=0.01, key=f"pp_ref_{ingredient_id}")
                        pack_qty_ref = st.number_input(f"Quantidade da Embalagem ({base_unit})", min_value=0.01, step=0.01, key=f"pq_ref_{ingredient_id}")
                        supplier_ref = st.text_input("Fornecedor (opcional)", key=f"sup_ref_{ingredient_id}")
                        
                        if st.form_submit_button("Definir Preço de Referência"):
                            try:
                                api.create_ingredient_price(
                                    ingredient_id,
                                    pack_price=pack_price_ref,
                                    pack_quantity=pack_qty_ref,
                                    pack_unit=base_unit,
                                    price_type="reference",
                                    supplier_name=supplier_ref if supplier_ref else None
                                )
                                st.success("Preço de referência atualizado!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro: {str(e)}")
                
                # Price history
                if prices:
                    st.markdown("---")
                    st.subheader("Histórico de Preços")
                    price_history = []
                    for p in sorted(prices, key=lambda x: x["effective_from"], reverse=True):
                        price_history.append({
                            "Data": datetime.fromisoformat(p["effective_from"].replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M"),
                            "Tipo": p["price_type"].capitalize(),
                            "Preço Embal.": f"${p['pack_price']:.2f}",
                            "Qtd. Embal.": f"{p['pack_quantity']:.2f} {p['pack_unit']}",
                            "Custo Unit.": f"${p['unit_cost']:.4f}",
                            "Ativo": "✅" if p["is_active"] else "❌",
                            "Fornecedor": p.get("supplier_name", "N/A")
                        })
                    st.dataframe(pd.DataFrame(price_history), use_container_width=True)
    
    except Exception as e:
        st.error(f"Erro ao carregar ingredientes: {str(e)}")

# ==================== Tab 2: Add New Ingredient ====================
with tab2:
    st.subheader("Adicionar Novo Ingrediente")
    
    with st.form("add_ingredient_form"):
        name = st.text_input("Nome do Ingrediente *", placeholder="ex: Farinha, Leite, Ovos")
        base_unit = st.selectbox("Unidade Base *", options=["g", "ml", "unit"], 
                                 help="g = gramas, ml = mililitros, unit = peças/unidades")
        
        st.markdown("**Nota:** Pode definir os preços após criar o ingrediente.")
        
        submitted = st.form_submit_button("Adicionar Ingrediente")
        
        if submitted:
            if not name:
                st.error("Por favor, insira o nome do ingrediente")
            else:
                try:
                    ingredient = api.create_ingredient(name=name, base_unit=base_unit)
                    st.success(f"✅ Ingrediente '{ingredient['name']}' criado com sucesso!")
                    st.info("Vá para a aba 'Todos os Ingredientes' para definir os preços.")
                except Exception as e:
                    st.error(f"Erro ao criar ingrediente: {str(e)}")
