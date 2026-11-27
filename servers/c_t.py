import socket
import time
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(('127.0.0.1', 5870))
print(s.recv(1024).decode())
time.sleep(1)
s.send('Hello World'.encode('utf-8'))