# populate.py  — adds ≥3 users, posts, and comments WITHOUT recreating DB
from app import create_app, db
from app.models import User, Category, Post, Comment
from sqlalchemy.exc import OperationalError
from datetime import datetime

app = create_app()

def get_or_create_user(username, email, password):
    u = User.query.filter_by(email=email).first()
    if not u:
        u = User.create(username=username, email=email, password=password)
        db.session.add(u)
        db.session.flush()  # to get u.id
    return u

def get_or_create_category(name, description=""):
    c = Category.query.filter_by(name=name).first()
    if not c:
        c = Category(name=name, description=description)
        db.session.add(c)
        db.session.flush()
    return c

def get_or_create_post(title, content, author_id, category_id):
    p = Post.query.filter_by(title=title).first()
    if not p:
        p = Post(
            title=title,
            content=content,
            author_id=author_id,
            category_id=category_id,
            created_at=datetime.utcnow(),
        )
        db.session.add(p)
        db.session.flush()
    return p

def add_comment_once(post_id, author_id, content):
    exists = Comment.query.filter_by(post_id=post_id, author_id=author_id, content=content).first()
    if not exists:
        db.session.add(Comment(post_id=post_id, author_id=author_id, content=content))

with app.app_context():
    # sanity check: tables must already exist
    try:
        User.query.first()
        Category.query.first()
        Post.query.first()
        Comment.query.first()
    except OperationalError:
        raise SystemExit("Tables not found. Run `python seed.py` once to create them, then re-run populate.py.")

    # ---- Users (≥3) ----
    demo  = get_or_create_user("demo",  "demo@example.com",  "demo1234")
    alice = get_or_create_user("alice", "alice@example.com", "alice1234")
    bob   = get_or_create_user("bob",   "bob@example.com",   "bob1234")

    # ---- Categories ----
    math = get_or_create_category("Math", "Mathematics problems & notes")
    python_cat = get_or_create_category("Python", "Python exercises & projects")
    algos = get_or_create_category("Algorithms", "Data structures & algorithms")

    db.session.commit()  # commit users & categories

    # ---- Posts ----
    p1 = get_or_create_post(
        "First Python Exercise",
        "Write a function `add(a, b)` that returns the sum.\n\n"
        "**Task:**\n- Create the function.\n- Think about edge cases.\n"
        "- Post your solution in comments (login required).",
        author_id=demo.id,
        category_id=python_cat.id,
    )

    p2 = get_or_create_post(
        "Math: Solve Quadratic",
        "Solve `ax^2 + bx + c = 0`.\n\n"
        "**Task:**\n- Implement `solve_quadratic(a, b, c)` returning real roots.",
        author_id=alice.id,
        category_id=math.id,
    )

    p3 = get_or_create_post(
        "Algorithms: Two Sum",
        "Given an array `nums` and target `t`, return indices i, j where nums[i]+nums[j]=t.",
        author_id=bob.id,
        category_id=algos.id,
    )

    db.session.commit()  # commit posts to get IDs

    # ---- Comments (some) ----
    add_comment_once(p1.id, alice.id, "Use `return a + b`. Watch types.")
    add_comment_once(p1.id, bob.id, "Edge cases: negatives, floats, very large ints.")
    add_comment_once(p2.id, demo.id, "Discriminant `D=b*b-4*a*c`, then roots with sqrt(D).")
    add_comment_once(p3.id, demo.id, "Use a hash map for O(n).")
    add_comment_once(p3.id, alice.id, "Handle duplicates: store first index only.")
    add_comment_once(p3.id, bob.id, "Also consider no-solution case; return None or [].")

    db.session.commit()

print("Populate complete.")