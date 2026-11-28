import pickle
import sqlite3
from threading import Lock
lock = Lock()
from .msg_class import Message
class MailsDB:
    """ DB class """
    def __init__(self):
        self.conn = sqlite3.connect('mails.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.cursor.execute(f"""CREATE TABLE IF NOT EXISTS table_names (
                            table_name TEXT
                            )""") #for existing tables
        self.conn.commit()

        self.counter = 1

    def insert_name(self, name):
        with self.conn:
            self.cursor.execute(
                f"INSERT INTO table_names VALUES(:table_name)",
                {'table_name': name})

    def check_exist(self, name):
        print("check", name)
        with self.conn:
            self.cursor.execute(f"SELECT table_name FROM table_names")
            fetched_data = self.cursor.fetchall()
            print(fetched_data)
            for table in fetched_data:
                print(table)
                table_name = table[0]
                print(table_name)
                if table_name == name:
                    return True
        return False




    def create_new_table(self, mail):
        """
        :param mail: the mail of the user's table
        :return: if table created successfully
        """
        table_name = mail.split('@')[0]
        print(table_name)
        if self.check_exist(table_name):
            print("Table already exists")
            return False
        with self.conn:
            self.cursor.execute(f"""CREATE TABLE IF NOT EXISTS {table_name} (
                                date TEXT,
                                from_mail TEXT,
                                msg_text TEXT,
                                encoding TEXT,
                                to_mail TEXT,
                                attachments TEXT,
                                )""") # each attachment is: {path,filename,category,type,encoding} each attachment is a new line
        self.insert_name(table_name)
        print("added ", table_name)
        return True


    def insert_msg(self, msg): #TODO: add an option for multiple recipients.
        # idea 1: saved message for each and new parameter of recipients
        # idea 2: when taking history(here) and when sending instantly(server) checking each msg and its recipients
        global counter

        for recipient in msg.to.split(","):
            print("recipient ", recipient)
            table_name = recipient.split('@')[0]
            print("123", table_name)
            if self.check_exist(table_name):
                print("table exists")
                if msg.get_attachments() is None:
                    attachments = ""
                else:
                    attachments = [] # each attachment is: {path,filename,category,type,encoding} each attachment is a new line
                    for attachment in msg.get_attachments(): #each parameter is a tuple - (data, file_name, category, file_type,encoding)
                        data, file_name, category, file_type, encoding = attachment
                        path = ""
                        with lock:
                            path = f"files\\filenum{counter}.{msg.file_type}"
                            counter += 1
                            try:
                                data = data.decode(encoding)
                            except Exception as e:
                                print(e)
                            try:
                                with open(path, "wb") as f:
                                    f.write(bytes.fromhex(data))
                            except Exception as e:
                                print(e)
                        attach = f"{path},{file_name},{category},{file_type},{encoding}"
                        attachments.append(attach)
                    attachments = "\n".join(attachments)

                with self.conn:
                    self.cursor.execute(
                    f"INSERT INTO {table_name} VALUES(:date,:from_mail,:msg_text, :encoding, :to_mail,:attachments)",
                        {'date': msg.get_date(), 'from_mail': msg.get_sender(), 'msg_text': msg.get_info(), 'encoding': msg.get_encoding(),
                         'to_mail': msg.get_to(), 'attachments': attachments})

    def get_messages(self, mail, mail_numbers):
        pass

    def get_history(self, to):
        print(to)
        msgs =[]
        table_name = to.split('@')[0]
        print(table_name)
        with self.conn:
            if not self.check_exist(table_name):
                print("Table doesn't exist")
                return msgs
            self.cursor.execute(f"SELECT * FROM {table_name}")
            fetched_data = self.cursor.fetchall()
            for date, name, msg_text, recipients, path, file_type, report in fetched_data:
                    m = Message(date, name, msg_text, recipients, None, file_type)
                    if not(path == ''):
                        with open(path, "rb") as f:
                            m.attachments = f.read().hex()
                    m.scan_report = report
                    msgs.append(m)
        return msgs


