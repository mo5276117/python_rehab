from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー： 環境変数 GEMINI_API_KEYが設定されていません")
    exit(1)

client = genai.Client(api_key=api_key)

print("質問応答モード(終了するには'exit'と入力)")

while True:
    question = input("\n質問を入力してください： ")
    if question.lower() in ["exit", "終了", "quit"]:
        print("終了します")
        break
    if not question.strip():
        print("質問が空です")
        continue

    try:
        response = client.models.generate_content(
                model="gemini-3.5-flash-lite",                                
                #contents=f"以下の質問に簡潔に答えてください:\n{question}"
                contents=[
                    {"role": "user", "parts": [{"text": "あなたは親切で簡潔なアシスタントです。回答は日本語で、3~5文以内にまとめてください。"}]},
                    {"role": "user", "parts": [{"text": question}]}
                ]                                    
        )

        print("\n回答:")
        print(response.text)
    except Exception as e:
        print(f"エラーが発生しました: {e}")
