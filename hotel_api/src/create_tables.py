from run import app
from db import db  # asegurate que esto importa tus modelos

with app.app_context():
    db.create_all()
    print("Tablas creadas en la base de datos.")
