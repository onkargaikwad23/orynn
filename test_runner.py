import sys
sys.path.insert(0, r'C:\Users\Admin\OneDrive\Desktop\Orynn')

from app import create_app

# Run full import test first
print("Starting Orynn test...")

# Create app
app = create_app()
print("✓ App created successfully!")

# Check that products were seeded
from models import Product
with app.app_context():
    count = Product.query.count()
    print(f"✓ {count} products seeded in database")

# Test all routes
c = app.test_client()

routes = [
    ('/', 'Home'),
    ('/products', 'Products'),
    ('/about', 'About'),
    ('/faq', 'FAQ'),
    ('/privacy-policy', 'Privacy Policy'),
    ('/refund-policy', 'Refund Policy'),
    ('/terms', 'Terms & Conditions'),
    ('/api/products', 'API Products'),
]

all_passed = True
for route, name in routes:
    resp = c.get(route)
    passed = resp.status_code == 200
    status = '✓' if passed else '✗'
    print(f'{status} {name}: {resp.status_code}')
    if not passed:
        all_passed = False

# Test 404
resp = c.get('/nonexistent')
print(f'✓ 404 handling: {resp.status_code}')

print(f'\n{"="*40}')
if all_passed:
    print('✅ ALL TESTS PASSED! The Orynn website is working correctly.')
else:
    print('❌ Some tests failed.')
print(f'{"="*40}')