#!/usr/bin/env python3
"""
Startup script for Enhanced Meeting Brain Backend
Handles missing dependencies gracefully and provides fallback functionality
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check which dependencies are available and log status"""
    logger.info("🔍 Checking system dependencies...")
    
    dependencies = {
        "fastapi": "FastAPI web framework",
        "uvicorn": "ASGI server",
        "mistralai": "Mistral AI client",
        "pydub": "Audio processing",
        "gtts": "Text-to-speech",
        "numpy": "Numerical computing"
    }
    
    available = {}
    missing = []
    
    for dep, description in dependencies.items():
        try:
            __import__(dep)
            available[dep] = description
            logger.info(f"✅ {dep}: {description}")
        except ImportError:
            missing.append(dep)
            logger.warning(f"⚠️ {dep}: {description} - NOT AVAILABLE")
    
    # Check optional dependencies
    optional_deps = {
        "chromadb": "Vector database (RAG system)",
        "sentence_transformers": "Text embeddings (RAG system)",
        "faster_whisper": "Audio transcription",
        "reportlab": "PDF generation",
        "openpyxl": "Excel export",
        "slowapi": "Rate limiting"
    }
    
    optional_available = {}
    optional_missing = []
    
    for dep, description in optional_deps.items():
        try:
            __import__(dep)
            optional_available[dep] = description
            logger.info(f"✅ {dep}: {description} (optional)")
        except ImportError:
            optional_missing.append(dep)
            logger.info(f"ℹ️ {dep}: {description} - optional, not installed")
    
    logger.info(f"\n📊 Dependency Summary:")
    logger.info(f"   Core dependencies: {len(available)}/{len(dependencies)} available")
    logger.info(f"   Optional dependencies: {len(optional_available)}/{len(optional_deps)} available")
    
    if missing:
        logger.warning(f"⚠️ Missing core dependencies: {', '.join(missing)}")
        logger.warning("   Install with: pip install -r requirements.txt")
    
    return available, missing, optional_available, optional_missing

def create_fallback_modules():
    """Create fallback modules for missing dependencies"""
    logger.info("🔧 Setting up fallback modules...")
    
    # Create fallback RAG system if ChromaDB is not available
    if not os.path.exists("rag_system_fallback.py"):
        fallback_rag = '''#!/usr/bin/env python3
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
'''
        
        with open("rag_system_fallback.py", "w") as f:
            f.write(fallback_rag)
        logger.info("✅ Created fallback RAG system")
    
    # Create fallback audio processor if Whisper is not available
    if not os.path.exists("audio_processor_fallback.py"):
        fallback_audio = '''#!/usr/bin/env python3
"""
Fallback Audio Processor for Meeting Brain Backend
Basic functionality when Whisper is not available
"""

import os
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class TranscriptionSegment:
    start: float = 0.0
    end: float = 0.0
    text: str = ""
    speaker: Optional[str] = None
    confidence: float = 0.0
    language: Optional[str] = None

@dataclass
class AudioAnalysis:
    transcription: str = ""
    segments: List[TranscriptionSegment] = None
    language: str = "unknown"
    duration: float = 0.0
    speakers: List[str] = None
    audio_quality: Dict[str, Any] = None
    confidence_score: float = 0.0

class FallbackAudioProcessor:
    """Fallback audio processor with basic functionality"""
    
    def __init__(self):
        self.model_size = "base"
        self.device = "cpu"
        self.faster_whisper_model = None
        logger.warning("⚠️ Using fallback audio processor - no transcription available")
    
    async def process_audio_file(self, audio_file_path: str, 
                                enable_speaker_diarization: bool = False,
                                language: Optional[str] = None) -> AudioAnalysis:
        """Fallback audio processing"""
        try:
            if os.path.exists(audio_file_path):
                file_size = os.path.getsize(audio_file_path)
                duration = file_size / 10000  # Rough estimate
                
                return AudioAnalysis(
                    transcription="[Audio transcription not available - install faster-whisper]",
                    segments=[TranscriptionSegment(text="Audio file processed")],
                    language=language or "unknown",
                    duration=duration,
                    speakers=["Unknown Speaker"],
                    audio_quality={"file_size": file_size, "status": "fallback"},
                    confidence_score=0.0
                )
            else:
                raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        except Exception as e:
            logger.error(f"Fallback audio processing failed: {e}")
            raise

# Create global instance
audio_processor = FallbackAudioProcessor()
'''
        
        with open("audio_processor_fallback.py", "w") as f:
            f.write(fallback_audio)
        logger.info("✅ Created fallback audio processor")
    
    # Create fallback export manager if reportlab/openpyxl not available
    if not os.path.exists("export_manager_fallback.py"):
        fallback_export = '''#!/usr/bin/env python3
"""
Fallback Export Manager for Meeting Brain Backend
Basic export functionality when advanced libraries are not available
"""

import os
import json
import csv
from datetime import datetime
from typing import Dict, List, Optional, Any

class FallbackExportManager:
    """Fallback export manager with basic functionality"""
    
    def __init__(self, output_directory: str = "./exports"):
        self.output_directory = output_directory
        if not os.path.exists(self.output_directory):
            os.makedirs(self.output_directory)
    
    async def export_meeting_to_json(self, meeting_data: Dict[str, Any], options=None) -> str:
        """Export to JSON (always available)"""
        meeting_id = meeting_data.get("meeting_id", "unknown")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"meeting_{meeting_id}_{timestamp}.json"
        filepath = os.path.join(self.output_directory, filename)
        
        export_data = {
            "export_info": {
                "format": "JSON",
                "generated": datetime.now().isoformat(),
                "version": "1.0",
                "note": "Fallback export - install reportlab/openpyxl for PDF/Excel"
            },
            "meeting_data": meeting_data
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    async def export_meeting_to_csv(self, meeting_data: Dict[str, Any], options=None) -> str:
        """Export to CSV (always available)"""
        meeting_id = meeting_data.get("meeting_id", "unknown")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"meeting_{meeting_id}_{timestamp}.csv"
        filepath = os.path.join(self.output_directory, filename)
        
        csv_data = [
            ["Meeting Summary Report"],
            [],
            ["Meeting ID", meeting_data.get("meeting_id", "Unknown")],
            ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["Summary", meeting_data.get("summary", "No summary available")]
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(csv_data)
        
        return filepath
    
    async def export_meeting_to_pdf(self, meeting_data: Dict[str, Any], options=None) -> str:
        """Fallback PDF export"""
        raise NotImplementedError("PDF export not available - install reportlab")
    
    async def export_meeting_to_excel(self, meeting_data: Dict[str, Any], options=None) -> str:
        """Fallback Excel export"""
        raise NotImplementedError("Excel export not available - install openpyxl")
    
    async def export_all_formats(self, meeting_data: Dict[str, Any], options=None) -> Dict[str, str]:
        """Export to available formats only"""
        results = {}
        
        try:
            results["json"] = await self.export_meeting_to_json(meeting_data, options)
        except Exception as e:
            pass
        
        try:
            results["csv"] = await self.export_meeting_to_csv(meeting_data, options)
        except Exception as e:
            pass
        
        return results

# Create global instance
export_manager = FallbackExportManager()
'''
        
        with open("export_manager_fallback.py", "w") as f:
            f.write(fallback_export)
        logger.info("✅ Created fallback export manager")

def setup_imports():
    """Set up imports based on available dependencies"""
    logger.info("🔧 Setting up module imports...")
    
    # Try to import enhanced modules, fall back to basic ones
    try:
        from rag_system import rag_system
        logger.info("✅ Using enhanced RAG system")
    except ImportError:
        try:
            from rag_system_fallback import rag_system
            logger.info("✅ Using fallback RAG system")
        except ImportError:
            logger.error("❌ No RAG system available")
            return False
    
    try:
        from audio_processor import audio_processor
        logger.info("✅ Using enhanced audio processor")
    except ImportError:
        try:
            from audio_processor_fallback import audio_processor
            logger.info("✅ Using fallback audio processor")
        except ImportError:
            logger.error("❌ No audio processor available")
            return False
    
    try:
        from export_manager import export_manager
        logger.info("✅ Using enhanced export manager")
    except ImportError:
        try:
            from export_manager_fallback import export_manager
            logger.info("✅ Using fallback export manager")
        except ImportError:
            logger.error("❌ No export manager available")
            return False
    
    return True

def main():
    """Main startup function"""
    logger.info("🚀 Enhanced Meeting Brain Backend - Startup")
    logger.info("=" * 50)
    
    # Check dependencies
    available, missing, optional_available, optional_missing = check_dependencies()
    
    # Create fallback modules if needed
    if missing or optional_missing:
        create_fallback_modules()
    
    # Set up imports
    if not setup_imports():
        logger.error("❌ Failed to set up required modules")
        sys.exit(1)
    
    logger.info("\n✅ System startup completed successfully!")
    logger.info("   Run 'python main.py' to start the server")
    logger.info("   Run 'python test_system.py' to test functionality")
    
    if missing:
        logger.warning("\n⚠️ Some core dependencies are missing.")
        logger.warning("   Install with: pip install -r requirements.txt")
        logger.warning("   The system will run with reduced functionality.")

if __name__ == "__main__":
    main()
