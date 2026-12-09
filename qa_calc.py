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

def calculate(expression):
    try:
        # 安全のため、簡単な計算のみ許可
        allowed = set("0123456789+-*/().")
        if not all(c in allowed for c in expression):
            return "許可されていない文字が含まれています"
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"計算エラー: {e}"

print("計算もできる質問応答(終了するには'exit'と入力)")
#正確にはユーザー入力に制限を設けた処理

while True:
    question = input("\n入力： ")
    if question.lower() in ["exit", "終了"]:
        print("終了します")
        break
    if not question.strip():
        continue

    # 計算のような入力なら直接計算
    #if any(op in question for op in "+-*/"):
    #    result = calculate(question)
    #    print("計算結果：", result)
    #    continue


    try:
        # まずモデルに「計算が必要か」を判断させる
        judge_prompt = F"""
以下の質問に対して計算が必要かどうかを判断してください。
必ず以下のJSON形式で答えてください。

{{
  "needs_calculation": true または false,
  "expression": "計算が必要な場合の式(不要なら空文字列)"
}}

または

{{
  "needs_calculation": false,
  "expression": ""
}}

質問：{question}
"""
        judge_response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=judge_prompt
        )

        
        raw =judge_response.text.strip().replace("　", " ")
        # JSON部分だけを抽出する試み
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            raw = raw[start:end]
            
        judge_data = json.loads(raw)

        if judge_data.get("needs_calculation") and judge_data.get("expression"):
            result = calculate(judge_data["expression"])
            print("計算結果：", result)
        else:
            # 通常の回答        
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",                                
                contents=f"簡潔に答えてください：{question}"
            )
            print("回答：", response.text)

    except json.JSONDecodeError:
        print("判断用JSONの解析に失敗しました。通常回答に切り替えます。")
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"簡潔に答えてください：{question}"
        )
        print("回答：", response.text)
    except Exception as e:
        print(f"エラーが発生しました: {e}")
