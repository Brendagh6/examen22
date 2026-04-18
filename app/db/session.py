from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

connect_args: dict = {}
if settings.db_sslmode:
    connect_args["sslmode"] = settings.db_sslmode
if settings.db_sslrootcert:
    connect_args["sslrootcert"] = settings.db_sslrootcert

kwargs = {"pool_pre_ping": True}
if connect_args:
    kwargs["connect_args"] = connect_args

engine = create_engine(settings.database_url, **kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

