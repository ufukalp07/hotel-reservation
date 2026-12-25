from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'grand-horizon-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hotel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

ADMIN_USER = 'admin'
ADMIN_PASS = 'admin123'

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(10), unique=True, nullable=False)
    room_type = db.Column(db.String(50), nullable=False)
    price_per_night = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(200), nullable=False)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    guest_name = db.Column(db.String(100), nullable=False)
    guest_email = db.Column(db.String(100), nullable=False)
    check_in = db.Column(db.String(20), nullable=False)
    check_out = db.Column(db.String(20), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    room = db.relationship('Room', backref=db.backref('bookings', lazy=True))

def seed_database():
    if Room.query.count() == 0:
        sample_rooms = [
            Room(room_number='101', room_type='Standard Single Room', price_per_night=80.0, capacity=1, description='Cozy room with city view, free Wi-Fi, and work desk.'),
            Room(room_number='202', room_type='Deluxe Double Room', price_per_night=140.0, capacity=2, description='Spacious room with king-size bed, balcony, and breakfast included.'),
            Room(room_number='305', room_type='Executive Ocean Suite', price_per_night=250.0, capacity=4, description='Luxury suite with panoramic sea view, jacuzzi, and private lounge.')
        ]
        db.session.bulk_save_objects(sample_rooms)
        db.session.commit()

@app.route('/', methods=['GET'])
def index():
    min_capacity = request.args.get('capacity', type=int)
    max_price = request.args.get('max_price', type=float)

    query = Room.query
    if min_capacity:
        query = query.filter(Room.capacity >= min_capacity)
    if max_price:
        query = query.filter(Room.price_per_night <= max_price)

    rooms = query.all()
    return render_template('index.html', rooms=rooms, selected_capacity=min_capacity, selected_max_price=max_price)

@app.route('/book/<int:room_id>', methods=['POST'])
def book_room(room_id):
    room = Room.query.get_or_404(room_id)
    guest_name = request.form['guest_name']
    guest_email = request.form['guest_email']
    check_in_str = request.form['check_in']
    check_out_str = request.form['check_out']
    d1 = datetime.strptime(check_in_str, '%Y-%m-%d')
    d2 = datetime.strptime(check_out_str, '%Y-%m-%d')
    nights = (d2 - d1).days
    if nights <= 0:
        flash('Check-out date must be after check-in date!', 'danger')
        return redirect(url_for('index'))
    for b in Booking.query.filter_by(room_id=room.id).all():
        if not (check_out_str <= b.check_in or check_in_str >= b.check_out):
            flash(f'Sorry! Room {room.room_number} is already booked between {b.check_in} and {b.check_out}.', 'danger')
            return redirect(url_for('index'))
    total_price = nights * room.price_per_night
    db.session.add(Booking(guest_name=guest_name, guest_email=guest_email, check_in=check_in_str, check_out=check_out_str, total_price=total_price, room_id=room.id))
    db.session.commit()
    flash(f'Success! Room {room.room_number} booked for {nights} nights (Total: ${total_price}).', 'success')
    return redirect(url_for('my_bookings'))

@app.route('/bookings')
def my_bookings():
    return render_template('my_bookings.html', bookings=Booking.query.all())

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST' and 'username' in request.form:
        if request.form['username'] == ADMIN_USER and request.form['password'] == ADMIN_PASS:
            session['is_admin'] = True
            flash('Logged in as Administrator.', 'success')
        else:
            flash('Invalid credentials!', 'danger')
    if not session.get('is_admin'):
        return render_template('admin.html', logged_in=False)
    return render_template('admin.html', logged_in=True, rooms=Room.query.all(), bookings=Booking.query.all())

@app.route('/admin/add_room', methods=['POST'])
def add_room():
    if not session.get('is_admin'): return redirect(url_for('admin'))
    db.session.add(Room(room_number=request.form['room_number'], room_type=request.form['room_type'], price_per_night=float(request.form['price_per_night']), capacity=int(request.form['capacity']), description=request.form['description']))
    db.session.commit()
    flash('New room added successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/delete_booking/<int:booking_id>')
def delete_booking(booking_id):
    if not session.get('is_admin'): return redirect(url_for('admin'))
    booking = Booking.query.get_or_404(booking_id)
    db.session.delete(booking)
    db.session.commit()
    flash('Reservation cancelled.', 'warning')
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return redirect(url_for('index'))

with app.app_context():
    db.create_all()
    seed_database()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
