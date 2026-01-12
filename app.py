from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user

app = Flask(__name__)

app.config['SECRET_KEY'] = 'ElDiego.1986' # Cambia esto por algo aleatorio
login_manager = LoginManager(app)
login_manager.login_view = 'login' # Indica a dónde redirigir si no hay sesión

# Creamos un usuario simple
class Usuario(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    return Usuario(user_id)

# Configuración de la base de datos (se creará un archivo llamado blog.db)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
db = SQLAlchemy(app)

# Definición del modelo (la estructura de tu tabla)
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    contenido = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.now)
    publicado = db.Column(db.Boolean, default=True) # Nuevo campo

# Crear la base de datos físicamente
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    posts_publicos = Post.query.filter_by(publicado=True).order_by(Post.fecha.desc()).all()
    return render_template('index.html', mis_posts=posts_publicos)

# VISTA ADMIN: Ves todo y tienes los botones de control
@app.route('/admin')
@login_required
def admin_dashboard():
    todos_los_posts = Post.query.order_by(Post.fecha.desc()).all()
    return render_template('admin.html', mis_posts=todos_los_posts)

@app.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_post():
    if request.method == 'POST':
        # Creamos el objeto con los datos del formulario
        nuevo = Post(
            titulo=request.form.get('titulo'),
            contenido=request.form.get('contenido')
        )
        # Guardamos en la base de datos
        db.session.add(nuevo)
        db.session.commit()
        return redirect(url_for('home'))
    
    return render_template('nuevo_post.html')

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    post = Post.query.get_or_404(id)
    
    if request.method == 'POST':
        post.titulo = request.form.get('titulo')
        post.contenido = request.form.get('contenido')
        # Si el checkbox está marcado, se publica
        post.publicado = True if request.form.get('publicado') else False
        
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    
    return render_template('editar_post.html', post=post)

@app.route('/eliminar/<int:id>')
@login_required
def eliminar(id):
    post_a_eliminar = Post.query.get_or_404(id) # Busca el post o lanza un error 404
    try:
        db.session.delete(post_a_eliminar)
        db.session.commit()
        return redirect(url_for('home'))
    except:
        return "Hubo un error al intentar eliminar el post."
    
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        # Aquí defines tu contraseña maestra
        if password == 'admin1234': 
            user = Usuario(1)
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        else:
            return "Contraseña incorrecta"
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)