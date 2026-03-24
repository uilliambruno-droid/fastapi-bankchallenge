from urllib.parse import urlparse

import databases
import sqlalchemy as sa

from src.config import settings

DATABASE_URL = settings.database_url
SYNC_DATABASE_URL = DATABASE_URL.replace("+aiosqlite", "")

parsed_url = urlparse(SYNC_DATABASE_URL)
connect_args = {"check_same_thread": False} if parsed_url.scheme.startswith("sqlite") else {}

database = databases.Database(DATABASE_URL)
metadata = sa.MetaData()
engine = sa.create_engine(SYNC_DATABASE_URL, connect_args=connect_args)
