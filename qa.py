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

history = []

while True:
    question = input("\n質問を入力してください： ")
    if question.lower() in ["exit", "終了", "quit"]:
        print("終了します")
        break
    if not question.strip():
        print("質問が空です")
        continue

    try:
        # 履歴を含めたプロンプトを作る
        history_text = "\n".join(history[-4:]) # 直近2往復分だけ使う
        prompt = f"""あなたは親切で簡潔なアシスタントです。
以下のJSON形式で必ず回答してください。他の文章は含めないでください。

{{
  "answer": "質問への回答(3~5文以内)",
  "confidence": "高 / 中 / 低 のいずれか"
}}

これまでの会話：
{history_text}

新しい質問:{question}"""

        response = client.models.generate_content(
                model="gemini-3.5-flash-lite",                                
                contents=prompt
        )

        clean_text = response.text.strip().replace("　", " ")
        data = json.loads(clean_text)

        answer = data.get("answer", "")
        print("\n回答:", answer)
        print("確信度:", data.get("confidence"))
        
        # 履歴に追加
        history.append(f"質問: {question}")
        history.append(f"回答: {answer}")

    except json.JSONDecodeError:
        print("エラー: JSONの解析に失敗しました")
        print("生の応答：", response.text)

    except Exception as e:
        print(f"エラーが発生しました: {e}")
