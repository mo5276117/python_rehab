
from google import genai
import os
from dotenv import load_dotenv
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー: APIキーがありません")
    exit(1)

client = genai.Client(api_key=api_key)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# ChromaDBの準備
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="my_docs")

def split_text(text, chunk_size=500):
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i+chunk_size])
    return chunks

def read_file(file_path):
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    else:
        return file_path.read_text(encoding="utf-8")


folder =input("要約したいフォルダのパスを入力(空欄なら現在のフォルダ): ").strip()
if not folder:
        folder = "."

#txt_files = list(Path(folder).glob("*.txt"))
#以下へ変更
txt_files = list(Path(folder).glob("*.txt")) + list(Path(folder).glob("*.pdf"))
documents = []
ids = []
doc_id = 0

for file_path in txt_files:
    #text = txt_file.read_text(encoding="utf-8")
    text = read_file(file_path) #ここを read_fileに変更
    if text.strip():
        chunks = split_text(text)
        for chunk in chunks:
            documents.append(chunk)
            ids.append(f"doc_{doc_id}")
            doc_id += 1


if documents:
    embeddings = embedder.encode(documents).tolist()
    collection.add(documents=documents, embeddings=embeddings, ids=ids)
    print(f"{len(documents)} 個の文書を登録しました")
else:
    print("テキストファイルが見つかりません")
    exit(1)

history = []

# 質問ループ
print("質問を入力してください(exitで終了)")
while True :
    question = input("\n質問: ")
    if question.lower() in ["exit", "終了"]:
        break
    if not question.strip():
        continue

    # 関連する文書を検索
    q_embedding = embedder.encode([question]).tolist()
    results = collection.query(query_embeddings=q_embedding, n_results=2)
    context = "\n\n".join(results["documents"][0])

    # 参考情報を表示
    print("\n--- 参考にした情報 ---")
    for i, doc in enumerate(results["documents"][0]):
        print(f"[{i+1}] {doc[:200]}...")
    print("---")

    #履歴を含めたプロンプト
    history_text = "\n".join(history[-4:]) # 直近2往復分   
    # Geminiで回答
    prompt = f"""以下の情報とこれまでの会話を参考にして、質問に答えてください。

参考情報：
{context}

これまでの会話：
{history_text}

質問:{question}"""

    try:
        response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
        )
        #print("\n--- 参考にした情報 ---")
        #for i, doc in enumerate(results["documents"][0]):
        #    print(f"[{i+1}] {doc[:200]}...")  # 最初の200文字だけ表示
        #print("---")
        answer = response.text
        print("\n回答:", answer)

        # 履歴に追加
        history.append(f"質問: {question}")
        history.append(f"回答: {answer}")

    except Exception as e:
        print("エラー:", e)
