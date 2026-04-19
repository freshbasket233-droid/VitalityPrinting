from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import Order, Review, Wishlist, PrintProduct
from . import user_bp
from .forms import ProfileForm, ReviewForm
import logging

@user_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile page."""
    form = ProfileForm()
    
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        if form.password.data:
            current_user.set_password(form.password.data)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('user.profile'))
    
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
    
    return render_template('user/profile.html', form=form)

@user_bp.route('/orders')
@login_required
def orders():
    """User order history."""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('user/orders.html', orders=orders)

@user_bp.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    """Order details page."""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template('user/order_detail.html', order=order)

@user_bp.route('/wishlist')
@login_required
def wishlist():
    """User wishlist."""
    wishlist_items = Wishlist.query.filter_by(user_id=current_user.id).all()
    return render_template('user/wishlist.html', wishlist_items=wishlist_items)

@user_bp.route('/wishlist/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    """Add product to wishlist."""
    product = PrintProduct.query.get_or_404(product_id)
    
    existing = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing:
        flash('Product already in wishlist', 'info')
    else:
        wishlist_item = Wishlist(user_id=current_user.id, product_id=product_id)
        db.session.add(wishlist_item)
        db.session.commit()
        flash('Added to wishlist!', 'success')
    
    return redirect(request.referrer or url_for('shop.product_detail', slug=product.slug))

@user_bp.route('/wishlist/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    """Remove product from wishlist."""
    wishlist_item = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first_or_404()
    db.session.delete(wishlist_item)
    db.session.commit()
    flash('Removed from wishlist', 'success')
    
    return redirect(request.referrer or url_for('user.wishlist'))

@user_bp.route('/reviews')
@login_required
def reviews():
    """User reviews."""
    reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.created_at.desc()).all()
    return render_template('user/reviews.html', reviews=reviews)

@user_bp.route('/review/<int:product_id>', methods=['GET', 'POST'])
@login_required
def write_review(product_id):
    """Write a review for a product."""
    product = PrintProduct.query.get_or_404(product_id)
    
    # Check if user has purchased this product
    has_purchased = Order.query.join(OrderItem).filter(
        Order.user_id == current_user.id,
        OrderItem.product_id == product_id,
        Order.status == 'delivered'
    ).first() is not None
    
    if not has_purchased:
        flash('You can only review products you have purchased and received.', 'warning')
        return redirect(url_for('shop.product_detail', slug=product.slug))
    
    # Check if already reviewed
    existing_review = Review.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing_review:
        flash('You have already reviewed this product.', 'info')
        return redirect(url_for('shop.product_detail', slug=product.slug))
    
    form = ReviewForm()
    if form.validate_on_submit():
        review = Review(
            user_id=current_user.id,
            product_id=product_id,
            rating=form.rating.data,
            comment=form.comment.data
        )
        db.session.add(review)
        db.session.commit()
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('shop.product_detail', slug=product.slug))
    
    return render_template('user/write_review.html', form=form, product=product)