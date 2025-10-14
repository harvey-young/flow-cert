import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging
import base64

logger = logging.getLogger(__name__)

class DocumentStorage:
    """
    Simple in-memory document storage for WhatsApp attachments
    
    In production, you should:
    1. Store files in cloud storage (AWS S3, Azure Blob, Google Cloud Storage)
    2. Store metadata in a database (PostgreSQL, MongoDB)
    3. Implement proper access control and encryption
    """
    
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.counter = 1
    
    async def store_document(
        self,
        file_content: bytes,
        filename: str,
        mime_type: str,
        from_phone: str,
        caption: str = "",
        source: str = "whatsapp"
    ) -> Dict[str, Any]:
        """
        Store a document received from WhatsApp
        
        Args:
            file_content: Binary content of the file
            filename: Original filename
            mime_type: MIME type of the file
            from_phone: Phone number of sender
            caption: Optional caption/description
            source: Source of upload (default: whatsapp)
            
        Returns:
            Dict containing document metadata
        """
        doc_id = f"DOC-{self.counter}"
        self.counter += 1
        
        document = {
            "id": doc_id,
            "filename": filename,
            "mime_type": mime_type,
            "size_bytes": len(file_content),
            "from_phone": from_phone,
            "caption": caption,
            "source": source,
            "uploaded_at": datetime.now().isoformat(),
            "content_base64": base64.b64encode(file_content).decode('utf-8'),
            "worker_id": None,
            "associated_certification_id": None,
            "associated_training_id": None
        }
        
        self.documents.append(document)
        
        logger.info(f"Document stored: {doc_id} - {filename} ({len(file_content)} bytes)")
        
        return document
    
    def get_documents(
        self,
        worker_id: Optional[int] = None,
        from_phone: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get documents with optional filtering
        
        Args:
            worker_id: Filter by worker ID
            from_phone: Filter by phone number
            
        Returns:
            List of documents
        """
        documents = self.documents
        
        if worker_id is not None:
            documents = [d for d in documents if d.get("worker_id") == worker_id]
        
        if from_phone is not None:
            documents = [d for d in documents if d.get("from_phone") == from_phone]
        
        return documents
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific document by ID
        
        Args:
            doc_id: Document ID
            
        Returns:
            Document dict or None
        """
        return next((d for d in self.documents if d["id"] == doc_id), None)
    
    def associate_with_worker(self, doc_id: str, worker_id: int) -> bool:
        """
        Associate a document with a worker
        
        Args:
            doc_id: Document ID
            worker_id: Worker ID
            
        Returns:
            True if successful
        """
        doc = self.get_document(doc_id)
        if doc:
            doc["worker_id"] = worker_id
            logger.info(f"Document {doc_id} associated with worker {worker_id}")
            return True
        return False
    
    def associate_with_certification(self, doc_id: str, certification_id: int) -> bool:
        """
        Associate a document with a certification
        
        Args:
            doc_id: Document ID
            certification_id: Certification ID
            
        Returns:
            True if successful
        """
        doc = self.get_document(doc_id)
        if doc:
            doc["associated_certification_id"] = certification_id
            logger.info(f"Document {doc_id} associated with certification {certification_id}")
            return True
        return False
    
    def associate_with_training(self, doc_id: str, training_id: int) -> bool:
        """
        Associate a document with a training
        
        Args:
            doc_id: Document ID
            training_id: Training ID
            
        Returns:
            True if successful
        """
        doc = self.get_document(doc_id)
        if doc:
            doc["associated_training_id"] = training_id
            logger.info(f"Document {doc_id} associated with training {training_id}")
            return True
        return False
    
    def delete_document(self, doc_id: str) -> bool:
        """
        Delete a document
        
        Args:
            doc_id: Document ID
            
        Returns:
            True if successful
        """
        index = next((i for i, d in enumerate(self.documents) if d["id"] == doc_id), None)
        if index is not None:
            self.documents.pop(index)
            logger.info(f"Document {doc_id} deleted")
            return True
        return False

document_storage = DocumentStorage()
