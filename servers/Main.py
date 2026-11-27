def a():
    print("hello")
    print("dsad")
    yield 1
    print("yesss")
    yield 2

#gen = a()
#print(next(gen))
#print(next(gen))



import socket


hostname = socket.gethostname()
#print(hostname)

#print("a,b,c,".strip(","))

import re

print(re.match(r"Content-Type:.+", "Content-Type:sdf").group(0))

