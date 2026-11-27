#import pickle
import threading
from socket import AF_INET, socket, SOCK_STREAM, gethostname
from threading import Lock
from threading import Thread
import os
import re
from modules import TFA
import time
from classes.chat_db_class import ChatDB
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
PORT = 5870
ADDR = (HOST, PORT)
MAX_CONNECTIONS = 10
BUFSIZ = 20480000
lock = Lock()


# GLOBAL VARIABLES
persons = []
SERVER = socket(AF_INET, SOCK_STREAM)
SERVER.bind(ADDR) # set up server


# TLS context of the server and certificate
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(certfile="server.crt", keyfile="server.key")

def tls_wrap(context, client_socket):
    secure_client_socket = context.wrap_socket(client_socket, server_side=True)
    return secure_client_socket

def analyze_msg(lines):
    boundary = ""
    for i, line in lines:
        if "boundary=" in line:
            boundary = line.split("boundary=")[1].strip()
    if boundary == "":
        print("no boundary")
    else:
        boundaries_index = []
        parts = []
        part = []
        for index, line in enumerate(lines):
            if boundary in line:
                parts.append(part)
                part = []
                boundaries_index.append(index)
            part.append(line)
        return parts
    return lines
        


def send_msg():
    pass

def new_msg_handler(client):
    mail_from = ""
    rcpt_to = ""
    text = []
    client.sendall(f"235 2.7.0 Authentication successful".encode())
    while True:
        res = client.recv(BUFSIZ).decode()
        if "MAIL FROM:" in res:
            mail_from = res.split("<")[1].split(">")[0]
            if "SIZE=" in res:
                if res.split("SIZE=")[1] > BUFSIZ:
                    client.sendall(f"552 5.3.4 Message size exceeds fixed maximum message size".encode())
                    pass
            client.sendall("250 Ok".encode())
        if "RCPT TO:" in res:
            rcpt_to += res.split("<")[1].split(">")[0] + ","
            client.sendall("250 Ok".encode())
        if res == "DATA":
            client.sendall("354 End data with .".encode())
            lines = []
            line = ""
            while not line == ".":
                lines.append(line)
                line = client.recv(BUFSIZ).decode()
            #text = "\n".join(text)
            client.sendall("250 Ok".encode())
        if res == "QUIT":
            client.sendall("221 Bye".encode())
            client.close()
            break
    if text is str:
        msg = Message((datetime.datetime.now()).strftime("%Y %b %H:%M"), mail_from, text, rcpt_to)


def client_handler(person):
    """
    Thread to handle all messages from client
    :param person: Person
    :return: None
    """
    global users_db
    print("Client communication")
    try:
        tls_on = False
        hostname = gethostname()  # socket lib
        # print(hostname)
        client = person.client_socket
        client.sendall(f"220 {hostname} ESMTP".encode())
        while True:
            response = client.recv(BUFSIZ).decode()
            if response.split(" ")[0] == "EHLO":
                client.sendall(f"250-{hostname}".encode())
                if tls_on:
                    client.sendall(f"250-AUTH XOAUTH2".encode())
                client.sendall(f"250-size 20480000".encode())  # 20mb
                client.sendall(f"250-8BITMIME".encode()) #allows to senf utf-8 chars without encoding(to base64)
                client.sendall(f"250 STARTTLS".encode())
            elif response == "STARTTLS":
                client.sendall(f"220 2.0.0 Ready to start TLS".encode())
                client = tls_wrap(context, client)
                tls_on = True
            elif tls_on and "AUTH XOAUTH2" in response:
                token = response.split(" ")[2]
                check = users_db.check_token(token)
                if check:
                    #client.sendall(f"235 2.7.0 Authentication successful".encode())
                    break
                else:
                    client.sendall(f"535 5.7.8 Authentication failed".encode())
        new_msg_handler(client)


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
            try: #no encryption
                p = Person(address, client_socket)
                threading.Thread(target=client_handler, args=(p,)).start()
            except Exception as e:
                print(e)


if __name__ == "__main__":
    global chat_db
    chat_db = ChatDB()
    global users_db
    users_db = UsersDB()
    #users_db.insert_new_user("a@mb.com", "123", "idobaruchfamily@gmail.com")
    #wait_for_connection()
    SERVER.listen(MAX_CONNECTIONS) # open server to listen for connections
    print("[STARTED] waiting for connections...")
    ACCEPT_THREAD = Thread(target=wait_for_connection)
    ACCEPT_THREAD.start()
    ACCEPT_THREAD.join()
    SERVER.close()




