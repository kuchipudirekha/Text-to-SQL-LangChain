import sqlite3

# conn = sqlite3.connect("student.db")
# conn.execute("DROP TABLE IF EXISTS STUDENT")
# conn.execute("CREATE TABLE STUDENT(NAME TEXT, CLASS TEXT, SECTION TEXT, MARKS INT)")
# conn.executemany("INSERT INTO STUDENT VALUES (?,?,?,?)", [
#     ("Rekha", "Data Science", "A", 90), ("Keerthy", "Data analytics", "A", 100),
#     ("Pardhu", "Cloud", "B", 40), ("Satya", "devops", "B", 50),
#     ("Subbu", "Data Science", "A", 50)])
# conn.commit()
# conn.close()

conn = sqlite3.connect("users.db")
conn.execute("DROP TABLE IF EXISTS users")
conn.execute("CREATE TABLE users(id INTEGER, name TEXT, age INT, city TEXT)")
conn.executemany("INSERT INTO users VALUES (?,?,?,?)", [
    (1, "Anu", 22, "Nellore"), (2, "Ravi", 28, "Hyderabad"),
    (3, "Meena", 31, "Chennai")])
conn.commit()
conn.close()