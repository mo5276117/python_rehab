
from google import genai
import os
from dotenv import load_dotenv
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import chromadb
from chromadb.config import Settings

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("エラー: APIキーがありません")
    exit(1)

os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN")

client = genai.Client(api_key=api_key)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

## ChromaDBの準備
# 永続化対応
chroma_client = chromadb.PersistentClient(path="./chroma_db")

#def split_text(text, chunk_size=500):
#    chunks = []
#    for i in range(0, len(text), chunk_size):
#        chunks.append(text[i:i+chunk_size])
#    return chunks

def split_text(text, chunk_size=500, overlap=100):
    """テキストをoverlap付きで分割する"""
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    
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

#chunk_size_input = input("チャンクサイズを入力(空白なら500):").strip()
#chunk_size = int(chunk_size_input) if chunk_size_input else 500
#print(f"チャンクサイズ: {chunk_size}")

folder =input("要約したいフォルダのパスを入力(空欄なら現在のフォルダ): ").strip()
if not folder:
        folder = "."

txt_files = list(Path(folder).glob("*.txt")) + list(Path(folder).glob("*.pdf"))

## コレクションの取得または作成
#collection_name = "my_docs"

#コレクション名を入力
collection_name = input("コレクション名を入力 (空欄なら my_docs):").strip()
if not collection_name:
    collection_name = "my_docs"

try:
    collection = chroma_client.get_collection(name=collection_name)
    print("既存のコレクションを読み込みました")

except:
    collection = chroma_client.create_collection(name=collection_name)
    print("新しいコレクションを作成しました")

    # 初回のみ文書を登録
    documents = []
    ids = []
    metadatas = [] #メタデータ追加、どのファイルから来たチャンクか判別
    doc_id = 0

    for file_path in txt_files:
        text = read_file(file_path)
        if text.strip():
            #chunks = split_text(text, chunk_size=chunk_size)
            chunks = split_text(text, chunk_size=500, overlap=100)
            for chunk in chunks:
                documents.append(chunk)
                ids.append(f"doc_{doc_id}")
                metadatas.append({"source": file_path.name}) #メタデータ追加
                doc_id += 1

    if documents:
        embeddings = embedder.encode(documents).tolist()
        #collection.add(documents=documents, embeddings=embeddings, ids=ids)
        collection.add(
                documents=documents,
                embeddings=embeddings,
                ids=ids,
                metadatas=metadatas #メタデータ追加
        )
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
    results = collection.query(query_embeddings=q_embedding, n_results=5)
    context = "\n\n".join(results["documents"][0])

    # 参考情報を表示
    print("\n--- 参考にした情報 ---")
    for i, (doc, distance, metadata) in enumerate(zip(
        results["documents"][0], 
        results["distances"][0], 
        results["metadatas"][0] #メタデータ追加
    )):
        source = metadata.get("source", "不明")
        # 距離が小さいほど類似度が高い (Chromaのデフォルト)
        #similarity = 1 - distance # おおよその類似度
        print(f"[{i+1}] 距離: {distance:.3f} (出典: {source})")
        print(f"    {doc[:200]}...")
    print("---")

    #履歴を含めたプロンプト
    history_text = "\n".join(history[-4:]) # 直近2往復分   
    # Geminiで回答
    prompt = f"""あなたは親切で正確なアシスタントです。
    以下の参考情報を優先して使い、質問に答えてください。
    参考情報にない内容については、一般的な知識で捕捉しても構いませんが、その場合は「参考情報にはありませんが」と前置きしてください。
    回答は簡潔に、必要に応じて出典ファイル名を添えてください。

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
        answer = response.text
        print("\n回答:", answer)

        # 履歴に追加
        history.append(f"質問: {question}")
        history.append(f"回答: {answer}")

    except Exception as e:
        print("エラー:", e)
