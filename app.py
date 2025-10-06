from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'flask_db'

mysql = MySQL(app)

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['username']
        password = request.form['password']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM usuarios WHERE username = %s', (usuario,))
        account = cursor.fetchone()
        if account and check_password_hash(account['password'], password):
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            return redirect(url_for('dashboard'))
        else:
            flash("Usuario o contraseña incorrectos", "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        usuario = request.form['username']
        password = generate_password_hash(request.form['password'])
        cursor = mysql.connection.cursor()
        cursor.execute('INSERT INTO usuarios (username, password) VALUES (%s, %s)', (usuario, password))
        mysql.connection.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        return render_template('dashboard.html', username=session['username'])
    return redirect(url_for('login'))

@app.route('/categorias')
def categorias():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM categorias')
    data = cursor.fetchall()
    return render_template('categories.html', categorias=data)

@app.route('/add_categoria', methods=['POST'])
def add_categoria():
    nombre = request.form['nombre']
    cursor = mysql.connection.cursor()
    cursor.execute('INSERT INTO categorias (nombre) VALUES (%s)', (nombre,))
    mysql.connection.commit()
    return redirect(url_for('categorias'))

@app.route('/delete_categoria/<int:id>')
def delete_categoria(id):
    cursor = mysql.connection.cursor()
    cursor.execute('DELETE FROM categorias WHERE id=%s', (id,))
    mysql.connection.commit()
    return redirect(url_for('categorias'))

@app.route('/productos')
def productos():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""SELECT p.id, p.nombre, c.nombre AS categoria 
                      FROM productos p 
                      JOIN categorias c ON p.id_categoria = c.id""")
    data = cursor.fetchall()
    return render_template('products.html', productos=data)

@app.route('/add_producto', methods=['POST'])
def add_producto():
    nombre = request.form['nombre']
    id_categoria = request.form['id_categoria']
    cursor = mysql.connection.cursor()
    cursor.execute('INSERT INTO productos (nombre, id_categoria) VALUES (%s,%s)', (nombre, id_categoria))
    mysql.connection.commit()
    return redirect(url_for('productos'))

@app.route('/delete_producto/<int:id>')
def delete_producto(id):
    cursor = mysql.connection.cursor()
    cursor.execute('DELETE FROM productos WHERE id=%s', (id,))
    mysql.connection.commit()
    return redirect(url_for('productos'))

if __name__ == "__main__":
    app.run(debug=True)
