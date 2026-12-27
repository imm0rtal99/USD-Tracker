import sqlite3
def create_connection():
    connection=sqlite3.connect("data/usd_tracker.db")
    return connection
def create_table(connection):
    cursor=connection.cursor()
    cursor.execute("""
    create table if not exists usd_rates(
        date text primary key,
        nominal integer,
        rate real
    )
    """)
    connection.commit()
    cursor.close()
def save_usd_data(connection,usd_data):
    cursor=connection.cursor()
    cursor.execute("""
    insert or replace into usd_rates(date,nominal,rate)
    values(?,?,?)
    """,(
        usd_data["date"],
        usd_data["nominal"],
        usd_data["rate"]
    ))
    connection.commit()
    cursor.close()
def save_usd_history(connection,history):
    cursor=connection.cursor()
    for record in history:
        cursor.execute("""
            insert or replace into usd_rates(date,nominal,rate)
            values(?,?,?)
            """,(
                record["date"],
                record["nominal"],
                record["rate"]
            ))
    connection.commit()
    cursor.close()
def get_last_date(connection):
    cursor=connection.cursor()
    cursor.execute("""
        select max(date)
        from usd_rates
    """)
    result=cursor.fetchone()
    cursor.close()
    return result[0]
def read_usd_history(connection):
    cursor=connection.cursor()
    cursor.execute("""
        select date,nominal,rate
        from usd_rates
        order by date
    """)
    records=cursor.fetchall()
    cursor.close()
    return records