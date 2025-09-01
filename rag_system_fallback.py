#!/usr/bin/env python3
"""
Fallback RAG System for Meeting Brain Backend
Simple in-memory storage when ChromaDB is not available
"""

import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any

class FallbackRAGSystem:
    """Simple in-memory RAG system"""
    
    def __init__(self):
        self.meetings = []
        self.documents = []
    
    async def add_meeting(self, meeting_id: str, transcription: str, analysis: dict,
                         participants: List[str] = None, tags: List[str] = None) -> bool:
        try:
            meeting_data = {
                "id": meeting_id,
                "transcription": transcription,
                "analysis": analysis,
                "participants": participants or [],
                "tags": tags or [],
                "timestamp": datetime.now().isoformat(),
                "type": "meeting"
            }
            self.meetings.append(meeting_data)
            return True
        except Exception:
            return False
    
    async def add_document(self, doc_id: str, content: str, title: str,
                          doc_type: str = "general", tags: List[str] = None) -> bool:
        try:
            doc_data = {
                "id": doc_id,
                "content": content,
                "title": title,
                "doc_type": doc_type,
                "tags": tags or [],
                "timestamp": datetime.now().isoformat(),
                "type": "document"
            }
            self.documents.append(doc_data)
            return True
        except Exception:
            return False
    
    async def search_relevant_context(self, query: str, collection: str = "meetings",
                                    n_results: int = 3) -> List[Dict]:
        try:
            all_items = self.meetings if collection == "meetings" else self.documents
            return all_items[:n_results]
        except Exception:
            return []
    
    async def get_enhanced_prompt(self, transcription: str) -> str:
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
    
    async def get_meeting_statistics(self) -> Dict[str, Any]:
        return {
            "total_meetings": len(self.meetings),
            "total_documents": len(self.documents),
            "storage_type": "fallback-memory",
            "status": "active"
        }
    
    async def delete_meeting(self, meeting_id: str) -> bool:
        try:
            self.meetings = [m for m in self.meetings if m.get("id") != meeting_id]
            return True
        except Exception:
            return False
    
    async def delete_document(self, doc_id: str) -> bool:
        try:
            self.documents = [d for d in self.documents if d.get("id") != doc_id]
            return True
        except Exception:
            return False
    
    async def get_meeting_by_id(self, meeting_id: str) -> Optional[Dict]:
        for meeting in self.meetings:
            if meeting.get("id") == meeting_id:
                return meeting
        return None

# Create global instance
rag_system = FallbackRAGSystem()
