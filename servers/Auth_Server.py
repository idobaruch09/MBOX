#import pickle
import threading
from socket import AF_INET, socket, SOCK_STREAM
from threading import Lock
from threading import Thread

import re
from modules import TFA
import time
from classes.mails_db_class import MailsDB
from classes.person import Person
from classes.msg_class import Message
from classes.users_db_class import UsersDB
import ssl
from modules import Antivirus
import json
import secrets
import datetime


#Token-Based Authentication


# GLOBAL CONSTANTS
HOST = '127.0.0.1'
PORT = 5500
ADDR = (HOST, PORT)
MAX_CONNECTIONS = 10
BUFSIZ = 1024
lock = Lock()


# GLOBAL VARIABLES
persons = []
SERVER = socket(AF_INET, SOCK_STREAM)
SERVER.bind(ADDR) # set up server


#TLS context of the server and certificate
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(certfile="server.crt", keyfile="server.key")

def create_token(mail):
    token = secrets.token_bytes(16).hex()
    global users_db
    now = datetime.datetime.now()
    expires = [str(now.year), str(now.month), str(now.day), str(now.hour + 1), str(now.minute)] #token expires in 1 hour
    users_db.insert_new_token(mail, token, expires)
    return token

def login(mail, password, sock):
    global users_db

    lock.acquire()
    checked, auth = users_db.user_check(mail, password)
    lock.release()
    if checked:
        confirmed = TFA_confirmation(auth, sock)
        if confirmed:
            token = create_token(mail)
            #sock.send(pickle.dumps(json.dumps({"status": "CORRECT", "token": token})))
            sock.send(json.dumps({"status": "CORRECT", "token": token}).encode())

    sock.send(json.dumps({"status": "INCORRECT"}).encode())


def TFA_confirmation(auth, sock):
    sent, code = TFA.send_TFA(auth)  # send 2fa mail here(so the client wouldn't be able to change)
    while True:
        if sent:
            #s_response = pickle.dumps(json.dumps({"status": "TFA_sent", "auth_mail": auth}))
            s_response = json.dumps({"status": "TFA_sent", "auth_mail": auth}).encode()
            sock.send(s_response)
            c_response = sock.recv(BUFSIZ)
            #c_response = json.loads(pickle.loads(c_response))  # {"code" : CODE}
            c_response = json.loads((c_response).decode())  # {"code" : CODE}
            if c_response["code"] == code:
                return True
            sent, code = TFA.send_TFA(auth)  # send 2fa mail again
            #sock.send(pickle.dumps(json.dumps({"status": "WRONG", "new_sent": True})))
            sock.send(json.dumps({"status": "WRONG", "new_sent": True}).encode())


def sign_up(mail, password, auth_mail, sock):
    global users_db
    if check_mail_pattern(mail):
        lock.acquire()
        users_db.insert_new_user(mail, password, auth_mail)
        chat_db.create_new_table(mail)
        lock.release()
        #s_response = pickle.dumps(json.dumps({"status": "CREATED"}))
        s_response = json.dumps({"status": "CREATED"}).encode()
        sock.send(s_response)
    else:
        #s_response = pickle.dumps(json.dumps({"status": "INVALID"}))
        s_response = json.dumps({"status": "INVALID"}).encode()
        sock.send(s_response)

def check_mail_pattern(mail):
    global users_db
    pattern = r'([a-z]|[A-Z]|[0-9])+@mb.com'  # required pattern
    result = re.match(pattern, mail)
    lock.acquire()
    checked, auth = users_db.user_check(mail, '')
    lock.release()
    if result and not checked and auth == 'DO NOT EXIST':
        return True
    else:
        return False


def client_handler(person):
    """
    Thread to handle all messages from client
    :param person: Person
    :return: None
    """
    print("Client communication")
    global chat_db
    global users_db

    client = person.client_socket
    try:
        #client.sendall(pickle.dumps('REQUEST'))  # waiting to know if the client wants to create a new user or log-in
        #request = pickle.loads(client.recv(BUFSIZ))
        client.send(json.dumps({"status": "WAITING"}).encode())

        request = client.recv(BUFSIZ).decode()
        user_req = json.loads(request)  #{"action": "login", "mail": "a@mb.com", "pass": "****"}
                                        #{"action": "signup", "mail": "a@mb.com", "pass": "****", "auth_mail": "a@gmail.com"}

        if user_req["action"] == "login":
            login(user_req["mail"], user_req["pass"], client)
        if user_req["action"] == "signup":
            sign_up(user_req["mail"], user_req["pass"], user_req["auth_mail"], client)


        try:   #at the end
            client.close()
            return
        except Exception as e:
            print(e)
    except Exception as e:
        print("[EXCEPTION]", e)



def wait_for_connection():
    """
    Wait for connection from new clients, start new thread once connected
    :param SERVER:
    :return: None
    """

    while True:
        client_socket = None
        address = None
        try:
            client_socket, address = SERVER.accept()
            print("[CONNECTED]", address)
        except:
            pass
        if client_socket:
            print("[CONNECTED]")
            try:
                secure_client_socket = context.wrap_socket(client_socket, server_side=True)
                p = Person(address, secure_client_socket)
                threading.Thread(target=client_handler, args=(p,)).start()
            except Exception as e:
                print(e)


if __name__ == "__main__":
    global chat_db
    chat_db = MailsDB()
    global users_db
    users_db = UsersDB()
    users_db.insert_new_user("a@mb.com", "123", "idobaruchfamily@gmail.com")
    #wait_for_connection()
    SERVER.listen(MAX_CONNECTIONS) # open server to listen for connections
    print("[STARTED] waiting for connections...")
    ACCEPT_THREAD = Thread(target=wait_for_connection)
    ACCEPT_THREAD.start()
    ACCEPT_THREAD.join()
    SERVER.close()



