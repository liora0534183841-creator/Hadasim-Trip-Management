import os
from flask import Flask
from models import db
from routes import api_blueprint

app = Flask(__name__)

# Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'trip.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
app.register_blueprint(api_blueprint)

# DB Initialization
with app.app_context():
    try:
        db.create_all()
    except Exception as e:
        print(f"Database error: {e}")

if __name__ == '__main__':
    app.run(debug=True)