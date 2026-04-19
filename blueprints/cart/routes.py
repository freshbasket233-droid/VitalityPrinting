from flask import render_template, request, jsonify, session, current_app
from flask_login import current_user
from extensions import db
from models import Cart, CartItem, PrintProduct
from . import cart_bp
import json
import uuid

def get_or_create_cart():
    """Get current user's cart or create one."""
    if current_user.is_authenticated:
        cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not cart:
            cart = Cart(user_id=current_user.id)
            db.session.add(cart)
            db.session.commit()
        return cart
    else:
        # Guest cart using session
        session_id = session.get('cart_session_id')
        if not session_id:
            session_id = str(uuid.uuid4())
            session['cart_session_id'] = session_id
        
        cart = Cart.query.filter_by(session_id=session_id).first()
        if not cart:
            cart = Cart(session_id=session_id)
            db.session.add(cart)
            db.session.commit()
        return cart

@cart_bp.route('/')
def view_cart():
    """View cart page."""
    cart = get_or_create_cart()
    return render_template('cart/view.html', cart=cart)

@cart_bp.route('/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    """Add item to cart via AJAX."""
    try:
        data = request.get_json()
        quantity = data.get('quantity', 1)
        customizations = data.get('customizations', {})
        
        product = PrintProduct.query.get_or_404(product_id)
        cart = get_or_create_cart()
        
        # Check if item already in cart with same customizations
        existing_item = None
        for item in cart.items:
            if item.product_id == product_id and item.customizations == json.dumps(customizations):
                existing_item = item
                break
        
        if existing_item:
            existing_item.quantity += quantity
        else:
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity,
                customizations=json.dumps(customizations)
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        # Calculate new cart total and item count
        cart_total = cart.total()
        item_count = sum(item.quantity for item in cart.items)
        
        return jsonify({
            'success': True,
            'message': f'{product.name} added to cart',
            'cart_total': cart_total,
            'item_count': item_count
        })
    except Exception as e:
        current_app.logger.error(f"Cart add error: {e}")
        return jsonify({'success': False, 'message': 'Error adding to cart'}), 400

@cart_bp.route('/update/<int:item_id>', methods=['POST'])
def update_cart_item(item_id):
    """Update cart item quantity."""
    try:
        data = request.get_json()
        quantity = data.get('quantity', 1)
        
        cart_item = CartItem.query.get_or_404(item_id)
        
        if quantity <= 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = quantity
        
        db.session.commit()
        
        cart = cart_item.cart
        cart_total = cart.total()
        item_count = sum(item.quantity for item in cart.items)
        item_subtotal = cart_item.subtotal()
        
        return jsonify({
            'success': True,
            'cart_total': cart_total,
            'item_count': item_count,
            'item_subtotal': item_subtotal
        })
    except Exception as e:
        current_app.logger.error(f"Cart update error: {e}")
        return jsonify({'success': False, 'message': 'Error updating cart'}), 400

@cart_bp.route('/remove/<int:item_id>', methods=['POST'])
def remove_cart_item(item_id):
    """Remove item from cart."""
    try:
        cart_item = CartItem.query.get_or_404(item_id)
        db.session.delete(cart_item)
        db.session.commit()
        
        cart = cart_item.cart
        cart_total = cart.total()
        item_count = sum(item.quantity for item in cart.items)
        
        return jsonify({
            'success': True,
            'cart_total': cart_total,
            'item_count': item_count
        })
    except Exception as e:
        current_app.logger.error(f"Cart remove error: {e}")
        return jsonify({'success': False, 'message': 'Error removing item'}), 400