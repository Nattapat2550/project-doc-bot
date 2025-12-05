# search.py
import os
from typing import List, Dict, Any, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from config import DOCS_DIR, MIN_SIMILARITY


class ProjectSearchEngine:
    """
    ค้นหาข้อความที่ใกล้เคียงที่สุดจากไฟล์ใน docs/
    ใช้ TF-IDF + character n-grams (เข้ากับภาษาไทย) ไม่ใช้ LLM / API ภายนอก
    """

    def __init__(self, docs_dir: str = DOCS_DIR):
        self.docs_dir = docs_dir
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.doc_matrix = None  # TF-IDF matrix

        self._load_documents()
        self._build_index()

    @property
    def has_docs(self) -> bool:
        return len(self.documents) > 0 and self.doc_matrix is not None

    # ---------- public ----------

    def answer(self, query: str) -> Dict[str, Any]:
        """
        รับคำถาม → คืน dict:
        {
          "answer": ...,
          "source": ...,
          "similarity": float
        }
        """
        if not self.has_docs:
            return {
                "answer": "ยังไม่มีข้อมูลโปรเจคในระบบเลยครับ ลองเพิ่มไฟล์สรุปโปรเจคในโฟลเดอร์ docs/ ก่อน",
                "source": None,
                "similarity": 0.0,
            }

        query_vec = self.vectorizer.transform([query])
        scores = (self.doc_matrix @ query_vec.T).toarray().ravel()

        best_idx = int(np.argmax(scores))
        best_score = float(scores[best_idx])
        best_doc = self.documents[best_idx]

        return {
            "answer": best_doc["text"],
            "source": best_doc["source"],
            "similarity": best_score,
        }

    # ---------- internal: load & index ----------

    def _load_documents(self) -> None:
        if not os.path.isdir(self.docs_dir):
            print(f"[Search] docs_dir '{self.docs_dir}' not found.")
            return

        for root, _dirs, files in os.walk(self.docs_dir):
            for fname in files:
                if not fname.lower().endswith(".txt"):
                    continue
                path = os.path.join(root, fname)
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    raw = f.read().strip()
                if not raw:
                    continue

                chunks = self._split_into_chunks(raw)
                rel = os.path.relpath(path, self.docs_dir)
                for c in chunks:
                    self.documents.append({"text": c, "source": rel})

        print(f"[Search] Loaded {len(self.documents)} chunks from '{self.docs_dir}'")

    def _build_index(self) -> None:
        if not self.documents:
            return

        texts = [d["text"] for d in self.documents]

        # ใช้ character n-grams เพื่อช่วยกับภาษาไทย
        self.vectorizer = TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 4),
            min_df=1,
        )
        self.doc_matrix = self.vectorizer.fit_transform(texts)
        print(f"[Search] Built TF-IDF index: {self.doc_matrix.shape}")

    @staticmethod
    def _split_into_chunks(text: str, max_len: int = 900) -> List[str]:
        """
        แบ่งข้อความยาว ๆ เป็น chunk เพื่อให้ตอบทีละก้อนสั้น ๆ อ่านง่ายขึ้น
        """
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not paragraphs:
            return [text]

        chunks: List[str] = []
        current = ""

        for p in paragraphs:
            if len(current) + len(p) + 2 <= max_len:
                current = current + ("\n\n" if current else "") + p
            else:
                if current:
                    chunks.append(current)
                current = p

        if current:
            chunks.append(current)

        return chunks


# สร้าง instance ไว้ใช้ร่วมกันทั้งแอป
search_engine = ProjectSearchEngine()
