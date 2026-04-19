"""
Seed Database with Realistic Sample Data
Run: python seed.py
"""

import os
import sys
import random
import uuid
from datetime import datetime, timedelta
from faker import Faker
from werkzeug.security import generate_password_hash

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from extensions import db
from models import (
    User, Category, PrintProduct, PrintOption, 
    Cart, CartItem, Order, OrderItem, Review, Wishlist
)

fake = Faker()

# Sample data
CATEGORIES = [
    {"name": "Visiting Cards", "slug": "visiting-cards", 
     "description": "Premium business cards that make a lasting impression with luxurious finishes and premium paper stocks."},
    {"name": "Brochures", "slug": "brochures", 
     "description": "Elegant tri-fold and bi-fold brochures perfect for showcasing your brand story."},
    {"name": "Flyers", "slug": "flyers", 
     "description": "Eye-catching promotional flyers for events, sales, and announcements."},
    {"name": "Posters", "slug": "posters", 
     "description": "Large format posters with stunning print quality for maximum visual impact."},
    {"name": "Banners", "slug": "banners", 
     "description": "Durable vinyl banners for indoor and outdoor advertising."},
    {"name": "Letterheads", "slug": "letterheads", 
     "description": "Professional letterheads with premium paper quality for corporate correspondence."},
    {"name": "Stickers", "slug": "stickers", 
     "description": "Custom stickers with vibrant colors and durable finishes."},
    {"name": "Invitation Cards", "slug": "invitation-cards", 
     "description": "Elegant invitations for weddings, events, and special occasions."},
    {"name": "Packaging Labels", "slug": "packaging-labels", 
     "description": "Custom labels for product packaging with premium adhesive and finishes."}
]

PRODUCTS = [
    {
        "name": "Premium Business Cards",
        "slug": "premium-business-cards",
        "description": "Luxury business cards printed on 400gsm premium cardstock with your choice of finishes. Includes gold foiling option for that extra touch of elegance.",
        "base_price": 49.99,
        "image_url": "https://images.unsplash.com/photo-1601506521937-0121a7fc2a6b?w=400",
        "category": "visiting-cards"
    },
    {
        "name": "Minimalist Business Cards",
        "slug": "minimalist-business-cards",
        "description": "Clean and modern business cards with matte finish. Perfect for contemporary brands seeking understated elegance.",
        "base_price": 39.99,
        "image_url": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
        "category": "visiting-cards"
    },
    {
        "name": "Trifold Brochure",
        "slug": "trifold-brochure",
        "description": "Elegant trifold brochure printed on premium gloss paper. Perfect for showcasing your products and services.",
        "base_price": 89.99,
        "image_url": "https://images.unsplash.com/photo-1586339949916-3e9457bef6d3?w=400",
        "category": "brochures"
    },
    {
        "name": "Bifold Brochure",
        "slug": "bifold-brochure",
        "description": "Classic bifold brochure design with premium paper stock and UV coating options.",
        "base_price": 69.99,
        "image_url": "https://images.unsplash.com/photo-1586717791821-3f44a563fa4c?w=400",
        "category": "brochures"
    },
    {
        "name": "Event Flyers",
        "slug": "event-flyers",
        "description": "Vibrant A5 flyers perfect for promoting events, sales, and special offers.",
        "base_price": 29.99,
        "image_url": "https://images.unsplash.com/photo-1572375992501-4b0892d50c69?w=400",
        "category": "flyers"
    },
    {
        "name": "Business Flyers",
        "slug": "business-flyers",
        "description": "Professional A4 flyers for corporate communications and marketing campaigns.",
        "base_price": 34.99,
        "image_url": "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=400",
        "category": "flyers"
    },
    {
        "name": "Art Posters",
        "slug": "art-posters",
        "description": "Gallery-quality posters with vibrant colors and premium matte paper.",
        "base_price": 59.99,
        "image_url": "https://images.unsplash.com/photo-1588345921523-c2dcdb7f1dcd?w=400",
        "category": "posters"
    },
    {
        "name": "Promotional Posters",
        "slug": "promotional-posters",
        "description": "Large format posters for maximum visibility. Perfect for advertising and brand awareness.",
        "base_price": 79.99,
        "image_url": "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=400",
        "category": "posters"
    },
    {
        "name": "Vinyl Banners",
        "slug": "vinyl-banners",
        "description": "Weather-resistant vinyl banners with reinforced edges for outdoor advertising.",
        "base_price": 129.99,
        "image_url": "https://images.unsplash.com/photo-1566576912321-d58ddd7a6088?w=400",
        "category": "banners"
    },
    {
        "name": "Retractable Banners",
        "slug": "retractable-banners",
        "description": "Portable retractable banner stands for trade shows and events.",
        "base_price": 199.99,
        "image_url": "https://images.unsplash.com/photo-1566473965997-3de9c817e938?w=400",
        "category": "banners"
    },
    {
        "name": "Corporate Letterheads",
        "slug": "corporate-letterheads",
        "description": "Premium watermarked letterheads for professional correspondence.",
        "base_price": 29.99,
        "image_url": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
        "category": "letterheads"
    },
    {
        "name": "Designer Letterheads",
        "slug": "designer-letterheads",
        "description": "Custom designed letterheads with embossing and foil options.",
        "base_price": 44.99,
        "image_url": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
        "category": "letterheads"
    },
    {
        "name": "Die-Cut Stickers",
        "slug": "die-cut-stickers",
        "description": "Custom shaped stickers with premium adhesive and UV laminate.",
        "base_price": 24.99,
        "image_url": "https://images.unsplash.com/photo-1572375992501-4b0892d50c69?w=400",
        "category": "stickers"
    },
    {
        "name": "Kiss-Cut Stickers",
        "slug": "kiss-cut-stickers",
        "description": "Professional kiss-cut sticker sheets with easy-peel backing.",
        "base_price": 34.99,
        "image_url": "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=400",
        "category": "stickers"
    },
    {
        "name": "Wedding Invitations",
        "slug": "wedding-invitations",
        "description": "Elegant wedding invitations with premium paper and envelope options.",
        "base_price": 149.99,
        "image_url": "https://images.unsplash.com/photo-1519741497674-611481863552?w=400",
        "category": "invitation-cards"
    },
    {
        "name": "Corporate Invitations",
        "slug": "corporate-invitations",
        "description": "Sophisticated invitations for corporate events and galas.",
        "base_price": 89.99,
        "image_url": "https://images.unsplash.com/photo-1586717791821-3f44a563fa4c?w=400",
        "category": "invitation-cards"
    },
    {
        "name": "Product Labels",
        "slug": "product-labels",
        "description": "Custom product labels with waterproof and oil-resistant options.",
        "base_price": 39.99,
        "image_url": "https://images.unsplash.com/photo-1572375992501-4b0892d50c69?w=400",
        "category": "packaging-labels"
    },
    {
        "name": "Brand Stickers",
        "slug": "brand-stickers",
        "description": "Custom brand stickers for packaging and promotional use.",
        "base_price": 29.99,
        "image_url": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
        "category": "packaging-labels"
    }
]

OPTIONS = [
    # Size Options
    {"option_type": "size", "value": "Standard (3.5x2\")", "price_modifier": 0.0},
    {"option_type": "size", "value": "Large (3.5x2.5\")", "price_modifier": 5.0},
    {"option_type": "size", "value": "Square (2.5x2.5\")", "price_modifier": 3.0},
    {"option_type": "size", "value": "A5 (5.8x8.3\")", "price_modifier": 10.0},
    {"option_type": "size", "value": "A4 (8.3x11.7\")", "price_modifier": 15.0},
    {"option_type": "size", "value": "A3 (11.7x16.5\")", "price_modifier": 25.0},
    
    # Paper Type Options
    {"option_type": "paper", "value": "Premium Matte", "price_modifier": 0.0},
    {"option_type": "paper", "value": "Premium Glossy", "price_modifier": 2.0},
    {"option_type": "paper", "value": "Cotton Paper", "price_modifier": 10.0},
    {"option_type": "paper", "value": "Recycled Paper", "price_modifier": 5.0},
    {"option_type": "paper", "value": "Kraft Paper", "price_modifier": 3.0},
    
    # Finish Options
    {"option_type": "finish", "value": "Standard", "price_modifier": 0.0},
    {"option_type": "finish", "value": "UV Coating", "price_modifier": 8.0},
    {"option_type": "finish", "value": "Gold Foil", "price_modifier": 15.0},
    {"option_type": "finish", "value": "Silver Foil", "price_modifier": 15.0},
    {"option_type": "finish", "value": "Embossing", "price_modifier": 12.0},
    {"option_type": "finish", "value": "Debossing", "price_modifier": 12.0},
    {"option_type": "finish", "value": "Spot UV", "price_modifier": 10.0},
]

def seed_database():
    """Seed the database with sample data."""
    print("🌱 Seeding database...")
    
    # Clear existing data
    print("🗑️  Clearing existing data...")
    db.session.query(OrderItem).delete()
    db.session.query(Order).delete()
    db.session.query(CartItem).delete()
    db.session.query(Cart).delete()
    db.session.query(Review).delete()
    db.session.query(Wishlist).delete()
    db.session.query(PrintOption).delete()
    db.session.query(PrintProduct).delete()
    db.session.query(Category).delete()
    db.session.query(User).delete()
    db.session.commit()
    
    # Create categories
    print("📁 Creating categories...")
    category_objects = {}
    for cat_data in CATEGORIES:
        category = Category(**cat_data)
        db.session.add(category)
        category_objects[cat_data["slug"]] = category
    db.session.commit()
    
    # Create options
    print("⚙️  Creating print options...")
    option_objects = []
    for opt_data in OPTIONS:
        option = PrintOption(**opt_data)
        db.session.add(option)
        option_objects.append(option)
    db.session.commit()
    
    # Create products
    print("🖨️  Creating products...")
    product_objects = []
    for prod_data in PRODUCTS:
        category = category_objects[prod_data["category"]]
        product = PrintProduct(
            name=prod_data["name"],
            slug=prod_data["slug"],
            description=prod_data["description"],
            base_price=prod_data["base_price"],
            image_url=prod_data["image_url"],
            category_id=category.id,
            is_active=True
        )
        
        # Add random options to products
        num_options = random.randint(3, 6)
        selected_options = random.sample(option_objects, min(num_options, len(option_objects)))
        product.options.extend(selected_options)
        
        db.session.add(product)
        product_objects.append(product)
    db.session.commit()
    
    # Create admin user
    print("👑 Creating admin user...")
    admin = User(
        username="admin",
        email="admin@vitality.com",
        is_admin=True,
        is_verified=True
    )
    admin.set_password("admin123")
    db.session.add(admin)
    
    # Create regular users
    print("👥 Creating regular users...")
    users = [admin]
    for i in range(10):
        user = User(
            username=fake.user_name(),
            email=fake.email(),
            is_admin=False,
            is_verified=True
        )
        user.set_password("password123")
        db.session.add(user)
        users.append(user)
    db.session.commit()
    
    # Create orders and reviews
    print("📦 Creating orders and reviews...")
    order_count = 0
    for user in users[1:]:  # Skip admin for orders
        # Create 2-5 orders per user
        num_orders = random.randint(2, 5)
        for _ in range(num_orders):
            # Random order date within last 90 days
            order_date = datetime.utcnow() - timedelta(days=random.randint(1, 90))
            
            # Select random products for order
            num_items = random.randint(1, 4)
            selected_products = random.sample(product_objects, min(num_items, len(product_objects)))
            
            order_total = 0
            order = Order(
                user_id=user.id,
                order_number=f"ORD-{uuid.uuid4().hex[:8].upper()}",
                total_amount=0,  # Will update after items
                status=random.choice(["pending", "processing", "shipped", "delivered"]),
                shipping_address=fake.address(),
                payment_method=random.choice(["cod", "card"]),
                created_at=order_date
            )
            db.session.add(order)
            db.session.flush()  # Get order ID
            
            # Add order items
            for product in selected_products:
                quantity = random.randint(1, 3)
                price_at_time = product.base_price
                subtotal = price_at_time * quantity
                order_total += subtotal
                
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    price_at_time=price_at_time,
                    customizations="{}"
                )
                db.session.add(order_item)
                
                # Create review for delivered orders (30% chance)
                if order.status == "delivered" and random.random() < 0.3:
                    # Check if user hasn't already reviewed this product
                    existing_review = Review.query.filter_by(
                        user_id=user.id, 
                        product_id=product.id
                    ).first()
                    
                    if not existing_review:
                        review = Review(
                            user_id=user.id,
                            product_id=product.id,
                            rating=random.randint(3, 5),
                            comment=fake.paragraph(),
                            created_at=order_date + timedelta(days=random.randint(1, 10))
                        )
                        db.session.add(review)
            
            order.total_amount = order_total
            order_count += 1
    
    db.session.commit()
    
    # Create wishlists
    print("❤️  Creating wishlists...")
    for user in users:
        # Add 2-5 random products to wishlist
        num_wishlist = random.randint(2, 5)
        wishlist_products = random.sample(product_objects, min(num_wishlist, len(product_objects)))
        
        for product in wishlist_products:
            existing = Wishlist.query.filter_by(user_id=user.id, product_id=product.id).first()
            if not existing:
                wishlist = Wishlist(
                    user_id=user.id,
                    product_id=product.id
                )
                db.session.add(wishlist)
    db.session.commit()
    
    # Create active carts for some users
    print("🛒 Creating active carts...")
    for user in random.sample(users[1:], 5):  # 5 random users
        cart = Cart(user_id=user.id)
        db.session.add(cart)
        db.session.flush()
        
        # Add 1-3 items to cart
        num_items = random.randint(1, 3)
        cart_products = random.sample(product_objects, min(num_items, len(product_objects)))
        
        for product in cart_products:
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product.id,
                quantity=random.randint(1, 2),
                customizations="{}"
            )
            db.session.add(cart_item)
    db.session.commit()
    
    print(f"✅ Database seeded successfully!")
    print(f"   - {len(category_objects)} categories")
    print(f"   - {len(option_objects)} options")
    print(f"   - {len(product_objects)} products")
    print(f"   - {len(users)} users (1 admin, {len(users)-1} regular)")
    print(f"   - {order_count} orders")
    print(f"   - {Review.query.count()} reviews")
    print(f"   - {Wishlist.query.count()} wishlist items")
    print(f"   - {Cart.query.count()} active carts")
    print("\n🔑 Admin credentials:")
    print("   Email: admin@vitality.com")
    print("   Password: admin123")
    print("\n👤 Test user credentials (all users):")
    print("   Password: password123")

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed_database()