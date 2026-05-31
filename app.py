from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import date
from functools import wraps

app = Flask(__name__)
# Esta clave secreta es obligatoria para encriptar las sesiones de forma segura
app.secret_key = 'clave_super_secreta_almundo_2026' 

DB_PATH = '/home/agencia2026/mysite/almundo.db'

# --- CONFIGURACIÓN DE USUARIOS ---
USUARIOS = {
    'agustina': 'ventas2026',
    'ariel': 'admin2026'
}

# --- PROTECCIÓN DE RUTAS ---
def login_requerido(f):
    @wraps(f)
    def funcion_protegida(*args, **kwargs):
        if 'usuario' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return funcion_protegida


def iniciar_db():
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pasajeros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            telefono TEXT NOT NULL,
            email TEXT,
            consulta TEXT,
            estado TEXT NOT NULL DEFAULT 'Nuevo',
            origen TEXT DEFAULT 'Web',
            fecha_proximo_contacto TEXT,
            presupuesto REAL DEFAULT 0.0,
            fecha_visita TEXT,
            agente TEXT,
            sucursal TEXT,
            moneda TEXT DEFAULT 'ARS',
            mayores INTEGER DEFAULT 1,
            menores INTEGER DEFAULT 0,
            edades_menores TEXT DEFAULT ''
        )
    ''')
    conexion.commit()
    conexion.close()

# --- RUTAS DE ACCESO (LOGIN/LOGOUT) ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['usuario']
        password = request.form['password']
        
        if usuario in USUARIOS and USUARIOS[usuario] == password:
            session['usuario'] = usuario
            return redirect(url_for('index'))
        else:
            flash('Usuario o contraseña incorrectos ❌')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('usuario', None) # Borra la sesión actual
    return redirect(url_for('login'))


# --- RUTAS DEL CRM (Ahora están protegidas) ---
@app.route('/')
@login_requerido
def index():
    estado_filtro = request.args.get('estado', 'Todos')
    hoy = date.today().strftime('%Y-%m-%d') 
    
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    
    if estado_filtro != 'Todos':
        cursor.execute("SELECT * FROM pasajeros WHERE estado = ? ORDER BY fecha_proximo_contacto ASC", (estado_filtro,))
    else:
        cursor.execute("SELECT * FROM pasajeros ORDER BY id DESC")
        
    pasajeros = cursor.fetchall()
    conexion.close()
    
    return render_template('index.html', pasajeros=pasajeros, estado_actual=estado_filtro, hoy=hoy)

@app.route('/agregar', methods=['POST'])
@login_requerido
def agregar():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    telefono = request.form['telefono']
    email = request.form['email']
    consulta = request.form['consulta']
    estado = request.form.get('estado', 'Nuevo')
    origen = request.form.get('origen', 'Web')
    fecha_proximo_contacto = request.form.get('fecha_proximo_contacto', '')
    presupuesto = request.form.get('presupuesto', 0.0)
    fecha_visita = request.form.get('fecha_visita', '')
    agente = request.form.get('agente', '')
    sucursal = request.form.get('sucursal', '')
    moneda = request.form.get('moneda', 'ARS')
    mayores = request.form.get('mayores', 1)
    menores = request.form.get('menores', 0)
    edades_menores = request.form.get('edades_menores', '')

    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    
    cursor.execute('''
        INSERT INTO pasajeros (nombre, apellido, telefono, email, consulta, estado, origen, fecha_proximo_contacto, presupuesto, fecha_visita, agente, sucursal, moneda, mayores, menores, edades_menores) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (nombre, apellido, telefono, email, consulta, estado, origen, fecha_proximo_contacto, presupuesto, fecha_visita, agente, sucursal, moneda, mayores, menores, edades_menores))
    
    conexion.commit()
    conexion.close()
    
    return redirect(url_for('index'))

@app.route('/editar/<int:id>')
@login_requerido
def editar(id):
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM pasajeros WHERE id = ?", (id,))
    pasajero = cursor.fetchone()
    conexion.close()
    return render_template('editar.html', pasajero=pasajero)

@app.route('/actualizar/<int:id>', methods=['POST'])
@login_requerido
def actualizar(id):
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    telefono = request.form['telefono']
    email = request.form['email']
    consulta = request.form['consulta']
    estado = request.form.get('estado')
    origen = request.form.get('origen')
    fecha_proximo_contacto = request.form.get('fecha_proximo_contacto')
    presupuesto = request.form.get('presupuesto', 0.0)
    fecha_visita = request.form.get('fecha_visita')
    agente = request.form.get('agente')
    sucursal = request.form.get('sucursal')
    moneda = request.form.get('moneda', 'ARS')
    mayores = request.form.get('mayores', 1)
    menores = request.form.get('menores', 0)
    edades_menores = request.form.get('edades_menores', '')

    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    
    cursor.execute('''
        UPDATE pasajeros 
        SET nombre=?, apellido=?, telefono=?, email=?, consulta=?, 
            estado=?, origen=?, fecha_proximo_contacto=?, presupuesto=?, fecha_visita=?,
            agente=?, sucursal=?, moneda=?, mayores=?, menores=?, edades_menores=?
        WHERE id=?
    ''', (nombre, apellido, telefono, email, consulta, estado, origen, fecha_proximo_contacto, presupuesto, fecha_visita, agente, sucursal, moneda, mayores, menores, edades_menores, id))
    
    conexion.commit()
    conexion.close()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    iniciar_db()
    app.run(debug=True, host='0.0.0.0', port=5001)