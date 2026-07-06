// Orynn Universe - Main JavaScript

// ===== Cart Functions =====

function addToCart(id, name, price) {
    const cart = JSON.parse(localStorage.getItem('orynnCart') || '[]');
    const existing = cart.find(item => item.id === id);
    
    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({ id, name, price, quantity: 1 });
    }
    
    localStorage.setItem('orynnCart', JSON.stringify(cart));
    updateCartCount();
    
    // Optional: Show toast notification
    showToast(`${name} added to cart! ✨`);
}

function updateCartCount() {
    const cart = JSON.parse(localStorage.getItem('orynnCart') || '[]');
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    const el = document.getElementById('cartCount');
    if (el) {
        el.textContent = count;
        if (count > 0) {
            el.style.display = 'inline';
        } else {
            el.style.display = 'inline';
            el.textContent = '0';
        }
    }
}

// ===== Toast Notifications =====

function showToast(message) {
    const container = document.querySelector('.flash-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = 'flash-message flash-success';
    toast.innerHTML = `
        <span>✨ ${message}</span>
        <span class="flash-close">&times;</span>
    `;
    
    container.appendChild(toast);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
    
    // Close button
    toast.querySelector('.flash-close').addEventListener('click', () => {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'flash-container';
    document.body.appendChild(container);
    return container;
}

// ===== Scroll Effects =====

let lastScroll = 0;
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    const currentScroll = window.pageYOffset;
    
    if (currentScroll > 100) {
        navbar.style.background = 'rgba(10, 10, 26, 0.95)';
    } else {
        navbar.style.background = 'rgba(10, 10, 26, 0.9)';
    }
    
    lastScroll = currentScroll;
});

// ===== Smooth Scroll for Anchor Links =====

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// ===== Initialize on page load =====
document.addEventListener('DOMContentLoaded', function() {
    updateCartCount();
});