import logging

TOKEN = "token"
DB_NAME = "my_invest_db"
DB_USER = "postgres"
DB_PASSWORD = "admin"
DB_HOST = "192.168.11.87"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)