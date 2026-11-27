import sqlite3
import hashlib

import secrets #draws random num of bytes

from datetime import datetime



#password is saved as it's hash in SHA256
class UsersDB:
    """ DB class """
    def __init__(self):
        self.conn = sqlite3.connect('users.db', check_same_thread=False)
        self.cursor = self.conn.cursor()

        self.cursor.execute("""CREATE TABLE IF NOT EXISTS users_info (
            mail TEXT,
            hashed_pass TEXT,
            auth_mail TEXT,
            salt TEXT
            )""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS tokens (
            mail TEXT,
            hashed_token TEXT,
            expire TEXT
            )""")#date: 'YEAR MONTH DAY HOUR MINUTE'



        self.conn.commit()

    def insert_new_user(self, mail, password, auth_mail):
        salt = secrets.token_bytes(16).hex()
        combined_password = password + salt
        hashed_pass = hashlib.sha256(combined_password.encode()).hexdigest()
        self.cursor.execute("SELECT * FROM users_info where mail = :mail", {'mail': mail})
        fetched_data = self.cursor.fetchall()
        if not(fetched_data == []):
            return False # mail already exists
        with self.conn:
            self.cursor.execute("INSERT INTO users_info VALUES(:mail,:hashed_pass,:auth_mail, :salt)",
                      {'mail': mail, 'hashed_pass': hashed_pass, 'auth_mail': auth_mail, 'salt': salt})
            return True

    def user_check(self, mail, password):
        with self.conn:
            self.cursor.execute("SELECT * FROM users_info where mail = :mail", {'mail': mail})
            fetched_data = self.cursor.fetchall()
            print(fetched_data)
            if not fetched_data:
                return False, 'DO NOT EXIST'

            mail, db_pass, auth_mail, salt = fetched_data[0] #checks password
            combined_password = password + salt
            hashed_pass = hashlib.sha256(combined_password.encode()).hexdigest()
            if hashed_pass == db_pass:
                return True, auth_mail
            else:
                return False, ''



    def insert_new_token(self, mail, token, expire):
        hashed_token = hashlib.sha256(token.encode()).hexdigest()
        self.cursor.execute("SELECT * FROM tokens where mail = :mail", {'mail': mail})
        fetched_data = self.cursor.fetchall()
        if not(fetched_data == []):
            return False # mail already exists
        with self.conn:
            self.cursor.execute("INSERT INTO users_info VALUES(:mail,:hashed_token,:auth_mail)",
                      {'mail': mail, 'hashed_token': hashed_token, 'expire': expire})
            return True

    def token_check(self, mail, token):
        hashed_token = hashlib.sha256(token.encode()).hexdigest()
        with self.conn:
            self.cursor.execute("SELECT * FROM users_info where mail = :mail", {'mail': mail})
            fetched_data = self.cursor.fetchall()
            print(fetched_data)
            if fetched_data == []:
                return False, 'DO NOT EXIST'
            for mail, db_token, expire in fetched_data: #checks password
                expires = expire.split(' ')
                now = datetime.now()
                current_time = [str(now.year), str(now.month), str(now.day), str(now.hour), str(now.minute)]
                if hashed_token == db_token:
                    for i in range(len(expires)):
                        if current_time[i] > expires[i]:
                            return False
                        return True
                else:
                    return False


#c = UsersDB()
#c.insert_new_user('aaa', '1234')
#c.insert_new_user('aaa', 'dfsg')