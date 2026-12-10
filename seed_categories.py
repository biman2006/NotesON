
from backend.database import sessionlocal
from backend.models.category import Category

categories = [
    "Personal",
    "Study",
    "Coding",
    "DSA",
    "project"
]

db = sessionlocal()

try:
    for name in categories:

        existing = db.query(Category).filter(
            Category.name == name
        ).first()

        if not existing:
            db.add(Category(name=name))

    db.commit()

    print("Categories inserted successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
