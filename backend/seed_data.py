"""
Script de inicialização para popular a base de dados com dados de exemplo
Execute após a primeira configuração para testar a aplicação
"""
import sys
sys.path.append('.')

from backend.database import SessionLocal, init_db
from backend.services import IngredientService, IngredientPriceService, ProductService, RecipeService

def seed_data():
    """Popular base de dados com dados de exemplo"""
    
    # Initialize database
    init_db()
    db = SessionLocal()
    
    try:
        print("Iniciando população de dados...")
        
        # Criar ingredientes
        print("\n1. Criando ingredientes...")
        
        farinha = IngredientService.create(db, "Farinha", "g")
        print(f"   ✓ Criado: {farinha.name}")
        
        acucar = IngredientService.create(db, "Açúcar", "g")
        print(f"   ✓ Criado: {acucar.name}")
        
        manteiga = IngredientService.create(db, "Manteiga", "g")
        print(f"   ✓ Criado: {manteiga.name}")
        
        ovos = IngredientService.create(db, "Ovos", "unit")
        print(f"   ✓ Criado: {ovos.name}")
        
        leite = IngredientService.create(db, "Leite", "ml")
        print(f"   ✓ Criado: {leite.name}")
        
        chocolate = IngredientService.create(db, "Chocolate em Pó", "g")
        print(f"   ✓ Criado: {chocolate.name}")
        
        fermento = IngredientService.create(db, "Fermento em Pó", "g")
        print(f"   ✓ Criado: {fermento.name}")
        
        cafe = IngredientService.create(db, "Café em Grão", "g")
        print(f"   ✓ Criado: {cafe.name}")
        
        nata = IngredientService.create(db, "Natas", "ml")
        print(f"   ✓ Criado: {nata.name}")
        
        canela = IngredientService.create(db, "Canela", "g")
        print(f"   ✓ Criado: {canela.name}")
        
        # Definir preços atuais
        print("\n2. Definindo preços atuais...")
        
        IngredientPriceService.create_price(db, farinha.id, 
            pack_price=1.20, pack_quantity=1000, pack_unit="g", 
            price_type="current", supplier_name="Padaria Central")
        print(f"   ✓ Preço atual definido para {farinha.name}")
        
        IngredientPriceService.create_price(db, acucar.id,
            pack_price=0.95, pack_quantity=1000, pack_unit="g",
            price_type="current", supplier_name="Açúcar do Porto")
        print(f"   ✓ Preço atual definido para {acucar.name}")
        
        IngredientPriceService.create_price(db, manteiga.id,
            pack_price=3.50, pack_quantity=250, pack_unit="g",
            price_type="current", supplier_name="Lacticínios Silva")
        print(f"   ✓ Preço atual definido para {manteiga.name}")
        
        IngredientPriceService.create_price(db, ovos.id,
            pack_price=2.80, pack_quantity=12, pack_unit="unit",
            price_type="current", supplier_name="Ovos Frescos Lda")
        print(f"   ✓ Preço atual definido para {ovos.name}")
        
        IngredientPriceService.create_price(db, leite.id,
            pack_price=0.85, pack_quantity=1000, pack_unit="ml",
            price_type="current", supplier_name="Lacticínios Silva")
        print(f"   ✓ Preço atual definido para {leite.name}")
        
        IngredientPriceService.create_price(db, chocolate.id,
            pack_price=4.50, pack_quantity=200, pack_unit="g",
            price_type="current", supplier_name="Chocolates Portugueses")
        print(f"   ✓ Preço atual definido para {chocolate.name}")
        
        IngredientPriceService.create_price(db, fermento.id,
            pack_price=1.80, pack_quantity=100, pack_unit="g",
            price_type="current", supplier_name="Ingredientes Pro")
        print(f"   ✓ Preço atual definido para {fermento.name}")
        
        IngredientPriceService.create_price(db, cafe.id,
            pack_price=8.50, pack_quantity=250, pack_unit="g",
            price_type="current", supplier_name="Café Delta")
        print(f"   ✓ Preço atual definido para {cafe.name}")
        
        IngredientPriceService.create_price(db, nata.id,
            pack_price=1.60, pack_quantity=200, pack_unit="ml",
            price_type="current", supplier_name="Lacticínios Silva")
        print(f"   ✓ Preço atual definido para {nata.name}")
        
        IngredientPriceService.create_price(db, canela.id,
            pack_price=2.20, pack_quantity=50, pack_unit="g",
            price_type="current", supplier_name="Especiarias Porto")
        print(f"   ✓ Preço atual definido para {canela.name}")
        
        # Definir preços de referência (ligeiramente mais baixos)
        print("\n3. Definindo preços de referência...")
        
        IngredientPriceService.create_price(db, farinha.id,
            pack_price=1.10, pack_quantity=1000, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {farinha.name}")
        
        IngredientPriceService.create_price(db, acucar.id,
            pack_price=0.85, pack_quantity=1000, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {acucar.name}")
        
        IngredientPriceService.create_price(db, manteiga.id,
            pack_price=3.20, pack_quantity=250, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {manteiga.name}")
        
        IngredientPriceService.create_price(db, ovos.id,
            pack_price=2.50, pack_quantity=12, pack_unit="unit",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {ovos.name}")
        
        IngredientPriceService.create_price(db, leite.id,
            pack_price=0.75, pack_quantity=1000, pack_unit="ml",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {leite.name}")
        
        IngredientPriceService.create_price(db, chocolate.id,
            pack_price=4.20, pack_quantity=200, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {chocolate.name}")
        
        IngredientPriceService.create_price(db, fermento.id,
            pack_price=1.60, pack_quantity=100, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {fermento.name}")
        
        IngredientPriceService.create_price(db, cafe.id,
            pack_price=7.90, pack_quantity=250, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {cafe.name}")
        
        IngredientPriceService.create_price(db, nata.id,
            pack_price=1.45, pack_quantity=200, pack_unit="ml",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {nata.name}")
        
        IngredientPriceService.create_price(db, canela.id,
            pack_price=2.00, pack_quantity=50, pack_unit="g",
            price_type="reference")
        print(f"   ✓ Preço de referência definido para {canela.name}")
        
        # Criar produtos
        print("\n4. Criando produtos...")
        
        bolo_chocolate = ProductService.create(db, "Bolo de Chocolate")
        print(f"   ✓ Criado: {bolo_chocolate.name}")
        
        croissant = ProductService.create(db, "Croissant")
        print(f"   ✓ Criado: {croissant.name}")
        
        pastel_nata = ProductService.create(db, "Pastel de Nata")
        print(f"   ✓ Criado: {pastel_nata.name}")
        
        cafe_expresso = ProductService.create(db, "Café Expresso")
        print(f"   ✓ Criado: {cafe_expresso.name}")
        
        cappuccino = ProductService.create(db, "Cappuccino")
        print(f"   ✓ Criado: {cappuccino.name}")
        
        # Criar receitas
        print("\n5. Criando receitas...")
        
        # Receita Bolo de Chocolate (1 bolo grande - 8 fatias)
        bolo_chocolate_recipe = [
            {"ingredient_id": farinha.id, "quantity": 300, "unit": "g"},
            {"ingredient_id": acucar.id, "quantity": 200, "unit": "g"},
            {"ingredient_id": chocolate.id, "quantity": 50, "unit": "g"},
            {"ingredient_id": manteiga.id, "quantity": 150, "unit": "g"},
            {"ingredient_id": ovos.id, "quantity": 3, "unit": "unit"},
            {"ingredient_id": leite.id, "quantity": 200, "unit": "ml"},
            {"ingredient_id": fermento.id, "quantity": 10, "unit": "g"}
        ]
        RecipeService.replace_recipe(db, bolo_chocolate.id, bolo_chocolate_recipe)
        print(f"   ✓ Receita criada para {bolo_chocolate.name} ({len(bolo_chocolate_recipe)} ingredientes)")
        
        # Receita Croissant (1 unidade)
        croissant_recipe = [
            {"ingredient_id": farinha.id, "quantity": 80, "unit": "g"},
            {"ingredient_id": manteiga.id, "quantity": 40, "unit": "g"},
            {"ingredient_id": acucar.id, "quantity": 10, "unit": "g"},
            {"ingredient_id": leite.id, "quantity": 30, "unit": "ml"},
            {"ingredient_id": ovos.id, "quantity": 0.2, "unit": "unit"},
            {"ingredient_id": fermento.id, "quantity": 2, "unit": "g"}
        ]
        RecipeService.replace_recipe(db, croissant.id, croissant_recipe)
        print(f"   ✓ Receita criada para {croissant.name} ({len(croissant_recipe)} ingredientes)")
        
        # Receita Pastel de Nata (1 unidade)
        pastel_nata_recipe = [
            {"ingredient_id": farinha.id, "quantity": 30, "unit": "g"},
            {"ingredient_id": manteiga.id, "quantity": 15, "unit": "g"},
            {"ingredient_id": nata.id, "quantity": 40, "unit": "ml"},
            {"ingredient_id": acucar.id, "quantity": 20, "unit": "g"},
            {"ingredient_id": ovos.id, "quantity": 0.5, "unit": "unit"},
            {"ingredient_id": leite.id, "quantity": 30, "unit": "ml"},
            {"ingredient_id": canela.id, "quantity": 0.5, "unit": "g"}
        ]
        RecipeService.replace_recipe(db, pastel_nata.id, pastel_nata_recipe)
        print(f"   ✓ Receita criada para {pastel_nata.name} ({len(pastel_nata_recipe)} ingredientes)")
        
        # Receita Café Expresso (1 chávena)
        cafe_expresso_recipe = [
            {"ingredient_id": cafe.id, "quantity": 7, "unit": "g"}
        ]
        RecipeService.replace_recipe(db, cafe_expresso.id, cafe_expresso_recipe)
        print(f"   ✓ Receita criada para {cafe_expresso.name} ({len(cafe_expresso_recipe)} ingredientes)")
        
        # Receita Cappuccino (1 chávena)
        cappuccino_recipe = [
            {"ingredient_id": cafe.id, "quantity": 7, "unit": "g"},
            {"ingredient_id": leite.id, "quantity": 120, "unit": "ml"}
        ]
        RecipeService.replace_recipe(db, cappuccino.id, cappuccino_recipe)
        print(f"   ✓ Receita criada para {cappuccino.name} ({len(cappuccino_recipe)} ingredientes)")
        
        db.commit()
        print("\n✅ Base de dados preenchida com sucesso!")
        print("\nAgora pode executar a aplicação e explorar os dados de exemplo.")
        print("\nPara iniciar:")
        print("  1. Backend: python -m uvicorn backend.main:app --reload")
        print("  2. Frontend: streamlit run ui/app.py")
        print("  OU: Execute run_local.bat")
        
    except Exception as e:
        print(f"\n❌ Erro ao preencher a base de dados: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
