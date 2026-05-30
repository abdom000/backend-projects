import smtplib
from threading import Thread
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from .models import db, User
from .forms import AccountForm, ChangePasswordForm, RequestResetForm, ResetPasswordForm

account_bp = Blueprint('account', __name__, url_prefix='/account')

def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

def generate_reset_token(email: str) -> str:
    return _serializer().dumps(email, salt='password-reset')

def verify_reset_token(token: str, max_age: int):
    try:
        email = _serializer().loads(token, salt='password-reset', max_age=max_age)
        return email
    except (SignatureExpired, BadSignature):
        return None

def send_email_async(subject: str, body: str, to_email: str):
    def _task():
        mode = current_app.config.get('MAIL_MODE', 'console')
        sender = current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@studyhub.local')
        if mode == 'smtp' and current_app.config.get('MAIL_SERVER'):
            server = current_app.config['MAIL_SERVER']
            port = current_app.config['MAIL_PORT']
            use_tls = current_app.config['MAIL_USE_TLS']
            username = current_app.config.get('MAIL_USERNAME')
            password = current_app.config.get('MAIL_PASSWORD')
            msg = f"From: {sender}\r\nTo: {to_email}\r\nSubject: {subject}\r\n\r\n{body}"
            with smtplib.SMTP(server, port) as s:
                if use_tls:
                    s.starttls()
                if username and password:
                    s.login(username, password)
                s.sendmail(sender, [to_email], msg.encode('utf-8'))
        else:
            logpath = current_app.root_path + '/../reset_emails.log'
            try:
                with open(logpath, 'a', encoding='utf-8') as f:
                    f.write(f"TO: {to_email}\nSUBJECT: {subject}\n{body}\n---\n")
            except Exception:
                pass
            print('[EMAIL:console]', subject, to_email, body)
    Thread(target=_task, daemon=True).start()

@account_bp.route('/', methods=['GET', 'POST'])
@login_required
def account_home():
    form = AccountForm(obj=current_user)
    if form.validate_on_submit():
        exists_user = User.query.filter(User.email == form.email.data, User.id != current_user.id).first()
        exists_username = User.query.filter(User.username == form.username.data, User.id != current_user.id).first()
        if exists_user:
            flash('Email already used.', 'danger')
            return render_template('account.html', form=form)
        if exists_username:
            flash('Username already used.', 'danger')
            return render_template('account.html', form=form)
        current_user.username = form.username.data
        current_user.email = form.email.data
        db.session.commit()
        flash('Account updated.', 'success')
        return redirect(url_for('account.account_home'))
    return render_template('account.html', form=form)

@account_bp.route('/password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Current password is incorrect.', 'danger')
            return render_template('change_password.html', form=form)
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('Password changed.', 'success')
        return redirect(url_for('account.account_home'))
    return render_template('change_password.html', form=form)

@account_bp.route('/forgot', methods=['GET', 'POST'])
def forgot():
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            token = generate_reset_token(user.email)
            reset_url = url_for('account.reset', token=token, _external=True)
            body = f"Reset your password: {reset_url}\nThis link expires in {current_app.config.get('RESET_TOKEN_MAX_AGE', 3600)//60} minutes."
            send_email_async('StudyHub: Reset Password', body, user.email)
        flash('If the email exists, a reset link has been sent.', 'info')
        return redirect(url_for('auth.login'))
    return render_template('forgot_password.html', form=form)

@account_bp.route('/reset/<token>', methods=['GET', 'POST'])
def reset(token):
    email = verify_reset_token(token, current_app.config.get('RESET_TOKEN_MAX_AGE', 3600))
    if not email:
        flash('Reset link is invalid or expired.', 'danger')
        return redirect(url_for('account.forgot'))
    user = User.query.filter_by(email=email).first_or_404()
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash('Password has been reset. You can log in now.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('reset_password.html', form=form)