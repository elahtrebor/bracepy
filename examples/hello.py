#!/usr/bin/env python3

debug = 1

def hello():
    print("hello world!")

def hello_times(n):
    for i in range(n):
        print("hello", i)

def hello2():
    if debug:
        print("hello") 
    else:
        print("alternate hello")

    list1 = [1,2,3,4,5]
    for i in list1:
        print(i)


if __name__ == "__main__":
    hello()
    hello2()
    hello_times(3)
