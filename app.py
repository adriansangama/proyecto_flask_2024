from unittest import result
from flask import Flask,render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re
import pendulum

pendulum.set_locale('es')

app = Flask(__name__)
# Cambie esto a su clave secreta (puede ser cualquier cosa, es para protección adicional)
app.secret_key="super secret key"
# Ingrese los detalles de conexión de su base de datos a continuación

app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '123456'
app.config['MYSQL_DB'] = 'pagos'
# Inicializar MySQL
mysql = MySQL(app)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    idCuenta = session['idCuenta']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerCuentasPorUsuario ({})'.format(idCuenta))
    CuentasAbiertas = cursor.fetchall()
    return render_template('home.html',CuentasAbiertas=CuentasAbiertas)

@app.route('/guardar',methods=["POST","GET"])
def guardar():
     if request.method == 'POST':
        cod=request.form['txtcodigo']
        nom=request.form['txtnombre']
        tel=request.form['txttelefono']
        sue=request.form['txtsueldo']
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO TBCLIENTES VALUES(%s,%s,%s,%s)",(cod,nom,tel,sue))
        mysql.connection.commit()
        return 'recibido'

# http://localhost:5000/pythonlogin/ - la siguiente será nuestra página de inicio de sesión, que utilizará solicitudes GET y POST
@app.route('/pythonlogin/', methods=['GET', 'POST'])
def login():
    # Mensaje de salida si algo sale mal...
    msg = ''
    # Comprobar si existen solicitudes POST de "nombre de usuario" y "contraseña" (formulario enviado por el usuario)
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        # Crear variables para facilitar el acceso
        email = request.form['email']
        password = request.form['password']
        # Verificar si la cuenta existe usando MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM cuenta_login WHERE email = %s AND password = %s', (email, password,))
        # Obtener un registro y devolver el resultado
        account = cursor.fetchone()
        # Si la cuenta existe en la tabla de cuentas en la base de datos
        if account:
            # Crear datos de sesión, podemos acceder a estos datos en otras rutas
            session['loggedin'] = True
            session['idCuenta']=account['idCuenta']
            session['usuario'] = account['usuario']
            session['email'] = account['email']
            session['password'] = account['password']
            # Redirigir a la página de inicio
            return redirect(url_for('home'))
        else:
            # La cuenta no existe o el nombre de usuario/contraseña son incorrectos
            msg = 'Incorrect email/password!'
    # Mostrar el formulario de inicio de sesión con el mensaje (si corresponde)
    return render_template('index.html', msg=msg)

@app.route('/pythonlogin/logout')
def logout():
    #
    session.pop('loggedin',None)
    session.pop('email',None)
    session.pop('password',None)

    return redirect(url_for('login'))

# http://localhost:5000/pythonlogin/register - la siguiente será nuestra página de inicio de sesión, que utilizará solicitudes GET y POST
@app.route('/pythonlogin/register', methods=['GET', 'POST'])
def register():
    # Mensaje de salida si algo sale mal...
    msg = ''
    # Comprobar si existen solicitudes POST "usuario", "email" y "contraseña" (formulario enviado por el usuario)
    if request.method == 'POST' and 'usuario' in request.form and 'email' in request.form and 'password':
        # Crear variables para facilitar el acceso
        usuario = request.form['usuario']
        email = request.form['email']
        password = request.form['password']
        # Verificar si la cuenta existe usando MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM cuenta_login WHERE usuario = %s', (usuario,))
        account = cursor.fetchone()
        # Si la cuenta existe, muestra los controles de error y validación
        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[A-Za-z0-9]+', usuario):
            msg = 'Username must contain only characters and numbers!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not usuario or not email or not password:
            msg = 'Please fill out the form!'
        else:
            # La cuenta no existe y los datos del formulario son válidos, ahora inserte una nueva cuenta en la tabla de cuentas
            cursor.execute('INSERT INTO cuenta_login VALUES (NULL,%s, %s, %s)', (usuario,email,password))
            mysql.connection.commit()
            msg = 'You have successfully registered!'

    elif request.method == 'POST':
        # El formulario está vacío... (sin datos POST)
        msg = 'Please fill out the form!'
    # Mostrar formulario de registro con mensaje (si corresponde)
    return render_template('register.html', msg=msg)

# http://localhost:5000/pythonlogin/cuentabcp - la siguiente será nuestra página de inicio de sesión, que utilizará solicitudes GET y POST
@app.route('/cuentabanco', methods=['GET', 'POST'])
def cuentabanco():
    # Mensaje de salida si algo sale mal...
    msg = ''
    # Comprobar si existen solicitudes POST "usuario", "email" y "contraseña" (formulario enviado por el usuario)
    idCuenta = session['idCuenta']
    if request.method == 'POST' and 'num_cuenta' in request.form and 'saldo'in request.form and 'idBanco'in request.form and 'idCuenta' in request.form and 'idMoneda' in request.form and 'gridRadios':
        # Crear variables para facilitar el acceso
        idCuenta = session['idCuenta']
        num_cuenta = request.form['num_cuenta']
        saldo = request.form['saldo']
        idBanco = request.form['idBanco']
        idMoneda = request.form['idMoneda']
        idTipoCuenta = request.form['gridRadios']
        # Verificar si la cuenta existe usando MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM cuenta_banco WHERE num_cuenta = %s', (num_cuenta,))
        account = cursor.fetchone()          
        # Si la cuenta existe, muestra los controles de error y validación
        if account:
            msg = '¡La cuenta ya existe!'
        elif not re.match(r'[A-Za-z0-9]+', num_cuenta):
            msg = 'num_cuenta must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', saldo):
            msg = 'saldo must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idBanco):
            msg = 'idBanco must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', str(idCuenta)):
            msg = 'idCuenta must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idMoneda):
            msg = 'idMoneda must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idTipoCuenta):
            msg = 'idTipoCuenta must contain only characters and numbers!'
        elif not num_cuenta or not saldo or not idBanco or not idCuenta or not idMoneda or not idTipoCuenta:
            msg = 'Por favor rellena el formulario!'
        else:
            # La cuenta no existe y los datos del formulario son válidos, ahora inserte una nueva cuenta en la tabla de cuentas
            cursor.execute('INSERT INTO cuenta_banco VALUES (null,%s, %s, %s, %s, %s, %s)', (num_cuenta,saldo,idBanco,idMoneda,idTipoCuenta,idCuenta))
            mysql.connection.commit()
            msg = '¡Se ha registrado exitosamente!'
    elif request.method == 'POST':
        # El formulario está vacío... (sin datos POST)
        msg = 'Por favor rellena el formulario!'
    #Consulta para mostrar los bancos en el combobox
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerBancos()')
    bancos = cursor.fetchall()
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerCuentasPorUsuario ({})'.format(idCuenta))
    CuentasAbiertas = cursor.fetchall()
    #Mostrar formulario de registro con mensaje (si corresponde)
    return render_template('cuentabanco.html', msg=msg,bancos=bancos,CuentasAbiertas=CuentasAbiertas)

@app.route('/pagos', methods=['GET', 'POST'])
def pagos():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    # Mensaje de salida si algo sale mal...
    msg = ''
    # Comprobar si existen solicitudes POST "usuario", "email" y "contraseña" (formulario enviado por el usuario)
    idCuenta = session['idCuenta']
    if request.method == 'POST' and 'idCategoria' in request.form and 'idCuentaBanco' in request.form and 'idCuenta' in request.form and 'monto' in request.form and 'descripcion' in request.form and 'fecha_pago':
        # Crear variables para facilitar el acceso
        idCategoria=request.form['idCategoria']
        idCuentaBanco=request.form['idCuentaBanco']
        monto=request.form['monto']
        descripcion=request.form['descripcion']
        now_local = pendulum.now('America/Lima')
        fecha = now_local.format('DD MMM YYYY [-] hh:mm A')
        fecha_formateada = fecha.replace('a. m.','am').replace('p. m.','pm')
        fecha_pago=fecha_formateada
        #procedure para realizar pagos y actualizar monto
        cursor.excute('call sp_RealizarPagos(%s, %s)'.format(idCuenta,monto))

        cursor.execute('INSERT INTO pagos VALUES (NULL, %s,%s,%s,%s,%s,%s)', (idCategoria,idCuentaBanco,idCuenta,monto,descripcion,fecha_pago))
        mysql.connection.commit()
        msg = 'You have successfully registered!'
        print("ingresa if")
        return redirect(url_for('pagos'))

    elif request.method == 'POST':
        # El formulario está vacío... (sin datos POST)
        msg = '¡Por favor rellene el formulario!'
        print("ingresa elif")
    cursor.execute('call sp_VerCuentasAbiertas({})'.format(idCuenta))
    CuentasAbiertas = cursor.fetchall()
    #consulta categorias
    cursor.execute('call sp_VerCategorias()')
    Categorias = cursor.fetchall()
    #consulta por gastos
    cursor.execute('call sp_VerPagosPorUsuario ({})'.format(idCuenta))
    Pagos = cursor.fetchall()
    #cuentas por usuario
    cursor.execute('call sp_VerCuentasPorUsuario ({})'.format(idCuenta))
    CuentasPorUsuario = cursor.fetchall()
    print("ingresa afuera del if y else")
    return render_template('pagos.html',msg=msg,CuentasAbiertas=CuentasAbiertas,Pagos=Pagos,Categorias=Categorias,CuentasPorUsuario=CuentasPorUsuario)    

@app.route('/notificacion', methods=['GET', 'POST'])
def notificacion():
    # Mensaje de salida si algo sale mal...
    msg = ''
    # Comprobar si existen solicitudes POST "usuario", "email" y "contraseña" (formulario enviado por el usuario)
    idCuenta = session['idCuenta']
    if request.method == 'POST' and 'titulo' in request.form and 'fecha_prox' in request.form and 'monto' in request.form and 'num_tiempo'in request.form and 'descripcion'in request.form and 'idMoneda'in request.form and 'idCategoria'in request.form and 'idUTiempo'in request.form and 'idCuenta':
        # Crear variables para facilitar el acceso
        titulo=request.form['titulo']
        fecha_prox=request.form['fecha_prox']
        monto=request.form['monto']
        num_tiempo=request.form['num_tiempo']
        descripcion=request.form['descripcion']
        idMoneda=request.form['idMoneda']
        idUTiempo=request.form['idUTiempo']
        idCategoria = request.form['idCategoria']    
        # Verificar si la cuenta existe usando MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM proximo_pago WHERE titulo = %s', (titulo,))
        account = cursor.fetchone()          
        # Si la cuenta existe, muestra los controles de error y validación
        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[A-Za-z0-9]+', titulo):
            msg = 'titulo must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', fecha_prox):
            msg = 'fecha_prox must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', monto):
            msg = 'monto must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', num_tiempo):
            msg = 'num_tiempo must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', str(idCuenta)):
            msg = 'idCuenta must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idMoneda):
            msg = 'idMoneda must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idUTiempo):
            msg = 'idUTiempo must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', idCategoria):
            msg = 'idCategoria must contain only characters and numbers!'
        elif not re.match(r'[A-Za-z0-9]+', descripcion):
            msg = 'descripcion must contain only characters and numbers!'
        elif not titulo or not fecha_prox or not monto or not num_tiempo or not idCuenta or not idMoneda or not idUTiempo or not idCategoria or not descripcion:
            msg = 'Please fill out the form!'
        else:
            # La cuenta no existe y los datos del formulario son válidos, ahora inserte una nueva cuenta en la tabla de cuentas
            cursor.execute('INSERT INTO proximo_pago VALUES (NULL,%s, %s, %s, %s,%s, %s, %s, %s, %s)', (titulo,fecha_prox,monto,num_tiempo,descripcion,idMoneda,idCategoria,idUTiempo,idCuenta))
            mysql.connection.commit()
            msg = 'You have successfully registered!'

    elif request.method == 'POST':
        # El formulario está vacío... (sin datos POST)
        msg = 'Please fill out the form!'
    #consulta categorias
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerCategorias()')
    categorias = cursor.fetchall()
    #consulta tiempos
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerTiempos()')
    tiempos = cursor.fetchall()
    #consulta proxpagos
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('call sp_VerProxPagos({})'.format(idCuenta))
    proxpagos = cursor.fetchall()
    return render_template('notificacion.html',msg=msg,categorias=categorias,tiempos=tiempos,proxpagos=proxpagos)

if __name__ == '__main__' :
    app.run(port=5000,debug=True) 