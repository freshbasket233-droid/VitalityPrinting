/* ============================================
   Cart Functionality - AJAX Operations
   ============================================ */

// Cart Management
let cart = {
    items: [],
    total: 0,
    itemCount: 0
};

// Update cart count in navbar
async function updateCartCount() {
    try {
        const response = await fetch('/cart');
        const html = await response.text();
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const cartCountElement = doc.querySelector('.cart-count');
        
        if (cartCountElement) {
            const count = parseInt(cartCountElement.textContent);
            updateNavbarCartCount(count);
        }
    } catch (error) {
        console.error('Error updating cart count:', error);
    }
}

function updateNavbarCartCount(count) {
    const cartCountSpan = document.getElementById('cart-count');
    if (cartCountSpan) {
        cartCountSpan.textContent = count;
        
        // Add animation
        cartCountSpan.style.transform = 'scale(1.2)';
        setTimeout(() => {
            cartCountSpan.style.transform = 'scale(1)';
        }, 200);
    }
}

// Add to cart function
async function addToCart(productId, quantity = 1, customizations = {}) {
    showLoading();
    
    try {
        const response = await fetch(`/cart/add/${productId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                quantity: quantity,
                customizations: customizations
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            updateNavbarCartCount(data.item_count);
            
            // Update cart page if we're on it
            if (window.location.pathname.includes('/cart')) {
                location.reload();
            }
        } else {
            showToast(data.message || 'Error adding to cart', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Network error. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

// Update cart item quantity
async function updateCartItem(itemId, quantity) {
    showLoading();
    
    try {
        const response = await fetch(`/cart/update/${itemId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ quantity: quantity })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update UI with new totals
            const itemElement = document.querySelector(`[data-item-id="${itemId}"]`);
            if (itemElement) {
                const subtotalElement = itemElement.querySelector('.item-subtotal');
                if (subtotalElement) {
                    subtotalElement.textContent = `$${data.item_subtotal.toFixed(2)}`;
                }
            }
            
            // Update cart totals
            const cartTotalElement = document.getElementById('cart-total');
            if (cartTotalElement) {
                cartTotalElement.textContent = `$${data.cart_total.toFixed(2)}`;
            }
            
            updateNavbarCartCount(data.item_count);
            showToast('Cart updated', 'success');
        } else {
            showToast('Error updating cart', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Network error. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

// Remove cart item
async function removeCartItem(itemId) {
    if (!confirm('Remove this item from cart?')) return;
    
    showLoading();
    
    try {
        const response = await fetch(`/cart/remove/${itemId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Remove item from DOM
            const itemElement = document.querySelector(`[data-item-id="${itemId}"]`);
            if (itemElement) {
                itemElement.remove();
            }
            
            // Update cart totals
            const cartTotalElement = document.getElementById('cart-total');
            if (cartTotalElement) {
                cartTotalElement.textContent = `$${data.cart_total.toFixed(2)}`;
            }
            
            updateNavbarCartCount(data.item_count);
            showToast('Item removed', 'success');
            
            // If cart is empty, reload to show empty cart message
            if (data.item_count === 0) {
                location.reload();
            }
        } else {
            showToast('Error removing item', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Network error. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

// Calculate cart totals
function calculateCartTotals() {
    let subtotal = 0;
    let itemCount = 0;
    
    document.querySelectorAll('.cart-item').forEach(item => {
        const quantity = parseInt(item.querySelector('.quantity-input')?.value || 0);
        const price = parseFloat(item.querySelector('.item-price')?.dataset.price || 0);
        
        subtotal += quantity * price;
        itemCount += quantity;
    });
    
    const tax = subtotal * 0.1; // 10% tax
    const total = subtotal + tax;
    
    return { subtotal, tax, total, itemCount };
}

// Update cart totals display
function updateCartTotals() {
    const totals = calculateCartTotals();
    
    const subtotalElement = document.getElementById('subtotal');
    const taxElement = document.getElementById('tax');
    const totalElement = document.getElementById('total');
    
    if (subtotalElement) subtotalElement.textContent = `$${totals.subtotal.toFixed(2)}`;
    if (taxElement) taxElement.textContent = `$${totals.tax.toFixed(2)}`;
    if (totalElement) totalElement.textContent = `$${totals.total.toFixed(2)}`;
}

// Initialize cart page handlers
function initCartPage() {
    // Quantity controls
    document.querySelectorAll('.qty-btn.minus').forEach(btn => {
        btn.addEventListener('click', async () => {
            const itemId = btn.dataset.itemId;
            const input = document.querySelector(`.quantity-input[data-item-id="${itemId}"]`);
            if (input && parseInt(input.value) > 1) {
                const newValue = parseInt(input.value) - 1;
                input.value = newValue;
                await updateCartItem(itemId, newValue);
            }
        });
    });
    
    document.querySelectorAll('.qty-btn.plus').forEach(btn => {
        btn.addEventListener('click', async () => {
            const itemId = btn.dataset.itemId;
            const input = document.querySelector(`.quantity-input[data-item-id="${itemId}"]`);
            if (input && parseInt(input.value) < 100) {
                const newValue = parseInt(input.value) + 1;
                input.value = newValue;
                await updateCartItem(itemId, newValue);
            }
        });
    });
    
    document.querySelectorAll('.quantity-input').forEach(input => {
        input.addEventListener('change', async () => {
            const itemId = input.dataset.itemId;
            let newValue = parseInt(input.value);
            if (isNaN(newValue) || newValue < 1) newValue = 1;
            if (newValue > 100) newValue = 100;
            input.value = newValue;
            await updateCartItem(itemId, newValue);
        });
    });
    
    document.querySelectorAll('.remove-item').forEach(btn => {
        btn.addEventListener('click', async () => {
            const itemId = btn.dataset.itemId;
            await removeCartItem(itemId);
        });
    });
}

// Initialize cart functionality when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.includes('/cart')) {
        initCartPage();
    }
    
    // Add to cart buttons on product pages
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const productId = btn.dataset.productId;
            const quantity = parseInt(document.getElementById('quantity')?.value || 1);
            
            // Gather customizations from form
            const customizations = {};
            const selectedOptions = [];
            
            document.querySelectorAll('.option-btn.active').forEach(opt => {
                selectedOptions.push(parseInt(opt.dataset.optionId));
            });
            
            customizations.options = selectedOptions;
            customizations.custom_text = document.getElementById('custom-text')?.value || '';
            
            // Calculate extra price
            let extraPrice = 0;
            selectedOptions.forEach(optionId => {
                const btn = document.querySelector(`.option-btn[data-option-id="${optionId}"]`);
                if (btn && btn.dataset.modifier) {
                    extraPrice += parseFloat(btn.dataset.modifier);
                }
            });
            customizations.extra_price = extraPrice;
            
            await addToCart(productId, quantity, customizations);
        });
    });
});

// Export functions for use in other scripts
window.addToCart = addToCart;
window.updateCartItem = updateCartItem;
window.removeCartItem = removeCartItem;
window.updateCartCount = updateCartCount;