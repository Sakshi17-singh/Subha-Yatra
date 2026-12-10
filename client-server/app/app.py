
"""
Flask application factory.
"""

import os
from urllib.parse import unquote

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv


# Load environment variables from client-server/.env
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

load_dotenv(os.path.join(BASE_DIR, ".env"))


def create_app():
    app = Flask(__name__, instance_relative_config=False)

    # --------------------------------------------------
    # DATABASE CONFIGURATION
    # --------------------------------------------------

    db_path = os.path.join(BASE_DIR, "tourism.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"sqlite:///{db_path.replace(os.sep, '/')}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # --------------------------------------------------
    # CORS CONFIGURATION
    # --------------------------------------------------

    default_origins = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "https://roamiowanderly.vercel.app",
        "https://subha-yatra-7kvo7j1j2-sakshi-1066.vercel.app",
        "https://subha-yatra.vercel.app",
    ]

    extra_origins = [
        origin.strip()
        for origin in os.environ.get("CORS_ORIGINS", "").split(",")
        if origin.strip()
    ]

    CORS(
        app,
        origins=default_origins + extra_origins,
        supports_credentials=True
    )

    # --------------------------------------------------
    # DATABASE INITIALIZATION
    # --------------------------------------------------

    from .database import init_db

    init_db(app)

    # --------------------------------------------------
    # IMPORT BLUEPRINTS
    # --------------------------------------------------

    from .routes.users import users_bp
    from .routes.places import places_bp
    from .routes.hotels import hotels_bp
    from .routes.restaurants import restaurants_bp
    from .routes.reviews import reviews_bp
    from .routes.wishlist import wishlist_bp
    from .routes.search import search_bp
    from .routes.recommendations import recommendations_bp
    from .routes.admin import admin_bp
    from .routes.chat_routes import chat_bp
    from .routes.contact import contact_bp
    from .routes.itinerary import itinerary_bp

    # --------------------------------------------------
    # REGISTER BLUEPRINTS
    # --------------------------------------------------

    app.register_blueprint(users_bp, url_prefix="/api")
    app.register_blueprint(places_bp, url_prefix="/api")
    app.register_blueprint(hotels_bp, url_prefix="/api")
    app.register_blueprint(restaurants_bp, url_prefix="/api")
    app.register_blueprint(reviews_bp, url_prefix="/api")
    app.register_blueprint(wishlist_bp, url_prefix="/api")
    app.register_blueprint(search_bp, url_prefix="/api")
    app.register_blueprint(recommendations_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(contact_bp, url_prefix="/api")
    app.register_blueprint(itinerary_bp, url_prefix="/api")

    # --------------------------------------------------
    # HOME ROUTE
    # --------------------------------------------------

    @app.route("/")
    def index():
        return jsonify({
            "message": "Tourism API is running."
        })

    # --------------------------------------------------
    # DATASET IMAGE CONFIGURATION
    # --------------------------------------------------

    datasets_path = os.path.join(BASE_DIR, "datasets")

    # Destination images
    @app.route("/api/images/destinations/<path:filename>")
    def serve_destination_image(filename):
        filename = unquote(filename)

        folder = os.path.join(
            datasets_path,
            "destination_images"
        )

        return send_from_directory(folder, filename)

    # Hotel images
    @app.route("/api/images/hotels/<path:filename>")
    def serve_hotel_image(filename):
        filename = unquote(filename)

        folder = os.path.join(
            datasets_path,
            "hotel_images"
        )

        return send_from_directory(folder, filename)

    # Restaurant images
    @app.route("/api/images/restaurants/<path:filename>")
    def serve_restaurant_image(filename):
        filename = unquote(filename)

        folder = os.path.join(
            datasets_path,
            "restaurant_images"
        )

        return send_from_directory(folder, filename)

    return app


# --------------------------------------------------
# LOCAL DEVELOPMENT
# --------------------------------------------------

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
