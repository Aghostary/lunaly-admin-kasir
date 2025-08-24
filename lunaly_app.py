# app.py
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

# Inisialisasi aplikasi Flask
app = Flask(__name__)
# Kunci rahasia dibutuhkan untuk mengelola sesi (session) pengguna
app.secret_key = 'kunci-rahasia-lunaly-yang-aman'

# --- DATABASE PENGGUNA & PRODUK (SEMENTARA) ---
# Di aplikasi nyata, ini akan berasal dari database sungguhan.
USERS = {
    'admin': {'password': 'admin123', 'role': 'Admin', 'name': 'Admin LUNALY'},
    'kasir': {'password': 'kasir123', 'role': 'Kasir', 'name': 'Kasir 1'}
}

# Data produk awal, akan di-reset setiap kali server dimulai ulang.
# Untuk data permanen, kita perlu database seperti SQLite atau PostgreSQL.
PRODUCTS = [
    {'id': 1, 'name': 'Cincin Mutiara', 'price': 75000, 'stock': 20, 'image': 'https://placehold.co/300x300/f871b1/ffffff?text=Cincin'},
    {'id': 2, 'name': 'Kalung Kristal', 'price': 125000, 'stock': 15, 'image': 'https://placehold.co/300x300/fb923c/ffffff?text=Kalung'},
    {'id': 3, 'name': 'Gelang Manik', 'price': 55000, 'stock': 30, 'image': 'https://placehold.co/300x300/facc15/ffffff?text=Gelang'},
    {'id': 4, 'name': 'Anting Emas', 'price': 95000, 'stock': 25, 'image': 'https://placehold.co/300x300/a3e635/ffffff?text=Anting'},
]

# --- HALAMAN & RUTE (ROUTES) ---

@app.route('/')
def home():
    """Halaman utama, mengarahkan ke dashboard jika sudah login, jika tidak ke halaman login."""
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Menampilkan halaman login dan menangani proses login."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user_data = USERS.get(username)
        if user_data and user_data['password'] == password:
            # Simpan informasi pengguna di session
            session['user'] = {'username': username, 'role': user_data['role'], 'name': user_data['name']}
            return redirect(url_for('dashboard'))
        else:
            # Jika login gagal, tampilkan kembali halaman login dengan pesan error
            return render_template('login.html', error="Username atau password salah!")
            
    # Jika metodenya GET, tampilkan halaman login
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    """Menampilkan halaman aplikasi utama setelah login."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # Kirim informasi user yang sedang login ke template HTML
    user_info = session['user']
    return render_template('index.html', user=user_info)

@app.route('/logout')
def logout():
    """Menghapus sesi pengguna dan mengarahkan kembali ke halaman login."""
    session.pop('user', None)
    return redirect(url_for('login'))

# --- API (Application Programming Interface) UNTUK DATA ---
# Bagian ini digunakan oleh JavaScript di frontend untuk mengambil dan mengirim data tanpa me-refresh halaman.

@app.route('/api/products', methods=['GET'])
def get_products():
    """API untuk mendapatkan semua data produk."""
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    return jsonify(PRODUCTS)

@app.route('/api/products', methods=['POST'])
def add_or_update_product():
    """API untuk menambah atau mengubah produk."""
    # Hanya Admin yang boleh mengakses fungsi ini
    if 'user' not in session or session['user']['role'] != 'Admin':
        return jsonify({'error': 'Forbidden'}), 403

    data = request.json
    product_id = data.get('id')

    if product_id: # Jika ada ID, berarti ini adalah proses update
        product = next((p for p in PRODUCTS if p['id'] == product_id), None)
        if product:
            product.update(data)
    else: # Jika tidak ada ID, ini adalah produk baru
        new_id = max(p['id'] for p in PRODUCTS) + 1 if PRODUCTS else 1
        data['id'] = new_id
        PRODUCTS.append(data)
    
    return jsonify({'status': 'success', 'products': PRODUCTS})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """API untuk menghapus produk."""
    global PRODUCTS
    # Hanya Admin yang boleh mengakses fungsi ini
    if 'user' not in session or session['user']['role'] != 'Admin':
        return jsonify({'error': 'Forbidden'}), 403
    
    PRODUCTS = [p for p in PRODUCTS if p['id'] != product_id]
    return jsonify({'status': 'success'})

@app.route('/api/checkout', methods=['POST'])
def checkout():
    """API untuk memproses checkout dan mengurangi stok."""
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    cart = request.json.get('cart', [])
    for item in cart:
        product = next((p for p in PRODUCTS if p['id'] == item['id']), None)
        if product and product['stock'] >= item['quantity']:
            product['stock'] -= item['quantity']
        else:
            return jsonify({'status': 'error', 'message': f"Stok untuk {item['name']} tidak mencukupi!"}), 400
            
    return jsonify({'status': 'success', 'message': 'Transaksi berhasil!'})

# Menjalankan aplikasi jika file ini dieksekusi secara langsung
if __name__ == '__main__':
    app.run(debug=True)
