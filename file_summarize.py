from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー: APIキーがありません")
    exit(1)

client = genai.Client(api_key=api_key)

filename = input("要約したいテキストファイル名を入力: ")

try:
    with open(filename, "r", encoding="utf-8") as f:
        text = f.read()
except FileNotFoundError:
    print("ファイルが見つかりません")
    exit(1)

if not text.strip():
    print("ファイルが空です")
    exit(1)

response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"以下の文章を3行以内で要約してください:\n\n{text}"
)

print("\n--- 要約 ---")
print(response.text)

output_filename = filename.replace(".txt", "_summary.txt")
with open(output_filename, "w", encoding="utf-8") as f:
    f.write(response.text)

print(f"\n要約を {output_filename} に保存しました")
