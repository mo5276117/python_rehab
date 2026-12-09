from google import genai
import os
from dotenv import load_dotenv
import json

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
        prompt = f"""あなたは親切で簡潔なアシスタントです。
以下のJSON形式で必ず回答してください。他の文章は含めないでください。

{{
  "answer": "質問への回答(3~5文以内)",
  "confidence": "高 / 中 / 低 のいずれか"
}}

質問:{question}"""

        response = client.models.generate_content(
                model="gemini-3.5-flash-lite",                                
                contents=prompt
        )

        clean_text = response.text.strip().replace("　", " ")
        data = json.loads(clean_text)

        print("\n回答:", data.get("answer"))
        print("確信度:", data.get("confidence"))
        #print(response.text)
        
    except json.JSONDecodeError:
        print("エラー: JSONの解析に失敗しました")
        print("生の応答：", response.text)

    except Exception as e:
        print(f"エラーが発生しました: {e}")
