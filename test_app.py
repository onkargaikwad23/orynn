from app import create_app

app = create_app()
print('App created successfully!')

with app.test_client() as c:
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
    
    all_ok = True
    for route, name in routes:
        r = c.get(route)
        status = '✓' if r.status_code == 200 else '✗'
        print(f'{status} {name}: {r.status_code} ({len(r.data)} bytes)')
        if r.status_code != 200:
            all_ok = False
    
    if all_ok:
        print('\n✅ All routes working!')
    else:
        print('\n❌ Some routes failed!')