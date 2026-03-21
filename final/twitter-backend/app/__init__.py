import os
from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flasgger import Swagger
from config import config

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name=None):
    app = Flask(__name__)
    
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    migrate.init_app(app, db)
    
    app.config['SWAGGER'] = {
        'title': 'Twitter API',
        'uiversion': 3,
        'specs_route': '/docs/'
    }
    
    Swagger(app)
    
    @app.route('/static/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    
    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(
            os.path.join(app.root_path, 'static/icons'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon'
        )
    
    from app.api import users, tweets, media
    app.register_blueprint(users.bp)
    app.register_blueprint(tweets.bp)
    app.register_blueprint(media.bp)
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app

from app import models

