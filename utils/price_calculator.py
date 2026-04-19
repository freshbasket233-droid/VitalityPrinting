"""
Functions to calculate product price based on customizations.
"""
import json
from models import PrintProduct, PrintOption

def calculate_price(product_id, selected_options):
    """
    Calculate final price for a product given selected option ids.
    selected_options: list of option ids (or dict with custom extras)
    Returns total price as float.
    """
    product = PrintProduct.query.get_or_404(product_id)
    total = product.base_price

    # If we have selected option IDs, sum their price modifiers
    if selected_options:
        options = PrintOption.query.filter(PrintOption.id.in_(selected_options)).all()
        for opt in options:
            total += opt.price_modifier

    # Additional custom extras (e.g., custom text, etc.) could be added here
    return total