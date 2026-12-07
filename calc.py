# calc.py
a = int(input("1つ目の数字： "))
b = int(input("2つ目の数字： "))
print(f"{a} + {b} = {a + b}")
print(f"{a} - {b} = {a - b}")
print(f"{a} × {b} = {a * b}")
if b != 0:
    print(f"{a} ÷ {b} = {a / b}")
else:
    print("0で割る事はできません")
