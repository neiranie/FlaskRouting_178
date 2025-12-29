from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3

app = Flask(__name__)

# --- 1. INISIALISASI DATABASE ---
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- 2. HTML ---
# Menggabungkan CSS dan HTML untuk Login & Registrasi
HTML_LAYOUT = """
<!DOCTYPE html>
<html>
<head>
    <title>Flask SQLite App</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background-color: #f0f2f5; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .container { background: white; padding: 2rem; border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); width: 320px; text-align: center; }
        input { width: 100%; padding: 10px; margin: 8px 0; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background-color: #1877f2; border: none; border-radius: 5px; color: white; cursor: pointer; font-weight: bold; }
        .msg { color: #d93025; font-size: 13px; margin-bottom: 10px; }
        .success { color: #1e8e3e; }
        a { font-size: 13px; color: #1877f2; text-decoration: none; }
    </style>
</head>
<body>
    <div class="container">
        {{ content | safe }}
    </div>
</body>
</html>
"""

# --- 3. LOGIKA ROUTING ---
@app.route('/')
def home():
    content = """
        <h2>Selamat Datang</h2>
        <p>Silakan pilih menu:</p>
        <a href="/login"><button>Ke Halaman Login</button></a><br><br>
        <a href="/register">Belum punya akun? Daftar di sini</a>
    """
    return render_template_string(HTML_LAYOUT, content=content)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ""
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        
        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user, pw))
            conn.commit()
            conn.close()
            msg = '<p class="success">Registrasi Berhasil! Silakan <a href="/login">Login</a></p>'
        except sqlite3.IntegrityError:
            msg = '<p class="msg">Username sudah terdaftar!</p>'

    content = f"""
        <h2>Registrasi</h2>
        {msg}
        <form method="POST">
            <input type="text" name="username" placeholder="Username Baru" required>
            <input type="password" name="password" placeholder="Password Baru" required>
            <button type="submit">Daftar Akun</button>
        </form>
        <br><a href="/">Kembali</a>
    """
    return render_template_string(HTML_LAYOUT, content=content)

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ""
    if request.method == 'POST':
        user_input = request.form.get('username')
        pw_input = request.form.get('password')

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (user_input, pw_input))
        user = cursor.fetchone()
        conn.close()

        if user:
            return f"<h1>Halo {user[1]}, Anda berhasil masuk!</h1><a href='/'>Logout</a>"
        else:
            msg = '<p class="msg">Username atau Password salah!</p>'

    content = f"""
        <h2>Login</h2>
        {msg}
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Masuk</button>
        </form>
        <br><a href="/register">Buat akun baru</a>
    """
    return render_template_string(HTML_LAYOUT, content=content)

if __name__ == '__main__':
    app.run(debug=True)