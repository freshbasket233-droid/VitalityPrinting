from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import User,OrderItem , PrintProduct, Category, PrintOption, Order, Review
from . import admin_bp
from .forms import ProductForm, CategoryForm, OptionForm, OrderStatusForm
from datetime import datetime, timedelta
from sqlalchemy import func
import logging

def admin_required(f):
    """Decorator to check if user is admin."""
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('shop.index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with analytics."""
    # Basic stats
    total_users = User.query.count()
    total_orders = Order.query.count()
    total_products = PrintProduct.query.count()
    total_revenue = db.session.query(func.sum(Order.total_amount)).filter(Order.status != 'cancelled').scalar() or 0
    
    # Recent orders
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    
    # Sales data for chart (last 7 days)
    last_7_days = []
    sales_data = []
    for i in range(6, -1, -1):
        date = datetime.utcnow().date() - timedelta(days=i)
        last_7_days.append(date.strftime('%a'))
        
        day_start = datetime.combine(date, datetime.min.time())
        day_end = datetime.combine(date, datetime.max.time())
        
        daily_sales = db.session.query(func.sum(Order.total_amount)).filter(
            Order.created_at >= day_start,
            Order.created_at <= day_end,
            Order.status != 'cancelled'
        ).scalar() or 0
        
        sales_data.append(float(daily_sales))
    
    # Top products
    top_products = db.session.query(
        PrintProduct.name,
        func.sum(OrderItem.quantity).label('total_sold')
    ).join(OrderItem).join(Order).filter(
        Order.status != 'cancelled'
    ).group_by(PrintProduct.id).order_by(func.sum(OrderItem.quantity).desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_orders=total_orders,
                         total_products=total_products,
                         total_revenue=total_revenue,
                         recent_orders=recent_orders,
                         last_7_days=last_7_days,
                         sales_data=sales_data,
                         top_products=top_products)

@admin_bp.route('/products')
@login_required
@admin_required
def products():
    """Product management."""
    products = PrintProduct.query.order_by(PrintProduct.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@admin_bp.route('/products/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    """Add new product."""
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    form.options.choices = [(o.id, f"{o.option_type}: {o.value}") for o in PrintOption.query.all()]
    
    if form.validate_on_submit():
        product = PrintProduct(
            name=form.name.data,
            slug=form.slug.data,
            description=form.description.data,
            base_price=form.base_price.data,
            image_url=form.image_url.data,
            category_id=form.category_id.data,
            is_active=form.is_active.data
        )
        
        # Add selected options
        if form.options.data:
            options = PrintOption.query.filter(PrintOption.id.in_(form.options.data)).all()
            product.options.extend(options)
        
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/product_form.html', form=form, title='Add Product')

@admin_bp.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(product_id):
    """Edit existing product."""
    product = PrintProduct.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    form.options.choices = [(o.id, f"{o.option_type}: {o.value}") for o in PrintOption.query.all()]
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.slug = form.slug.data
        product.description = form.description.data
        product.base_price = form.base_price.data
        product.image_url = form.image_url.data
        product.category_id = form.category_id.data
        product.is_active = form.is_active.data
        
        # Update options
        product.options = []
        if form.options.data:
            options = PrintOption.query.filter(PrintOption.id.in_(form.options.data)).all()
            product.options.extend(options)
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    # Pre-select current options
    form.options.data = [o.id for o in product.options]
    
    return render_template('admin/product_form.html', form=form, title='Edit Product', product=product)

@admin_bp.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    """Delete product (soft delete by deactivating)."""
    product = PrintProduct.query.get_or_404(product_id)
    product.is_active = False
    db.session.commit()
    flash('Product deactivated successfully.', 'success')
    return redirect(url_for('admin.products'))

@admin_bp.route('/categories')
@login_required
@admin_required
def categories():
    """Category management."""
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@admin_bp.route('/categories/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_category():
    """Add new category."""
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            slug=form.slug.data,
            description=form.description.data
        )
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', form=form, title='Add Category')

@admin_bp.route('/categories/edit/<int:category_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_category(category_id):
    """Edit existing category."""
    category = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        category.name = form.name.data
        category.slug = form.slug.data
        category.description = form.description.data
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', form=form, title='Edit Category')

@admin_bp.route('/options')
@login_required
@admin_required
def options():
    """Print options management."""
    options = PrintOption.query.all()
    return render_template('admin/options.html', options=options)

@admin_bp.route('/options/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_option():
    """Add new print option."""
    form = OptionForm()
    if form.validate_on_submit():
        option = PrintOption(
            option_type=form.option_type.data,
            value=form.value.data,
            price_modifier=form.price_modifier.data
        )
        db.session.add(option)
        db.session.commit()
        flash('Option added successfully!', 'success')
        return redirect(url_for('admin.options'))
    return render_template('admin/option_form.html', form=form, title='Add Option')

@admin_bp.route('/options/edit/<int:option_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_option(option_id):
    """Edit existing option."""
    option = PrintOption.query.get_or_404(option_id)
    form = OptionForm(obj=option)
    if form.validate_on_submit():
        option.option_type = form.option_type.data
        option.value = form.value.data
        option.price_modifier = form.price_modifier.data
        db.session.commit()
        flash('Option updated successfully!', 'success')
        return redirect(url_for('admin.options'))
    return render_template('admin/option_form.html', form=form, title='Edit Option')

@admin_bp.route('/options/delete/<int:option_id>', methods=['POST'])
@login_required
@admin_required
def delete_option(option_id):
    """Delete option."""
    option = PrintOption.query.get_or_404(option_id)
    db.session.delete(option)
    db.session.commit()
    flash('Option deleted successfully.', 'success')
    return redirect(url_for('admin.options'))

@admin_bp.route('/orders')
@login_required
@admin_required
def orders():
    """Order management."""
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@admin_bp.route('/orders/<int:order_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def order_detail(order_id):
    """View and update order status."""
    order = Order.query.get_or_404(order_id)
    form = OrderStatusForm(obj=order)
    
    if form.validate_on_submit():
        order.status = form.status.data
        db.session.commit()
        flash('Order status updated successfully!', 'success')
        return redirect(url_for('admin.order_detail', order_id=order.id))
    
    return render_template('admin/order_detail.html', order=order, form=form)

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """User management."""
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/toggle-admin/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def toggle_admin(user_id):
    """Toggle admin status for a user."""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot change your own admin status.', 'danger')
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        flash(f'Admin status for {user.username} updated.', 'success')
    return redirect(url_for('admin.users'))