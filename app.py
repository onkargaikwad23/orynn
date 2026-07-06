import os
import stripe
import json
import logging
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from config import Config
from models import db, Product, Order

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    # Stripe configuration
    stripe.api_key = app.config['STRIPE_SECRET_KEY']
    stripe_webhook_secret = os.environ.get('STRIPE_WEBHOOK_SECRET', '')
    
    with app.app_context():
        db.create_all()
        # Seed products if empty
        if Product.query.count() == 0:
            seed_products()
    
    # ========== Routes ==========
    
    @app.route('/')
    def home():
        products = Product.query.limit(4).all()
        return render_template('home.html', products=products, 
                             stripe_key=app.config['STRIPE_PUBLISHABLE_KEY'])
    
    @app.route('/products')
    def products():
        category = request.args.get('category')
        if category:
            all_products = Product.query.filter_by(category=category).all()
        else:
            all_products = Product.query.all()
        categories = [c[0] for c in db.session.query(Product.category).distinct().all()]
        return render_template('products.html', products=all_products, 
                             categories=categories, current_category=category,
                             stripe_key=app.config['STRIPE_PUBLISHABLE_KEY'])
    
    @app.route('/product/<int:product_id>')
    def product_detail(product_id):
        product = Product.query.get_or_404(product_id)
        return render_template('product_detail.html', product=product,
                             stripe_key=app.config['STRIPE_PUBLISHABLE_KEY'])
    
    @app.route('/about')
    def about():
        return render_template('about.html')
    
    @app.route('/faq')
    def faq():
        return render_template('faq.html')
    
    @app.route('/privacy-policy')
    def privacy_policy():
        return render_template('privacy_policy.html')
    
    @app.route('/refund-policy')
    def refund_policy():
        return render_template('refund_policy.html')
    
    @app.route('/terms')
    def terms():
        return render_template('terms.html')
    
    @app.route('/cart')
    def cart():
        return render_template('cart.html', stripe_key=app.config['STRIPE_PUBLISHABLE_KEY'])
    
    @app.route('/create-checkout-session', methods=['POST'])
    def create_checkout_session():
        try:
            data = request.get_json()
            cart_items = data.get('items', [])
            customer_info = data.get('customer', {})
            
            if not cart_items:
                return jsonify({'error': 'Cart is empty'}), 400
            
            line_items = []
            total = 0
            items_for_db = []
            
            for item in cart_items:
                product = Product.query.get(item['id'])
                if not product:
                    continue
                    
                price_in_cents = int(product.price * 100)
                quantity = item.get('quantity', 1)
                
                line_items.append({
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': product.name,
                            'description': product.description[:100],
                        },
                        'unit_amount': price_in_cents,
                    },
                    'quantity': quantity,
                })
                
                total += product.price * quantity
                items_for_db.append({
                    'product_id': product.id,
                    'name': product.name,
                    'price': product.price,
                    'quantity': quantity
                })
            
            # Store order info in session
            session['pending_order'] = {
                'customer_name': customer_info.get('name', 'Guest'),
                'customer_email': customer_info.get('email', 'guest@example.com'),
                'customer_address': customer_info.get('address', ''),
                'items': json.dumps(items_for_db),
                'total': total
            }
            
            # Create Stripe Checkout Session
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                customer_email=customer_info.get('email'),
                metadata={
                    'order_items': json.dumps(items_for_db),
                    'customer_name': customer_info.get('name', 'Guest'),
                    'customer_address': customer_info.get('address', ''),
                },
                success_url=url_for('payment_success', _external=True) + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=url_for('cart', _external=True),
            )
            
            logger.info(f"Checkout session created: {checkout_session.id}")
            return jsonify({'sessionId': checkout_session.id})
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {str(e)}")
            return jsonify({'error': 'Payment service error. Please try again.'}), 500
        except Exception as e:
            logger.error(f"Checkout error: {str(e)}")
            return jsonify({'error': 'An unexpected error occurred.'}), 500
    
    @app.route('/payment-success')
    def payment_success():
        session_id = request.args.get('session_id')
        
        if not session_id:
            return redirect(url_for('products'))
        
        # Verify the session with Stripe
        try:
            checkout_session = stripe.checkout.Session.retrieve(session_id)
            
            if checkout_session.payment_status == 'paid':
                # Check if order already exists
                existing_order = Order.query.filter_by(stripe_payment_id=session_id).first()
                if existing_order:
                    return render_template('payment_success.html', order=existing_order)
                
                # Create order from session metadata
                metadata = checkout_session.metadata
                items = json.loads(metadata.get('order_items', '[]'))
                total = sum(item['price'] * item['quantity'] for item in items)
                
                order = Order(
                    customer_name=metadata.get('customer_name', 'Guest'),
                    customer_email=checkout_session.customer_details.email or 'guest@example.com',
                    customer_address=metadata.get('customer_address', ''),
                    items=json.dumps(items),
                    total=total,
                    stripe_payment_id=session_id,
                    status='Completed'
                )
                db.session.add(order)
                db.session.commit()
                
                flash('Payment successful! Your order has been placed.', 'success')
                return render_template('payment_success.html', order=order)
            else:
                flash('Payment was not completed. Please try again.', 'danger')
                return redirect(url_for('cart'))
                
        except Exception as e:
            logger.error(f"Payment success error: {str(e)}")
            
            # Fallback to session-based order
            if 'pending_order' in session:
                order_data = session.pop('pending_order')
                try:
                    order = Order(
                        customer_name=order_data['customer_name'],
                        customer_email=order_data['customer_email'],
                        customer_address=order_data['customer_address'],
                        items=order_data['items'],
                        total=order_data['total'],
                        stripe_payment_id=session_id,
                        status='Completed'
                    )
                    db.session.add(order)
                    db.session.commit()
                    flash('Payment successful! Your order has been placed.', 'success')
                    return render_template('payment_success.html', order=order)
                except Exception as e2:
                    logger.error(f"Fallback order error: {str(e2)}")
                    flash('Order confirmed! We will process it shortly.', 'success')
                    return render_template('payment_success.html', order=None)
            
            return redirect(url_for('products'))
    
    @app.route('/stripe-webhook', methods=['POST'])
    def stripe_webhook():
        """Handle Stripe webhook events for reliable payment processing."""
        payload = request.get_data()
        sig_header = request.headers.get('Stripe-Signature')
        
        if not sig_header:
            return jsonify({'error': 'No signature header'}), 400
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, stripe_webhook_secret
            )
        except ValueError:
            return jsonify({'error': 'Invalid payload'}), 400
        except stripe.error.SignatureVerificationError:
            return jsonify({'error': 'Invalid signature'}), 400
        
        # Handle the checkout.session.completed event
        if event['type'] == 'checkout.session.completed':
            session_obj = event['data']['object']
            
            # Check if order already exists
            existing = Order.query.filter_by(stripe_payment_id=session_obj['id']).first()
            if existing:
                return jsonify({'status': 'already_processed'}), 200
            
            # Create order from session
            metadata = session_obj.get('metadata', {})
            items = json.loads(metadata.get('order_items', '[]'))
            total = sum(item['price'] * item['quantity'] for item in items)
            
            customer_details = session_obj.get('customer_details', {})
            
            order = Order(
                customer_name=metadata.get('customer_name', 'Guest'),
                customer_email=customer_details.get('email', 'guest@example.com'),
                customer_address=metadata.get('customer_address', ''),
                items=json.dumps(items),
                total=total,
                stripe_payment_id=session_obj['id'],
                status='Completed'
            )
            db.session.add(order)
            db.session.commit()
            
            logger.info(f"Webhook: Order created for session {session_obj['id']}")
        
        return jsonify({'status': 'success'}), 200
    
    @app.route('/api/products')
    def api_products():
        products = Product.query.all()
        return jsonify([{
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'price': p.price,
            'image_url': p.image_url,
            'category': p.category,
            'stock': p.stock
        } for p in products])
    
    @app.route('/api/orders')
    def api_orders():
        """Admin endpoint to view orders."""
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return jsonify([{
            'id': o.id,
            'customer_name': o.customer_name,
            'customer_email': o.customer_email,
            'total': o.total,
            'status': o.status,
            'created_at': o.created_at.isoformat(),
            'items': o.get_items()
        } for o in orders])
    
    return app

def seed_products():
    products_data = [
        {
            'name': 'Cosmic Energy Tee',
            'description': 'Channel the infinite energy of the universe with this premium cotton t-shirt. Features a stunning galaxy print with gold foil affirmations: "I am limitless, I am energy, I am the universe."',
            'price': 34.99,
            'image_url': '/static/images/cosmic-energy-tee.jpg',
            'category': 'T-Shirts',
            'stock': 25
        },
        {
            'name': 'Stellar Affirmations Hoodie',
            'description': 'Stay warm while the universe has your back. This ultra-comfortable hoodie features constellation patterns with empowering affirmations on the sleeve. "The stars align for me."',
            'price': 59.99,
            'image_url': '/static/images/stellar-hoodie.jpg',
            'category': 'Hoodies',
            'stock': 15
        },
        {
            'name': 'Galaxy Dreamer Cap',
            'description': 'Top off your look with cosmic vibes. Embroidered with the Orynn logo and a subtle galaxy pattern. Adjustable strap fits all sizes.',
            'price': 24.99,
            'image_url': '/static/images/galaxy-cap.jpg',
            'category': 'Accessories',
            'stock': 30
        },
        {
            'name': 'Nebula Flow Tote Bag',
            'description': 'Carry your universe with you. Durable canvas tote with a beautiful nebula design and the affirmation: "I attract abundance from the universe."',
            'price': 19.99,
            'image_url': '/static/images/nebula-tote.jpg',
            'category': 'Accessories',
            'stock': 20
        },
        {
            'name': 'Astral Alignment Long Sleeve',
            'description': 'Align your energy with the cosmos. Long sleeve tee featuring planetary alignment artwork with the words: "Everything in the universe is within me."',
            'price': 44.99,
            'image_url': '/static/images/astral-longsleeve.jpg',
            'category': 'T-Shirts',
            'stock': 20
        },
        {
            'name': 'Moon Phase Manifestation Tee',
            'description': 'Track the phases and manifest your dreams. Features all 8 moon phases with affirmations for each phase. "As above, so below."',
            'price': 34.99,
            'image_url': '/static/images/moon-phase-tee.jpg',
            'category': 'T-Shirts',
            'stock': 25
        },
        {
            'name': 'Orynn Universe Crewneck',
            'description': 'The signature Orynn crewneck sweatshirt. Features the Orynn logo surrounded by stars and the affirmation: "I am a universe in human form." Heavyweight cotton for maximum comfort.',
            'price': 64.99,
            'image_url': '/static/images/orynn-crewneck.jpg',
            'category': 'Hoodies',
            'stock': 12
        },
        {
            'name': 'Cosmic Affirmation Cards (Set)',
            'description': 'Set of 12 beautifully designed affirmation cards with universe themes. Each card has a unique galaxy artwork and empowering message. Perfect for daily manifestation practice.',
            'price': 14.99,
            'image_url': '/static/images/affirmation-cards.jpg',
            'category': 'Accessories',
            'stock': 50
        }
    ]
    
    for p_data in products_data:
        product = Product(**p_data)
        db.session.add(product)
    
    db.session.commit()
    print('Products seeded successfully!')

# Create the app instance at module level for gunicorn
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
