"""Member 3: MySQL connection settings. Override any value with an environment variable."""
import os

import pymysql

DB_NAME = os.getenv("DB_NAME", "ShopSphere_Ecommerce_DB")
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "shopsphere"),          # local demo account, see sql/00_create_user.sql
    "password": os.getenv("DB_PASSWORD", "shopsphere"),
    "charset": "utf8mb4",
}


def connect(database=DB_NAME):
    """Open a connection. Pass database=None before the database exists."""
    return pymysql.connect(database=database, autocommit=False, **DB_CONFIG)
