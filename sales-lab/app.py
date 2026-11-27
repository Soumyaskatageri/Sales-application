import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'local-learning-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+pymysql://salesuser:salespass@db:3306/salesdb')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(120), nullable=False)
    product = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    sale_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    @property
    def total(self):
        return self.quantity * self.unit_price

@app.before_request
def initialize_database():
    # Create tables and seed the demo account/sample sales once tables are available.
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(username='admin', password_hash=generate_password_hash('Admin123!')))
        db.session.commit()
    if Sale.query.count() == 0:
        sample = [
            Sale(customer='Asha Traders', product='Laptop', quantity=2, unit_price=65000, sale_date=datetime(2026,11,1).date()),
            Sale(customer='Bright Stores', product='Monitor', quantity=5, unit_price=12500, sale_date=datetime(2026,11,3).date()),
            Sale(customer='Kiran Enterprises', product='Keyboard', quantity=10, unit_price=900, sale_date=datetime(2026,11,8).date()),
            Sale(customer='Nova Retail', product='Laptop', quantity=1, unit_price=72000, sale_date=datetime(2026,11,12).date()),
        ]
        db.session.add_all(sample)
        db.session.commit()

@app.route('/', methods=['GET'])
def home():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    sales = Sale.query.order_by(Sale.sale_date.desc(), Sale.id.desc()).all()
    total_revenue = sum(s.total for s in sales)
    return render_template('dashboard.html', sales=sales, total_revenue=total_revenue)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username','').strip()).first()
        if user and check_password_hash(user.password_hash, request.form.get('password','')):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('home'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/sales/new', methods=['GET','POST'])
def new_sale():
    if not session.get('user_id'): return redirect(url_for('login'))
    if request.method == 'POST':
        try:
            sale = Sale(customer=request.form['customer'].strip(), product=request.form['product'].strip(),
                        quantity=int(request.form['quantity']), unit_price=float(request.form['unit_price']),
                        sale_date=datetime.strptime(request.form['sale_date'], '%Y-%m-%d').date())
            if sale.quantity <= 0 or sale.unit_price < 0 or not sale.customer or not sale.product:
                raise ValueError('Check customer, product, quantity and price fields.')
            db.session.add(sale); db.session.commit()
            flash('Sale saved to database!', 'success')
            return redirect(url_for('home'))
        except Exception:
            db.session.rollback()
            flash('Please enter valid sale details.', 'error')
    return render_template('sale_form.html', today=datetime.utcnow().date())

@app.route('/sales/<int:sale_id>/delete', methods=['POST'])
def delete_sale(sale_id):
    if not session.get('user_id'): return redirect(url_for('login'))
    sale = Sale.query.get_or_404(sale_id)
    db.session.delete(sale); db.session.commit()
    flash('Sale deleted.', 'success')
    return redirect(url_for('home'))

@app.route('/health')
def health():
    try:
        db.session.execute(db.text('SELECT 1'))
        return {'status':'ok', 'database':'connected'}, 200
    except Exception as e:
        return {'status':'error', 'database':'unavailable'}, 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
