import sqlite3

from modules.database import (
    initialize_database,
    DATABASE_PATH,
    get_all_surveys
)


try:

    print("\nINITIALIZING SURVEY DATABASE")

    initialize_database()

    print("Database initialized successfully.")

    print("\nDATABASE TABLES")

    with sqlite3.connect(DATABASE_PATH) as connection:

        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """).fetchall()

        for table in tables:
            print("-", table[0])

    print("\nDATABASE STATUS")

    surveys = get_all_surveys()

    print("Stored surveys:", len(surveys))

    print("\nDATABASE TEST PASSED")

except Exception as error:

    print("\nDATABASE TEST FAILED")
    print(error)