from peewee import *
import config

database_proxy = Proxy()
db = PostgresqlDatabase(config.DB_NAME, user=config.DB_USER, password=config.DB_PASSWORD, host=config.DB_HOST)


class Instrument(Model):
    id = AutoField()

    ticker = CharField(unique=True, index=True)
    figi = CharField()
    name = CharField(null=True)
    type = CharField()  # 'share', 'future'...

    tracked_from = DateTimeField(help_text='С какой даты искать данные')

    class Meta:
        database = db
        table_name = 'instruments'

def initialize():
    db.connect(reuse_if_open=True)
    db.create_tables([Instrument])

if __name__ == '__main__':
    initialize()

