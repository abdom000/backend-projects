from app import create_app, db
from app.models import User, Category, Post

app = create_app()

with app.app_context():
    db.create_all()

    defaults = [
        ("Math", "Mathematics problems & notes"),
        ("Python", "Python exercises & projects"),
        ("Physics", "Physics questions"),
    ]
    for name, desc in defaults:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, description=desc))

    if not User.query.filter_by(email="demo@example.com").first():
        u = User.create(username="demo", email="demo@example.com", password="demo1234")
        db.session.add(u)

    db.session.commit()

    py = Category.query.filter_by(name="Python").first()
    demo = User.query.filter_by(username="demo").first()
    if py and demo and not Post.query.filter_by(title="First Python Exercise").first():
        p = Post(
            title="First Python Exercise",
            content=(
                "Write a function `add(a, b)` that returns the sum.\n\n"
                "**Task:**\n- Create the function.\n- Think about edge cases.\n"
                "- Post your solution in comments (login required)."
            ),
            category_id=py.id,
            author_id=demo.id,
        )
        db.session.add(p)
        db.session.commit()

print("Seed complete")
