from google import genai
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー: APIキーがありません")
    exit(1)

client = genai.Client(api_key=api_key)

folder =input("要約したいフォルダのパスを入力(空欄なら現在のフォルダ): ").strip()
if not folder:
    folder = "."

txt_files = list(Path(folder).glob("*.txt"))
if not txt_files:
    print("テキストファイルが見つかりません")
    exit(1)

print(f"{len(txt_files)} 個のファイルを処理します")

for txt_file in txt_files:
    print(f"\n処理中: {txt_file.name}")
    try:
        text = txt_file.read_text(encoding="utf-8")
        if not text.strip():
            print(" → 空のファイルのためスキップ")
            continue

        response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"以下の文章を2～3行で要約してください: \n\n{text}"
        )

        summary_file = txt_file.with_name(txt_file.stem + "_summary.txt")
        summary_file.write_text(response.text, encoding="utf-8")
        print(f"  → 保存: {summary_file.name}")

    except Exception as e:
        print(f"  → エラー: {e}")

print("\n完了")



