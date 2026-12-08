#　ファイルに書き込む
with open("memo.txt", "w", encoding="utf-8") as f:
    f.write("Pythonリハビリ中\n")
    f.write("今日はファイル操作を練習\n")

print("memo.txt に書き込みました")

# ファイルから読み込む
with open("memo.txt", "r", encoding="utf-8") as f:
    content = f.read()

print("読み込んだ内容：")
print(content)
