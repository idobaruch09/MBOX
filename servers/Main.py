def a():
    print("hello")
    print("dsad")
    yield 1
    print("yesss")
    yield 2

gen = a()
print(next(gen))
print(next(gen))