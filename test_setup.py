"""
Simple test script to verify the application works
Run this after setup to ensure everything is configured correctly
"""
import sys
sys.path.append('.')

def test_imports():
    """Test that all required packages can be imported"""
    print("Testing imports...")
    
    try:
        import fastapi
        print("  ✓ FastAPI")
    except ImportError as e:
        print(f"  ✗ FastAPI: {e}")
        return False
    
    try:
        import uvicorn
        print("  ✓ Uvicorn")
    except ImportError as e:
        print(f"  ✗ Uvicorn: {e}")
        return False
    
    try:
        import sqlalchemy
        print("  ✓ SQLAlchemy")
    except ImportError as e:
        print(f"  ✗ SQLAlchemy: {e}")
        return False
    
    try:
        import streamlit
        print("  ✓ Streamlit")
    except ImportError as e:
        print(f"  ✗ Streamlit: {e}")
        return False
    
    try:
        import requests
        print("  ✓ Requests")
    except ImportError as e:
        print(f"  ✗ Requests: {e}")
        return False
    
    return True


def test_database():
    """Test database initialization"""
    print("\nTesting database...")
    
    try:
        from backend.database import init_db, SessionLocal
        from backend.models import Ingredient, Product
        
        # Initialize database
        init_db()
        print("  ✓ Database initialized")
        
        # Test session
        db = SessionLocal()
        try:
            # Query ingredients
            ingredients = db.query(Ingredient).count()
            products = db.query(Product).count()
            print(f"  ✓ Database accessible ({ingredients} ingredients, {products} products)")
        finally:
            db.close()
        
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False


def test_api():
    """Test API can be imported and configured"""
    print("\nTesting API...")
    
    try:
        from backend.main import app
        print("  ✓ API app created")
        
        # Check routes
        routes = [route.path for route in app.routes]
        required_routes = ["/ingredients", "/products", "/costs/summary"]
        
        for route in required_routes:
            if route in routes:
                print(f"  ✓ Route exists: {route}")
            else:
                print(f"  ✗ Route missing: {route}")
                return False
        
        return True
    except Exception as e:
        print(f"  ✗ API error: {e}")
        return False


def test_services():
    """Test business logic services"""
    print("\nTesting services...")
    
    try:
        from backend.database import SessionLocal, init_db
        from backend.services import IngredientService, ProductService
        
        init_db()
        db = SessionLocal()
        
        try:
            # Test ingredient service
            ingredients = IngredientService.get_all(db)
            print(f"  ✓ IngredientService works ({len(ingredients)} ingredients)")
            
            # Test product service
            products = ProductService.get_all(db)
            print(f"  ✓ ProductService works ({len(products)} products)")
            
            return True
        finally:
            db.close()
    except Exception as e:
        print(f"  ✗ Services error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("Restaurant Cost Calculator - System Test")
    print("=" * 50)
    print()
    
    all_passed = True
    
    # Run tests
    if not test_imports():
        all_passed = False
        print("\n⚠️  Some imports failed. Run: pip install -r requirements.txt")
    
    if not test_database():
        all_passed = False
        print("\n⚠️  Database test failed. Check backend/database.py")
    
    if not test_api():
        all_passed = False
        print("\n⚠️  API test failed. Check backend/main.py")
    
    if not test_services():
        all_passed = False
        print("\n⚠️  Services test failed. Check backend/services.py")
    
    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All tests passed!")
        print("\nYou can now run the application:")
        print("  • Backend: python -m uvicorn backend.main:app --reload")
        print("  • Frontend: streamlit run ui/app.py")
        print("  • Or use: run_local.bat")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    print("=" * 50)
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
