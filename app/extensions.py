from flask_jwt_extended import JWTManager
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker

jwt = JWTManager()


class Base(DeclarativeBase):
    pass


class DatabaseManager:
    """Lightweight SQLAlchemy 2.x session manager compatible with MySQL and SQLite."""

    def __init__(self):
        self.engine = None
        self.session_factory = None
        self.Session = None

    def init_app(self, app):
        uri = app.config["SQLALCHEMY_DATABASE_URI"]
        connect_args = {"check_same_thread": False} if uri.startswith("sqlite") else {}
        self.engine = create_engine(uri, pool_pre_ping=True, connect_args=connect_args)
        self.session_factory = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.Session = scoped_session(self.session_factory)

        @app.teardown_appcontext
        def remove_session(exception=None):
            if self.Session is not None:
                self.Session.remove()

    @property
    def session(self):
        return self.Session()

    def create_all(self):
        Base.metadata.create_all(bind=self.engine)


db = DatabaseManager()
