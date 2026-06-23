"""
Run once to create the first admin user and some starter categories.

  python seed.py
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.category import Category

app = create_app()

with app.app_context():
    # Requires `flask db upgrade` to have been run first
    admin_password = os.environ.get("ADMIN_PASSWORD", "adminpassword123")

    # Admin user
    if not User.query.filter_by(email="admin@example.com").first():
        admin = User(username="admin", email="admin@example.com", role="admin")
        admin.set_password(admin_password)
        db.session.add(admin)
        print(f"Created admin user  (email: admin@example.com  password: {admin_password})")
    else:
        print("Admin user already exists.")

    # Default categories
    starter = [
        ("Tools & Equipment", "Hand tools, power tools, workshop gear, gardening equipment."),
        ("Electronics & Tech", "Phones, laptops, components, accessories."),
        ("Clothing & Accessories", "Everyday wear, vintage pieces, shoes, bags."),
        ("Furniture & Home Goods", "Tables, chairs, décor, kitchenware."),
        ("Books, Media & Collectibles", "Books, comics, vinyl, games, hobby items."),
        ("Vehicles & Parts", "Bikes, cars, spare parts, maintenance gear."),
        ("Food & Produce", "Homegrown vegetables, baked goods, preserves."),
    ]
    for name, desc in starter:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, description=desc))
            print(f"Created category: {name}")

    db.session.commit()
    print("Done.")
