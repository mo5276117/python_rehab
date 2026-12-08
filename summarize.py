from google import genai
import json
import os
from dotenv import load_dotenv


##　APIキー、GitHubに上げてしまわないよう要注意
#client = genai.Client(api_key="ここにAPIキーを入力、現在削除中")

# .envファイルを読み込む
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー： 環境変数 GEMINI_API_KEY が設定されていません")
    exit(1)

client = genai.Client(api_key=api_key)

text = input("要約したい文章を入力してください：\n")
if not text.strip():
    print("エラー： 文章が入力されていません")
    exit(1)


prompt = f"""
以下の文章を要約し、必ず以下のJSON形式で出力してください。
他の文章は一切含めないでください。

{{
"summary": "3行以内の要約",
"keywords": ["キーワード1", "キーワード2", "キーワード3"]
}}

文章:
{text}
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",    
    contents=prompt
)


#　JSONとして解析してみる
try:

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite", 
        contents=prompt
    )

    # 余分な文字を除去してから解析
    clean_text = response.text.strip()
    # 全角スペースなどを半角に置き換え
    clean_text = clean_text.replace("　", " ")
    date = json.loads(response.text)

    print("\n--- 解析結果 ---")
    print("要約：", date.get("summary"))
    print("キーワード:", date.get("keywords"))

except json.JSONDecodeError:
    print("エラー: JSONの解析に失敗しました", e)
    print("生の応答:", response.text)
except Exception as e:
    print(f"エラーが発生しました: {e}")
