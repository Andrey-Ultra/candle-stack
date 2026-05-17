import adapter


if __name__ == '__main__':
    cur = adapter.DatabaseAdapter(instrument_id=1)

    a = cur.get()
    while a is not None:
        print(a)
        a = cur.get()