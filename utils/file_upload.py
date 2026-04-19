"""
Handle file uploads for custom designs.
"""
import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_design_file(file, user_id=None):
    """
    Save uploaded design file.
    Returns the relative path to the saved file.
    """
    if not file or not allowed_file(file.filename):
        return None

    filename = secure_filename(file.filename)
    # Generate unique name: userid_timestamp_uuid.ext
    if user_id:
        unique_name = f"{user_id}_{int(time.time())}_{uuid.uuid4().hex}_{filename}"
    else:
        unique_name = f"guest_{int(time.time())}_{uuid.uuid4().hex}_{filename}"

    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, unique_name)
    file.save(file_path)

    # If it's an image, optionally create thumbnail
    if not file_path.lower().endswith('.pdf'):
        try:
            img = Image.open(file_path)
            # could create thumbnail but we skip for now
            pass
        except:
            pass

    # Return relative path for storing in DB
    return f'uploads/designs/{unique_name}'