import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, current_app, render_template, redirect, url_for, flash, request, send_from_directory, jsonify
from flask_login import login_required, current_user
from .models import db, Category, Post, Comment
from .forms import PostForm, CommentForm
import os
import time
import requests

main_bp = Blueprint('main', __name__)

@main_bp.route('/static/<path:filename>')
def static_files(filename):
    base = os.path.join(os.path.dirname(__file__), 'static')
    return send_from_directory(base, filename)

@main_bp.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@main_bp.route('/')
def index():
    categories = Category.query.order_by(Category.name.asc()).all()
    recent_posts = Post.query.order_by(Post.created_at.desc()).limit(10).all()
    return render_template('index.html', categories=categories, posts=recent_posts)

@main_bp.route('/debug-sentry')
def debug_sentry():
    # Endpoint to intentionally raise an error for Sentry/GlitchTip validation
    raise RuntimeError('This is a test error for GlitchTip/Sentry integration')

@main_bp.route('/health')
def health():
    # A simple readiness check
    return jsonify({"status": "ok", "time": int(time.time())})

@main_bp.route('/heartbeat', methods=['POST', 'GET'])
def heartbeat():
    # Proxy heartbeat to GlitchTip if configured
    hb_url = current_app.config.get('GLITCHTIP_HEARTBEAT_URL') or os.environ.get('GLITCHTIP_HEARTBEAT_URL')
    if not hb_url:
        return jsonify({"status": "skipped", "reason": "GLITCHTIP_HEARTBEAT_URL not set"}), 200
    try:
        resp = requests.get(hb_url, timeout=5)
        return jsonify({"status": "sent", "glitchtip_status": resp.status_code}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500

@main_bp.route('/category/<int:category_id>')
def category_view(category_id):
    category = Category.query.get_or_404(category_id)
    posts = Post.query.filter_by(category_id=category.id).order_by(Post.created_at.desc()).all()
    return render_template('category.html', category=category, posts=posts)

@main_bp.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('Please log in to comment.', 'warning')
            return redirect(url_for('auth.login', next=url_for('main.post_detail', post_id=post_id)))
        comment = Comment(content=form.content.data, author_id=current_user.id, post_id=post.id)
        db.session.add(comment)
        db.session.commit()
        flash('Comment added!', 'success')
        return redirect(url_for('main.post_detail', post_id=post.id))
    comments = Comment.query.filter_by(post_id=post.id).order_by(Comment.created_at.asc()).all()
    return render_template('post_detail.html', post=post, form=form, comments=comments)

def allowed_file(filename: str) -> bool:
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config['ALLOWED_EXTENSIONS']

@main_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    form = PostForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name.asc()).all()]
    if form.validate_on_submit():
        filename = None
        if form.image.data:
            file = form.image.data
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.utcnow().timestamp()}_{file.filename}")
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            else:
                flash('Invalid image type.', 'danger')
                return render_template('create_post.html', form=form)

        post = Post(
            title=form.title.data,
            content=form.content.data,
            category_id=form.category_id.data,
            author_id=current_user.id,
            image_filename=filename
        )
        db.session.add(post)
        db.session.commit()
        flash('Post created!', 'success')
        return redirect(url_for('main.post_detail', post_id=post.id))
    return render_template('create_post.html', form=form)

@main_bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id:
        flash('You can only edit your own posts.', 'danger')
        return redirect(url_for('main.post_detail', post_id=post.id))
    form = PostForm(obj=post)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name.asc()).all()]
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.category_id = form.category_id.data
        db.session.commit()
        flash('Post updated.', 'success')
        return redirect(url_for('main.post_detail', post_id=post.id))
    return render_template('edit_post.html', form=form, post=post)

@main_bp.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id:
        flash('You can only delete your own posts.', 'danger')
        return redirect(url_for('main.post_detail', post_id=post.id))
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('main.index'))

from .forms import CategoryForm

@main_bp.route('/categories/manage')
@login_required
def categories_manage():
    cats = Category.query.order_by(Category.name.asc()).all()
    return render_template('categories_admin.html', categories=cats)

@main_bp.route('/categories/new', methods=['GET', 'POST'])
@login_required
def category_new():
    form = CategoryForm()
    if form.validate_on_submit():
        if Category.query.filter_by(name=form.name.data).first():
            flash('Category name already exists.', 'danger')
            return render_template('category_form.html', form=form, action='New')
        c = Category(name=form.name.data, description=form.description.data)
        db.session.add(c)
        db.session.commit()
        flash('Category created.', 'success')
        return redirect(url_for('main.categories_manage'))
    return render_template('category_form.html', form=form, action='New')

@main_bp.route('/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
def category_edit(category_id):
    c = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=c)
    if form.validate_on_submit():
        exists = Category.query.filter(Category.name == form.name.data, Category.id != c.id).first()
        if exists:
            flash('Category name already exists.', 'danger')
            return render_template('category_form.html', form=form, action='Edit')
        c.name = form.name.data
        c.description = form.description.data
        db.session.commit()
        flash('Category updated.', 'success')
        return redirect(url_for('main.categories_manage'))
    return render_template('category_form.html', form=form, action='Edit')

@main_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
def category_delete(category_id):
    c = Category.query.get_or_404(category_id)
    db.session.delete(c)
    db.session.commit()
    flash('Category deleted.', 'info')
    return redirect(url_for('main.categories_manage'))