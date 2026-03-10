import pymysql


def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="u212337367_myvault",
        cursorclass=pymysql.cursors.DictCursor
    )