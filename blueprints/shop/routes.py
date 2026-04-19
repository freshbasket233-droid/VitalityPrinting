from flask import render_template, request, jsonify, g, url_for, redirect  # Added url_for and redirect
from sqlalchemy import or_, desc, func
from extensions import db, cache
from models import PrintProduct, Category, PrintOption, Review
from . import shop_bp
import math

@shop_bp.route('/')
def index():
    """Homepage with featured products and categories."""
    # Cache for 5 minutes
    featured_products = PrintProduct.query.filter_by(is_active=True).limit(6).all()
    categories = Category.query.all()
    trending_products = PrintProduct.query.filter_by(is_active=True).order_by(func.random()).limit(8).all()
    
    return render_template('index.html', 
                         featured_products=featured_products,
                         categories=categories,
                         trending_products=trending_products)

# Rest of the file remains the same...
@shop_bp.route('/products')
def products():
    """Product listing with filters and pagination."""
    page = request.args.get('page', 1, type=int)
    category_slug = request.args.get('category')
    sort = request.args.get('sort', 'newest')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    search = request.args.get('search', '')
    
    query = PrintProduct.query.filter_by(is_active=True)
    
    # Category filter
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
    
    # Price filter
    if min_price is not None:
        query = query.filter(PrintProduct.base_price >= min_price)
    if max_price is not None:
        query = query.filter(PrintProduct.base_price <= max_price)
    
    # Search filter
    if search:
        query = query.filter(
            or_(
                PrintProduct.name.ilike(f'%{search}%'),
                PrintProduct.description.ilike(f'%{search}%')
            )
        )
    
    # Sorting
    if sort == 'price_asc':
        query = query.order_by(PrintProduct.base_price.asc())
    elif sort == 'price_desc':
        query = query.order_by(PrintProduct.base_price.desc())
    elif sort == 'name_asc':
        query = query.order_by(PrintProduct.name.asc())
    elif sort == 'newest':
        query = query.order_by(PrintProduct.created_at.desc())
    else:
        query = query.order_by(PrintProduct.created_at.desc())
    
    # Pagination
    per_page = 12
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    products = pagination.items
    
    # Get categories for filter sidebar
    categories = Category.query.all()
    
    return render_template('shop/products.html', 
                         products=products,
                         pagination=pagination,
                         categories=categories,
                         current_category=category_slug,
                         current_sort=sort,
                         search_term=search)

@shop_bp.route('/product/<slug>')
def product_detail(slug):
    """Product detail page with customization options."""
    product = PrintProduct.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    # Group options by type
    options_by_type = {}
    for option in product.options:
        if option.option_type not in options_by_type:
            options_by_type[option.option_type] = []
        options_by_type[option.option_type].append(option)
    
    # Get reviews with average rating
    reviews = Review.query.filter_by(product_id=product.id).order_by(Review.created_at.desc()).all()
    avg_rating = db.session.query(func.avg(Review.rating)).filter_by(product_id=product.id).scalar() or 0
    
    return render_template('shop/product_detail.html',
                         product=product,
                         options_by_type=options_by_type,
                         reviews=reviews,
                         avg_rating=round(avg_rating, 1))

@shop_bp.route('/category/<slug>')
def category_products(slug):
    """Redirect to products with category filter."""
    return redirect(url_for('shop.products', category=slug))

@shop_bp.route('/search')
def search_autocomplete():
    """AJAX endpoint for search autocomplete."""
    query = request.args.get('q', '').strip()
    if len(query) < 2:
        return jsonify([])
    
    products = PrintProduct.query.filter(
        PrintProduct.name.ilike(f'%{query}%'),
        PrintProduct.is_active == True
    ).limit(5).all()
    
    results = [{'name': p.name, 'slug': p.slug, 'image': p.image_url} for p in products]
    return jsonify(results)