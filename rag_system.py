#!/usr/bin/env python3
"""
Enhanced RAG (Retrieval-Augmented Generation) System for Meeting Brain Backend
Provides context-aware meeting analysis using ChromaDB vector database and
sentence transformers for semantic search.
"""

import json
import re
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any, Tuple
import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np
import pandas as pd
from dataclasses import dataclass, asdict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class MeetingData:
    """Structured meeting data"""
    id: str
    transcription: str
    summary: str
    key_points: List[str]
    action_items: List[Dict]
    participants: List[str]
    duration: str
    tags: List[str]
    timestamp: str
    metadata: Dict[str, Any]

@dataclass
class DocumentData:
    """Structured document data"""
    id: str
    content: str
    title: str
    doc_type: str
    tags: List[str]
    timestamp: str
    metadata: Dict[str, Any]

class EnhancedRAGSystem:
    """Enhanced RAG system using ChromaDB and sentence transformers"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.embedding_model = None
        self.chroma_client = None
        self.meetings_collection = None
        self.documents_collection = None
        
        # Initialize components
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize ChromaDB client and collections"""
        try:
            # Initialize ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Initialize embedding model
            logger.info("Loading sentence transformer model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Create or get collections
            self.meetings_collection = self.chroma_client.get_or_create_collection(
                name="meetings",
                metadata={"hnsw:space": "cosine"}
            )
            
            self.documents_collection = self.chroma_client.get_or_create_collection(
                name="documents", 
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info("✅ Enhanced RAG system initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG system: {e}")
            # Fallback to in-memory storage
            self._fallback_initialization()
    
    def _fallback_initialization(self):
        """Fallback to in-memory storage if ChromaDB fails"""
        logger.warning("⚠️ Falling back to in-memory storage")
        self.meetings_collection = None
        self.documents_collection = None
        self.meetings_memory = []
        self.documents_memory = []
    
    async def add_meeting(self, meeting_id: str, transcription: str, analysis: dict,
                         participants: List[str] = None, tags: List[str] = None) -> bool:
        """Add a meeting to the RAG system"""
        try:
            # Create structured meeting data
            meeting_data = MeetingData(
                id=meeting_id,
                transcription=transcription,
                summary=analysis.get("summary", ""),
                key_points=analysis.get("key_points", []),
                action_items=analysis.get("action_items", []),
                participants=participants or [],
                duration=analysis.get("duration", ""),
                tags=tags or [],
                timestamp=datetime.now().isoformat(),
                metadata={
                    "type": "meeting",
                    "participant_count": len(participants or []),
                    "transcription_length": len(transcription),
                    "key_points_count": len(analysis.get("key_points", [])),
                    "action_items_count": len(analysis.get("action_items", []))
                }
            )
            
            if self.meetings_collection:
                # Add to ChromaDB
                await self._add_to_chroma(
                    collection=self.meetings_collection,
                    data=meeting_data,
                    content_type="meeting"
                )
            else:
                # Fallback to memory
                self.meetings_memory.append(asdict(meeting_data))
            
            logger.info(f"✅ Meeting {meeting_id} added to RAG system")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding meeting: {e}")
            return False
    
    async def add_document(self, doc_id: str, content: str, title: str,
                          doc_type: str = "general", tags: List[str] = None) -> bool:
        """Add a document to the RAG system"""
        try:
            # Create structured document data
            doc_data = DocumentData(
                id=doc_id,
                content=content,
                title=title,
                doc_type=doc_type,
                tags=tags or [],
                timestamp=datetime.now().isoformat(),
                metadata={
                    "type": "document",
                    "content_length": len(content),
                    "word_count": len(content.split()),
                    "doc_type": doc_type
                }
            )
            
            if self.documents_collection:
                # Add to ChromaDB
                await self._add_to_chroma(
                    collection=self.documents_collection,
                    data=doc_data,
                    content_type="document"
                )
            else:
                # Fallback to memory
                self.documents_memory.append(asdict(doc_data))
            
            logger.info(f"✅ Document {doc_id} added to RAG system")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding document: {e}")
            return False
    
    async def _add_to_chroma(self, collection, data, content_type: str):
        """Add data to ChromaDB collection"""
        try:
            # Prepare content for embedding
            if content_type == "meeting":
                content = f"{data.summary} {' '.join(data.key_points)} {' '.join(data.tags)}"
                metadata = {
                    "id": data.id,
                    "type": "meeting",
                    "participants": ",".join(data.participants),
                    "duration": data.duration,
                    "timestamp": data.timestamp,
                    **data.metadata
                }
            else:
                content = f"{data.title} {data.content} {' '.join(data.tags)}"
                metadata = {
                    "id": data.id,
                    "type": "document",
                    "doc_type": data.doc_type,
                    "timestamp": data.timestamp,
                    **data.metadata
                }
            
            # Generate embedding
            embedding = self.embedding_model.encode(content).tolist()
            
            # Add to collection
            collection.add(
                embeddings=[embedding],
                documents=[content],
                metadatas=[metadata],
                ids=[data.id]
            )
            
        except Exception as e:
            logger.error(f"❌ Error adding to ChromaDB: {e}")
            raise
    
    async def search_relevant_context(self, query: str, collection: str = "meetings",
                                    n_results: int = 3) -> List[Dict]:
        """Search for relevant context using semantic search"""
        try:
            if not self.embedding_model:
                return await self._fallback_search(query, collection, n_results)
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            if collection == "meetings" and self.meetings_collection:
                results = self.meetings_collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results
                )
                return self._format_chroma_results(results, "meeting")
                
            elif collection == "documents" and self.documents_collection:
                results = self.documents_collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results
                )
                return self._format_chroma_results(results, "document")
                
            else:
                # Search both collections
                all_results = []
                if self.meetings_collection:
                    meeting_results = self.meetings_collection.query(
                        query_embeddings=[query_embedding],
                        n_results=n_results
                    )
                    all_results.extend(self._format_chroma_results(meeting_results, "meeting"))
                
                if self.documents_collection:
                    doc_results = self.documents_collection.query(
                        query_embeddings=[query_embedding],
                        n_results=n_results
                    )
                    all_results.extend(self._format_chroma_results(doc_results, "document"))
                
                # Sort by relevance and return top results
                all_results.sort(key=lambda x: x.get("relevance", 0), reverse=True)
                return all_results[:n_results]
                
        except Exception as e:
            logger.error(f"❌ Error searching context: {e}")
            return await self._fallback_search(query, collection, n_results)
    
    def _format_chroma_results(self, results, content_type: str) -> List[Dict]:
        """Format ChromaDB results into standard format"""
        formatted_results = []
        
        if not results.get("ids") or not results["ids"][0]:
            return formatted_results
        
        for i, doc_id in enumerate(results["ids"][0]):
            metadata = results["metadatas"][0][i] if results["metadatas"] else {}
            document = results["documents"][0][i] if results["documents"] else ""
            distance = results["distances"][0][i] if results["distances"] else 0
            
            # Convert distance to relevance score (0-1, higher is better)
            relevance = 1 / (1 + distance) if distance > 0 else 1.0
            
            formatted_results.append({
                "id": doc_id,
                "type": content_type,
                "content": document,
                "metadata": metadata,
                "relevance": relevance,
                "distance": distance
            })
        
        return formatted_results
    
    async def _fallback_search(self, query: str, collection: str, n_results: int) -> List[Dict]:
        """Fallback search using simple text matching"""
        try:
            all_items = []
            if collection == "meetings":
                all_items = self.meetings_memory
            elif collection == "documents":
                all_items = self.documents_memory
            else:
                all_items = self.meetings_memory + self.documents_memory
            
            # Simple text similarity scoring
            scored_items = []
            for item in all_items:
                content = item.get("transcription", "") or item.get("content", "")
                if content:
                    # Simple word overlap scoring
                    query_words = set(query.lower().split())
                    content_words = set(content.lower().split())
                    overlap = len(query_words.intersection(content_words))
                    score = overlap / max(len(query_words), 1)
                    scored_items.append((score, item))
            
            # Sort by score and return top results
            scored_items.sort(key=lambda x: x[0], reverse=True)
            return [{"id": item["id"], "type": item.get("type", "unknown"), 
                    "content": item.get("transcription", item.get("content", "")),
                    "metadata": item, "relevance": score} 
                   for score, item in scored_items[:n_results]]
            
        except Exception as e:
            logger.error(f"❌ Error in fallback search: {e}")
            return []
    
    async def get_enhanced_prompt(self, transcription: str) -> str:
        """Generate enhanced prompt with relevant context from RAG system"""
        try:
            # Search for relevant context
            relevant_items = await self.search_relevant_context(transcription, n_results=3)
            
            if not relevant_items:
                return self._get_basic_prompt(transcription)
            
            # Build context string
            context_parts = []
            for item in relevant_items:
                if item.get("type") == "meeting":
                    metadata = item.get("metadata", {})
                    summary = metadata.get("summary", "")
                    participants = metadata.get("participants", "")
                    context_parts.append(f"Previous Meeting: {summary} (Participants: {participants})")
                else:
                    title = item.get("metadata", {}).get("title", "")
                    content = item.get("content", "")[:200]
                    context_parts.append(f"Reference Document: {title} - {content}...")
            
            context = "\n\n".join(context_parts)
            
            return self._get_enhanced_prompt(transcription, context)
            
        except Exception as e:
            logger.error(f"❌ Error generating enhanced prompt: {e}")
            return self._get_basic_prompt(transcription)
    
    def _get_basic_prompt(self, transcription: str) -> str:
        """Generate basic prompt without context"""
        return f"""
        Analyze the following meeting transcription and provide a structured response in JSON format:
        
        Transcription: {transcription}
        
        Please provide:
        1. A concise summary of the meeting
        2. Key points discussed
        3. Action items with assignees and priorities
        4. List of participants
        5. Estimated meeting duration
        
        Return the response in this exact JSON format:
        {{
            "summary": "Meeting summary here",
            "key_points": ["point1", "point2"],
            "action_items": [
                {{
                    "task": "Task description",
                    "assignee": "Person name",
                    "priority": "high/medium/low",
                    "due_date": "Due date if mentioned"
                }}
            ],
            "participants": ["name1", "name2"],
            "duration": "estimated duration"
        }}
        """
    
    def _get_enhanced_prompt(self, transcription: str, context: str) -> str:
        """Generate enhanced prompt with context"""
        return f"""
        Analyze the following meeting transcription with relevant context from previous meetings and documents:
        
        Transcription: {transcription}
        
        Relevant Context:
        {context}
        
        Please provide:
        1. A concise summary of the meeting
        2. Key points discussed
        3. Action items with assignees and priorities
        4. List of participants
        5. Estimated meeting duration
        6. Context connections (how this meeting relates to previous discussions)
        
        Return the response in this exact JSON format:
        {{
            "summary": "Meeting summary here",
            "key_points": ["point1", "point2"],
            "action_items": [
                {{
                    "task": "Task description",
                    "assignee": "Person name",
                    "priority": "high/medium/low",
                    "due_date": "Due date if mentioned"
                }}
            ],
            "participants": ["name1", "name2"],
            "duration": "estimated duration",
            "context_connections": ["connection1", "connection2"]
        }}
        """
    
    async def get_meeting_statistics(self) -> Dict[str, Any]:
        """Get statistics about the RAG system"""
        try:
            if self.meetings_collection and self.documents_collection:
                # Get counts from ChromaDB
                meeting_count = self.meetings_collection.count()
                doc_count = self.documents_collection.count()
                
                return {
                    "total_meetings": meeting_count,
                    "total_documents": doc_count,
                    "storage_type": "chromadb",
                    "embedding_model": "all-MiniLM-L6-v2",
                    "status": "active"
                }
            else:
                # Fallback to memory counts
                return {
                    "total_meetings": len(self.meetings_memory),
                    "total_documents": len(self.documents_memory),
                    "storage_type": "in-memory",
                    "status": "fallback"
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting statistics: {e}")
            return {"status": "error", "error": str(e)}
    
    async def delete_meeting(self, meeting_id: str) -> bool:
        """Delete a meeting from the RAG system"""
        try:
            if self.meetings_collection:
                self.meetings_collection.delete(ids=[meeting_id])
            else:
                self.meetings_memory = [m for m in self.meetings_memory if m.get("id") != meeting_id]
            return True
        except Exception as e:
            logger.error(f"❌ Error deleting meeting: {e}")
            return False
    
    async def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the RAG system"""
        try:
            if self.documents_collection:
                self.documents_collection.delete(ids=[doc_id])
            else:
                self.documents_memory = [d for d in self.documents_memory if d.get("id") != doc_id]
            return True
        except Exception as e:
            logger.error(f"❌ Error deleting document: {e}")
            return False
    
    async def get_meeting_by_id(self, meeting_id: str) -> Optional[Dict]:
        """Get a specific meeting by ID"""
        try:
            if self.meetings_collection:
                results = self.meetings_collection.get(ids=[meeting_id])
                if results["ids"]:
                    return {
                        "id": results["ids"][0],
                        "metadata": results["metadatas"][0],
                        "content": results["documents"][0] if results["documents"] else ""
                    }
            else:
                for meeting in self.meetings_memory:
                    if meeting.get("id") == meeting_id:
                        return meeting
            return None
        except Exception as e:
            logger.error(f"❌ Error getting meeting: {e}")
            return None

# Create enhanced RAG system instance
rag_system = EnhancedRAGSystem()
