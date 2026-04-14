import logging

TOKEN = "t.YV3h015od611yML7huD5njAEkuutObOZafdVUYvb-u11Sk3SbRRHryHdw6dS_0kQOo4nwYDz1lNoIrjxNHfZzg"
DB_NAME = "my_invest_db"
DB_USER = "postgres"
DB_PASSWORD = "admin"
DB_HOST = "192.168.11.87"
APP_TIMEZONE = "Europe/Moscow"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)

logger = logging.getLogger("candle-stack-log")
