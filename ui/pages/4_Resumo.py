import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import ui.utils as api
from datetime import datetime

st.set_page_config(page_title="Resumo", page_icon="📊", layout="wide")

st.title("📊 Resumo de Custos")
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
    # Get cost summary
    summary = api.get_costs_summary(mode=mode)
    
    products_data = summary.get("products", [])
    grand_total = summary.get("grand_total", 0)
    
    # Display grand total prominently
    mode_label = "Atual" if mode == "current" else "Referência"
    st.markdown(f"## Total Geral (Preços {mode_label})")
    st.metric("Custo Total de Todos os Produtos Ativos", f"${grand_total:.2f}", 
              help="Soma dos custos de todos os produtos ativos")
    
    st.markdown("---")
    
    # Display products table
    st.subheader("Divisão de Custos por Produto")
    
    if not products_data:
        st.info("Não foram encontrados produtos. Adicione produtos na página de Produtos.")
    else:
        # Prepare data for display
        df_data = []
        for prod in products_data:
            cost = prod.get("total_cost")
            df_data.append({
                "ID do Produto": prod["product_id"],
                "Nome do Produto": prod["product_name"],
                "Custo": f"${cost:.2f}" if cost is not None else "N/A"
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        # Show chart if we have data
        products_with_costs = [p for p in products_data if p.get("total_cost") is not None]
        
        if products_with_costs:
            st.markdown("---")
            st.subheader("Distribuição de Custos")
            
            # Create bar chart data
            chart_data = pd.DataFrame({
                "Produto": [p["product_name"] for p in products_with_costs],
                "Custo ($)": [p["total_cost"] for p in products_with_costs]
            })
            
            st.bar_chart(chart_data.set_index("Produto"))
        
        # Detailed breakdown section
        st.markdown("---")
        st.subheader("Detalhamento por Produto")
        
        # Select product for detailed view
        product_names = {p["product_name"]: p["product_id"] for p in products_data}
        selected_product = st.selectbox("Selecione o produto para detalhamento:", list(product_names.keys()))
        
        if selected_product:
            product_id = product_names[selected_product]
            
            try:
                cost_data = api.get_product_cost(product_id, mode=mode)
                
                st.markdown(f"### {selected_product}")
                
                # Show breakdown
                breakdown = cost_data.get("breakdown", [])
                
                if breakdown:
                    breakdown_df = []
                    for item in breakdown:
                        unit_cost = item.get("unit_cost")
                        item_cost = item.get("item_cost")
                        
                        breakdown_df.append({
                            "Ingrediente": item["ingredient_name"],
                            "Quantidade": f"{item['quantity']:.2f} {item['unit']}",
                            "Custo Unitário": f"${unit_cost:.4f}" if unit_cost is not None else "Sem preço definido",
                            "Custo do Item": f"${item_cost:.2f}" if item_cost is not None else "N/A"
                        })
                    
                    st.dataframe(pd.DataFrame(breakdown_df), use_container_width=True)
                    
                    total = cost_data.get("total_cost")
                    if total is not None:
                        st.success(f"**Total do Produto:** ${total:.2f}")
                    else:
                        st.warning("Alguns ingredientes não têm preços definidos")
                else:
                    st.info("Não há receita definida para este produto")
            
            except Exception as e:
                st.error(f"Erro ao carregar detalhamento: {str(e)}")
    
    # Comparison section
    st.markdown("---")
    st.subheader("Comparação de Preços")
    
    col1, col2, col3 = st.columns(3)
    
    try:
        current_summary = api.get_costs_summary(mode="current")
        reference_summary = api.get_costs_summary(mode="reference")
        
        current_total = current_summary.get("grand_total", 0)
        reference_total = reference_summary.get("grand_total", 0)
        
        with col1:
            st.metric("Preços Atuais", f"${current_total:.2f}")
        
        with col2:
            st.metric("Preços de Referência", f"${reference_total:.2f}")
        
        with col3:
            if reference_total > 0:
                diff = current_total - reference_total
                diff_pct = (diff / reference_total) * 100
                st.metric("Diferença", f"${diff:.2f}", f"{diff_pct:+.1f}%")
            else:
                st.metric("Diferença", "N/A")
        
        # Comparison table
        if current_summary.get("products") and reference_summary.get("products"):
            st.markdown("#### Comparação Produto por Produto")
            
            # Create comparison dict
            current_dict = {p["product_id"]: p for p in current_summary["products"]}
            reference_dict = {p["product_id"]: p for p in reference_summary["products"]}
            
            comparison_data = []
            for prod_id in current_dict.keys():
                current_cost = current_dict[prod_id].get("total_cost")
                reference_cost = reference_dict.get(prod_id, {}).get("total_cost")
                
                if current_cost is not None and reference_cost is not None:
                    diff = current_cost - reference_cost
                    diff_pct = (diff / reference_cost * 100) if reference_cost > 0 else 0
                    
                    comparison_data.append({
                        "Produto": current_dict[prod_id]["product_name"],
                        "Atual": f"${current_cost:.2f}",
                        "Referência": f"${reference_cost:.2f}",
                        "Diferença": f"${diff:.2f}",
                        "Variação": f"{diff_pct:+.1f}%"
                    })
            
            if comparison_data:
                st.dataframe(pd.DataFrame(comparison_data), use_container_width=True)
    
    except Exception as e:
        st.error(f"Erro ao carregar comparação: {str(e)}")
    
    # Export section
    st.markdown("---")
    st.subheader("Exportar Dados")
    
    col_exp1, col_exp2 = st.columns(2)
    
    with col_exp1:
        st.markdown("**Descarregar Resumo como CSV**")
        if products_data:
            csv_data = pd.DataFrame([
                {
                    "Produto": p["product_name"],
                    "Custo": p.get("total_cost", "N/A")
                }
                for p in products_data
            ])
            
            csv_string = csv_data.to_csv(index=False)
            st.download_button(
                label="Descarregar CSV",
                data=csv_string,
                file_name=f"resumo_custos_{mode}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col_exp2:
        st.markdown("**Informações do Relatório**")
        mode_label = "Atual" if mode == "current" else "Referência"
        st.text(f"Modo: {mode_label}")
        st.text(f"Produtos: {len(products_data)}")
        st.text(f"Total Geral: ${grand_total:.2f}")
        st.text(f"Gerado: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

except Exception as e:
    st.error(f"Erro ao carregar resumo: {str(e)}")
