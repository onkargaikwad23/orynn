# ✦ ORYNN UNIVERSE — Cosmic Apparel Brand

## 🌌 One-Click Deploy to Render (Recommended)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

### Quick Deploy Steps:

**1. Push to GitHub:**
```bash
cd "C:\Users\Admin\OneDrive\Desktop\Orynn"
git init
git add .
git commit -m "Initial commit - Orynn Universe"
```

Create a repo at https://github.com/new then:
```bash
git remote add origin https://github.com/YOUR_USERNAME/orynn.git
git branch -M main
git push -u origin main
```

**2. Deploy on Render (Free):**
- Go to https://dashboard.render.com
- Click **"New +"** → **"Web Service"**
- Connect your GitHub repo
- Settings:
  - **Name:** `orynn`
  - **Environment:** `Python`
  - **Build Command:** `pip install -r requirements.txt`
  - **Start Command:** `gunicorn run:app --bind 0.0.0.0:$PORT --workers 4`
- Add Environment Variables:

| Variable | Value |
|----------|-------|
| `SECRET_KEY` | (generate a random string) |
| `STRIPE_PUBLISHABLE_KEY` | `pk_live_YOUR_KEY` |
| `STRIPE_SECRET_KEY` | `sk_live_YOUR_KEY` |
| `STRIPE_WEBHOOK_SECRET` | `whsec_YOUR_KEY` |
| `FLASK_ENV` | `production` |

**3. Set up Stripe Webhook:**
- After deployment, go to https://dashboard.stripe.com/webhooks
- Add endpoint: `https://your-app-name.onrender.com/stripe-webhook`
- Select event: `checkout.session.completed`
- Copy the signing secret to your Render env vars

**4. Visit your live site:** `https://your-app-name.onrender.com`

---

## 🚀 Alternative: Deploy on Railway (Free)

1. Go to https://railway.app
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Connect your repo
4. Add environment variables (same as Render above)
5. Start command auto-detected from Procfile
6. Your site will be live at `https://your-app-name.up.railway.app`

## 🚀 Alternative: Deploy on PythonAnywhere

1. Go to https://www.pythonanywhere.com
2. **Web → Add a new web app → Manual Configuration → Python 3.x**
3. Upload files via the Files tab or clone from GitHub
4. Set up a virtualenv and install requirements
5. Configure WSGI file to point to `run:app`
6. Reload and visit `https://yourusername.pythonanywhere.com`

---

## 📁 Project Structure

```
Orynn/
├── app.py              # Main Flask app with Stripe payments
├── config.py           # Configuration
├── models.py           # Database models
├── run.py              # Entry point
├── requirements.txt    # Python dependencies
├── Procfile            # For deployment
├── .env                # Environment variables (Stripe keys)
├── .gitignore
├── README.md
├── templates/          # 10 HTML pages
│   ├── base.html      # Layout with navigation & footer
│   ├── home.html      # Hero + featured products
│   ├── products.html  # All products with filters
│   ├── product_detail.html
│   ├── cart.html      # Shopping cart + Stripe checkout
│   ├── about.html     # Brand story
│   ├── faq.html       # 10 FAQs
│   ├── privacy_policy.html
│   ├── refund_policy.html
│   ├── terms.html
│   └── payment_success.html
└── static/
    ├── css/style.css  # Cosmic theme
    └── js/main.js     # Cart & UI
```

## 🔧 Environment Variables

Create a `.env` file in the root:
```env
SECRET_KEY=your-random-secret-key
STRIPE_PUBLISHABLE_KEY=pk_live_xxxxx
STRIPE_SECRET_KEY=sk_live_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx
FLASK_ENV=production
```

## 💳 Stripe Setup

1. Create account at https://stripe.com
2. Get API keys from https://dashboard.stripe.com/apikeys
3. Set up webhook at https://dashboard.stripe.com/webhooks
   - Endpoint URL: `https://yourdomain.com/stripe-webhook`
   - Events: `checkout.session.completed`
4. Add keys to your deployment environment variables

---

## 📸 Adding Product Images

Place your product images in `static/images/` folder with these filenames:
- `cosmic-energy-tee.jpg`
- `stellar-hoodie.jpg`
- `galaxy-cap.jpg`
- `nebula-tote.jpg`
- `astral-longsleeve.jpg`
- `moon-phase-tee.jpg`
- `orynn-crewneck.jpg`
- `affirmation-cards.jpg`

Or update `image_url` in `app.py` (seed_products function).

---

## 🛠 Local Development

```bash
cd "C:\Users\Admin\OneDrive\Desktop\Orynn"
pip install -r requirements.txt
python run.py
# Visit http://localhost:5000
```

---

✦ **Wear the universe. Be the energy.** ✦