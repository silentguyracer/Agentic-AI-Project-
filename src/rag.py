import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Path to the knowledge base folder
KB_DIR = "knowledge_base"

class RAGPipeline:
    def __init__(self, kb_dir=KB_DIR):
        self.kb_dir = kb_dir
        self.paragraphs = []
        self.sources = []
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = None
        self.build_index()

    def build_index(self):
        """Loads documents from the knowledge base directory and indexes paragraphs."""
        if not os.path.exists(self.kb_dir):
            print(f"Warning: Knowledge base directory '{self.kb_dir}' not found.")
            return

        documents = []
        for file_name in os.listdir(self.kb_dir):
            if file_name.endswith(".txt"):
                file_path = os.path.join(self.kb_dir, file_name)
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    
                # Split content into paragraphs (separated by double newlines or lines of dashes)
                # Keep blocks that have substantial content
                raw_blocks = content.split("\n\n")
                for block in raw_blocks:
                    block = block.strip()
                    if len(block) > 30:  # Skip trivial headers
                        self.paragraphs.append(block)
                        self.sources.append(file_name)

        if self.paragraphs:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.paragraphs)
            # print(f"RAG Pipeline: Indexed {len(self.paragraphs)} blocks from {len(os.listdir(self.kb_dir))} files.")
        else:
            print("Warning: No text documents found in knowledge base to index.")

    def retrieve(self, query: str, top_k: int = 2) -> list:
        """Retrieves the top_k most similar paragraphs based on TF-IDF cosine similarity."""
        if not self.paragraphs or self.tfidf_matrix is None:
            return []

        # Vectorize user query
        query_vec = self.vectorizer.transform([query])
        
        # Calculate cosine similarity with all indexed paragraphs
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top-k indices with highest similarity
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            # Only return matching paragraphs if they have a non-zero similarity score, 
            # or return the best guesses if similarity is very low but positive.
            if similarities[idx] > 0.01:
                source = self.sources[idx]
                results.append(f"Source: {source}\nContent:\n{self.paragraphs[idx]}")
                
        return results

# Singleton instance
_rag_pipeline = None

def get_rag_pipeline():
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline

def retrieve_context(query: str, top_k: int = 2) -> list:
    """Convenience function to retrieve context for a query."""
    pipeline = get_rag_pipeline()
    return pipeline.retrieve(query, top_k)
