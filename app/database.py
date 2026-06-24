from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import urlparse
import pymysql
from app.config import settings

db_url = settings.DATABASE_URL

def create_database_if_not_exists():
    try:
        # Extract connection details from DATABASE_URL
        # Example format: mysql+pymysql://user:pass@host:port/dbname
        parsed = urlparse(db_url)
        
        # Split username and password from netloc
        netloc = parsed.netloc
        if "@" in netloc:
            auth, host_port = netloc.split("@", 1)
        else:
            auth, host_port = "", netloc

        if ":" in auth:
            user, password = auth.split(":", 1)
        else:
            user = auth or "root"
            password = ""

        # Split host and port
        if ":" in host_port:
            host, port_str = host_port.split(":", 1)
            port = int(port_str)
        else:
            host = host_port or "localhost"
            port = 3306

        db_name = parsed.path.lstrip("/")

        # Connect directly to MySQL (without specifying the DB name)
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        try:
            with conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            conn.commit()
            print(f"Database `{db_name}` verified/created successfully.")
        finally:
            conn.close()
    except Exception as e:
        print(f"Warning: Automatic database creation check failed: {e}")

# Run database verification
create_database_if_not_exists()

# Initialize engine and session maker
engine = create_engine(
    db_url,
    pool_pre_ping=True,
    pool_recycle=3600
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency to get db session in FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
