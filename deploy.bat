@echo off
echo ============================================
echo   ORYNN UNIVERSE - Deployment Script
echo ============================================
echo.
echo This script will help you deploy your website.
echo.
echo Step 1: Initialize Git repository
echo Step 2: Push to GitHub
echo Step 3: Deploy to Render/Railway
echo.
echo ============================================
echo.

:: Check if git is installed
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed!
    echo Please install Git from: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo [✓] Git is installed
echo.

:: Initialize git
if not exist .git (
    echo Initializing Git repository...
    git init
    git add .
    git commit -m "Initial commit - Orynn Universe"
    echo.
    echo [✓] Git repository initialized!
) else (
    echo [✓] Git repository already exists
)

echo.
echo ============================================
echo   NEXT STEPS:
echo ============================================
echo.
echo 1. Create a GitHub repository:
echo    - Go to https://github.com/new
echo    - Name: orynn
echo    - Click "Create repository"
echo.
echo 2. Run these commands:
echo    git remote add origin https://github.com/YOUR_USERNAME/orynn.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 3. Deploy on Render (FREE):
echo    - Go to https://dashboard.render.com
echo    - Click "New +" -^> "Web Service"
echo    - Connect your GitHub repo
echo    - Set Build Command: pip install -r requirements.txt
echo    - Set Start Command: gunicorn run:app --bind 0.0.0.0:$PORT --workers 4
echo    - Add environment variables from .env file
echo.
echo 4. Set up Stripe Webhook:
echo    - Go to https://dashboard.stripe.com/webhooks
echo    - Add endpoint: https://YOUR-APP.onrender.com/stripe-webhook
echo    - Select event: checkout.session.completed
echo.
echo ============================================
echo   Your site will be live at:
echo   https://YOUR-APP-NAME.onrender.com
echo ============================================
echo.
pause