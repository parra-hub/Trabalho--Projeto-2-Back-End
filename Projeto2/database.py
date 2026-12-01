import os

import mysql.connector
from flask import g


def get_connection():
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database='streaming_novo',
        )
    return g.db


def close_connection(error=None):
    if 'db' in g:
        g.db.close()
