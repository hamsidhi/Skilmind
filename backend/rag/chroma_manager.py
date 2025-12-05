import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional, Union
from backend.config import settings
from backend.rag.embedder import embedder
import logging
import numpy as np
from chromadb.api.models.Collection import Include  # For include param enum

logger = logging.getLogger(__name__)

class ChromaDBManager:
    _instance = None
    _client: Optional[chromadb.PersistentClient] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ChromaDBManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if ChromaDBManager._client is None:
            try:
                logger.info(f"Initializing ChromaDB at: {settings.CHROMA_DB_PATH}")
                ChromaDBManager._client = chromadb.PersistentClient(
                    path=settings.CHROMA_DB_PATH,
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                logger.info("✅ ChromaDB client initialized successfully")
            except Exception as e:
                logger.error(f"❌ Failed to initialize ChromaDB: {e}")
                raise

    def get_or_create_collection(self, name: str) -> chromadb.Collection:
        if ChromaDBManager._client is None:
            raise RuntimeError("ChromaDB client is not initialized")
        try:
            collection = ChromaDBManager._client.get_or_create_collection(
                name=name,
                metadata={"description": f"Collection for {name}"}
            )
            logger.info(f"✅ Collection ready: {name}")
            return collection
        except Exception as e:
            logger.error(f"❌ Error getting collection {name}: {e}")
            raise

    def ingest_personas(self, personas: List[Dict[str, Any]]) -> bool:
        try:
            collection = self.get_or_create_collection(settings.PERSONAS_COLLECTION)
            ids, documents, metadatas, embeddings = [], [], [], []

            for p in personas:
                text = f"{p['name']}. {p['description']}. Traits: {', '.join(p['traits'])}."
                embedding_obj = embedder.embed(text)

                if isinstance(embedding_obj, list):
                    embedding = []
                    for item in embedding_obj:
                        if isinstance(item, np.ndarray):
                            embedding.extend(item.tolist())
                        else:
                            embedding.append(item)
                elif isinstance(embedding_obj, np.ndarray):
                    embedding = embedding_obj.tolist()
                else:
                    embedding = list(embedding_obj)

                ids.append(p['id'])
                documents.append(text)
                metadatas.append(p)
                embeddings.append(embedding)

            collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings
            )
            logger.info(f"✅ Ingested {len(personas)} personas")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to ingest personas: {e}")
            return False

    def retrieve_similar_personas(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        try:
            collection = self.get_or_create_collection(settings.PERSONAS_COLLECTION)
            query_embedding_obj = embedder.embed(query)

            if isinstance(query_embedding_obj, list):
                query_embedding = []
                for item in query_embedding_obj:
                    if isinstance(item, np.ndarray):
                        query_embedding.extend(item.tolist())
                    else:
                        query_embedding.append(item)
            elif isinstance(query_embedding_obj, np.ndarray):
                query_embedding = query_embedding_obj.tolist()
            else:
                query_embedding = list(query_embedding_obj)

                include_fields = ['documents', 'metadatas', 'distances']


            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include_fields = ['documents', 'metadatas', 'distances']

            )

            if results is None or not results.get('ids') or not results.get('documents') or not results.get('metadatas') or not results.get('distances'):
                logger.warning("Query results missing expected keys or empty")
                return {}

# Proceed with safe indexing after this check

            return {
                'ids': results['ids'][0],
                'documents': results['documents'][0],
                'metadatas': results['metadatas'][0],
                'distances': results['distances'][0] 
            }
        except Exception as e:
            logger.error(f"❌ Failed to retrieve personas: {e}")
            return {'error': str(e)}

    def add_document_to_collection(self, collection_name: str, document_id: str, text: str, metadata: dict) -> None:
        """
        Add a single document (text + metadata with embedding) to a named collection.
        """
        collection = self.get_or_create_collection(collection_name)
        embedding_obj = embedder.embed(text)

        if isinstance(embedding_obj, np.ndarray):
            embedding = embedding_obj.tolist()
        elif isinstance(embedding_obj, list):
            embedding = []
            for item in embedding_obj:
                if isinstance(item, np.ndarray):
                    embedding.extend(item.tolist())
                else:
                    embedding.append(item)
        else:
            embedding = list(embedding_obj)

        collection.add(
            ids=[document_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata]
        )
        logger.info(f"Added document {document_id} to collection {collection_name}")


chroma_manager = ChromaDBManager()
