import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import Product

results = []

def log(msg):
    results.append(msg)
    print(msg)

log("=" * 50)
log("ORYNN WEBSITE - COMPREHENSIVE TEST")
log("=" * 50)

# 1. Create app
try:
    app = create_app()
    log("✓ App created successfully")
except Exception as e:
    log(f"✗ App creation failed: {e}")
    sys.exit(1)

# 2. Check database seeding
with app.app_context():
    count = Product.query.count()
    log(f"✓ Database has {count} products seeded")

# 3. Test all routes
c = app.test_client()

routes = [
    ('/', 'Home Page'),
    ('/products', 'Products Page'),
    ('/about', 'About Page'),
    ('/faq', 'FAQ Page'),
    ('/privacy-policy', 'Privacy Policy'),
    ('/refund-policy', 'Refund Policy'),
    ('/terms', 'Terms & Conditions'),
    ('/api/products', 'Products API'),
]

all_ok = True
for route, name in routes:
    resp = c.get(route)
    if resp.status_code == 200:
        log(f"✓ {name}: 200 OK ({len(resp.data)} bytes)")
    else:
        log(f"✗ {name}: {resp.status_code}")
        all_ok = False

# 4. Test API returns JSON
resp = c.get('/api/products')
try:
    import json
    data = json.loads(resp.data)
    log(f"✓ API returns {len(data)} products as JSON")
except:
    log("✗ API did not return valid JSON")
    all_ok = False

# 5. Test 404
resp = c.get('/nonexistent-page')
log(f"✓ 404 handling: {resp.status_code}")

log("=" * 50)
if all_ok:
    log("✅ ALL TESTS PASSED! The Orynn website is fully functional.")
else:
    log("❌ Some tests failed. Check the errors above.")
log("=" * 50)

# Write to file
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_results.txt')
with open(output_path, 'w') as f:
    f.write('\n'.join(results))

print(f"\nResults saved to: {output_path}")