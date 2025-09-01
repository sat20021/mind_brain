from fastapi import FastAPI, File, UploadFile, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import os
import tempfile
import aiofiles
import uuid
import time
from pydantic import BaseModel, Field
from typing import List, Optional, Union, Dict, Any
from mistralai.client import MistralClient
from mistralai.models.chat_completion import ChatMessage
from dotenv import load_dotenv
import json
from gtts import gTTS
import logging
import asyncio

# Import enhanced modules
from rag_system import rag_system
from audio_processor import audio_processor, AudioAnalysis
from export_manager import export_manager

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Enhanced Meeting Brain Backend",
    description="AI-powered meeting transcription and analysis API with advanced features",
    version="2.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure Mistral AI
mistral_client = MistralClient(api_key=os.getenv("MISTRAL_API_KEY"))

# Enhanced Pydantic models
class ActionItem(BaseModel):
    task: str = Field(..., description="Task description")
    assignee: Optional[str] = Field(None, description="Person responsible for the task")
    priority: Optional[str] = Field(None, description="Task priority (high/medium/low)")
    due_date: Optional[str] = Field(None, description="Due date if mentioned")
    status: Optional[str] = Field("pending", description="Task status")

class MeetingAnalysis(BaseModel):
    summary: str = Field(..., description="Meeting summary")
    action_items: List[ActionItem] = Field(..., description="List of action items")
    key_points: List[str] = Field(..., description="Key points discussed")
    participants: Optional[List[str]] = Field(None, description="List of participants")
    duration: Optional[str] = Field(None, description="Estimated meeting duration")
    context_connections: Optional[List[str]] = Field(None, description="Connections to previous meetings")
    meeting_id: Optional[str] = Field(None, description="Unique meeting identifier")
    language: Optional[str] = Field(None, description="Detected language")
    confidence_score: Optional[float] = Field(None, description="Transcription confidence score")
    speakers: Optional[List[str]] = Field(None, description="List of identified speakers")

class TextRequest(BaseModel):
    text: str = Field(..., description="Text to analyze")
    enable_context_search: Optional[bool] = Field(True, description="Enable RAG context search")

class AudioUploadRequest(BaseModel):
    enable_speaker_diarization: Optional[bool] = Field(False, description="Enable speaker identification")
    language: Optional[str] = Field(None, description="Expected language code")
    quality_analysis: Optional[bool] = Field(True, description="Include audio quality analysis")

class TextToAudioRequest(BaseModel):
    text: str = Field(..., description="Text to convert to speech")
    language: Optional[str] = Field("en", description="Language for speech synthesis")
    slow: Optional[bool] = Field(False, description="Use slow speech rate")
    filename: Optional[str] = Field(None, description="Custom filename")

class ExportRequest(BaseModel):
    meeting_id: str = Field(..., description="Meeting ID to export")
    formats: List[str] = Field(["pdf"], description="Export formats (pdf, excel, csv, json)")
    options: Optional[Dict[str, Any]] = Field(None, description="Export configuration")

class ProcessingResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    data: Optional[MeetingAnalysis] = Field(None, description="Meeting analysis data")
    error: Optional[str] = Field(None, description="Error message if any")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")
    
    class Config:
        arbitrary_types_allowed = True

class TextToAudioResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    audio_file: Optional[str] = Field(None, description="Generated audio filename")
    file_size: Optional[int] = Field(None, description="Audio file size in bytes")
    error: Optional[str] = Field(None, description="Error message if any")
    
    class Config:
        arbitrary_types_allowed = True

class DocumentRequest(BaseModel):
    content: str = Field(..., description="Document content")
    title: str = Field(..., description="Document title")
    doc_type: Optional[str] = Field("general", description="Document type")
    tags: Optional[List[str]] = Field(None, description="Document tags")

class RAGSearchRequest(BaseModel):
    query: str = Field(..., description="Search query")
    collection: Optional[str] = Field("meetings", description="Collection to search")
    n_results: Optional[int] = Field(3, description="Number of results to return")
    similarity_threshold: Optional[float] = Field(0.5, description="Minimum similarity score")

class RAGResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    data: Optional[dict] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error message if any")
    
    class Config:
        arbitrary_types_allowed = True

class ExportResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    files: Optional[Dict[str, str]] = Field(None, description="Generated file paths")
    error: Optional[str] = Field(None, description="Error message if any")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Enhanced Meeting Brain Backend is running! 🧠🚀"}

@app.get("/health")
@limiter.limit("10/minute")
async def health_check():
    """Detailed health check with rate limiting"""
    try:
        # Check RAG system status
        rag_stats = await rag_system.get_meeting_statistics()
        
        # Check audio processor status
        audio_status = "active" if audio_processor.faster_whisper_model else "fallback"
        
        return {
            "status": "healthy",
            "service": "Enhanced Meeting Brain Backend",
            "version": "2.0.0",
            "rag_system": rag_stats,
            "audio_processor": audio_status,
            "export_manager": "active",
            "rate_limiting": "enabled",
            "message": "All systems operational"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "Enhanced Meeting Brain Backend",
            "version": "2.0.0",
            "error": str(e)
        }

@app.post("/upload-audio", response_model=ProcessingResponse)
@limiter.limit("5/minute")
async def upload_and_process_audio(
    file: UploadFile = File(...),
    request: AudioUploadRequest = None
):
    """
    Upload audio file and process it with enhanced transcription and analysis
    
    Features:
    - Real-time transcription using Whisper
    - Speaker diarization (optional)
    - Audio quality analysis
    - Enhanced RAG context integration
    """
    start_time = time.time()
    
    try:
        if request is None:
            request = AudioUploadRequest()
        
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check file type
        allowed_extensions = ['.mp3', '.wav', '.m4a', '.flac', '.ogg', '.m4b', '.aac']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Save audio file temporarily
        temp_file_path = None
        try:
            # Create unique temporary file
            temp_filename = f"temp_audio_{uuid.uuid4().hex}{file_extension}"
            temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
            
            # Write uploaded file content
            content = await file.read()
            async with aiofiles.open(temp_file_path, 'wb') as f:
                await f.write(content)
                await f.flush()
                os.fsync(f.fileno())
            
            logger.info(f"🎵 Processing audio file: {file.filename}")
            logger.info(f"📁 Temporary file: {temp_file_path}")
            
            # Process audio with enhanced processor
            audio_analysis = await audio_processor.process_audio_file(
                temp_file_path,
                enable_speaker_diarization=request.enable_speaker_diarization,
                language=request.language
            )
            
            # Process transcription with enhanced LLM
            meeting_analysis = await process_transcription_with_llm(
                audio_analysis.transcription,
                audio_analysis=audio_analysis
            )
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            return ProcessingResponse(
                success=True,
                message="Meeting analysis completed successfully with enhanced features",
                data=meeting_analysis,
                processing_time=processing_time
            )
            
        finally:
            # Clean up temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    time.sleep(0.1)
                    os.unlink(temp_file_path)
                    logger.info(f"🗑️ Cleaned up temporary file: {temp_file_path}")
                except Exception as cleanup_error:
                    logger.warning(f"⚠️ Could not delete temporary file {temp_file_path}: {cleanup_error}")
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing audio: {str(e)}")
        return ProcessingResponse(
            success=False,
            message="Failed to process audio file",
            error=str(e)
        )

async def process_transcription_with_llm(transcription: str, 
                                       meeting_id: str = None,
                                       audio_analysis: AudioAnalysis = None) -> MeetingAnalysis:
    """
    Process transcription with enhanced Mistral AI using RAG-enhanced context
    """
    # Generate meeting ID if not provided
    if not meeting_id:
        meeting_id = f"meeting_{uuid.uuid4().hex[:8]}"
    
    # Create RAG-enhanced prompt
    prompt = await rag_system.get_enhanced_prompt(transcription)
    
    try:
        # Call Mistral AI API
        messages = [
            ChatMessage(role="system", content="You are a professional meeting analyst. Provide clear, actionable insights from meeting transcriptions."),
            ChatMessage(role="user", content=prompt)
        ]
        
        response = mistral_client.chat(
            model="mistral-large-latest",
            messages=messages,
            temperature=0.3,
            max_tokens=1500
        )
        
        # Extract response content
        llm_response = response.choices[0].message.content.strip()
        
        # Parse JSON response
        try:
            # Try to extract JSON from response
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            json_str = llm_response[start_idx:end_idx]
            
            analysis_data = json.loads(json_str)
            
            # Convert to Pydantic model
            action_items = [
                ActionItem(**item) for item in analysis_data.get("action_items", [])
            ]
            
            # Create enhanced MeetingAnalysis object
            meeting_analysis = MeetingAnalysis(
                summary=analysis_data.get("summary", ""),
                key_points=analysis_data.get("key_points", []),
                action_items=action_items,
                participants=analysis_data.get("participants", []),
                duration=analysis_data.get("duration", ""),
                context_connections=analysis_data.get("context_connections", []),
                meeting_id=meeting_id,
                language=audio_analysis.language if audio_analysis else None,
                confidence_score=audio_analysis.confidence_score if audio_analysis else None,
                speakers=audio_analysis.speakers if audio_analysis else None
            )
            
            # Store meeting in enhanced RAG system
            await rag_system.add_meeting(
                meeting_id=meeting_id,
                transcription=transcription,
                analysis=analysis_data,
                participants=meeting_analysis.participants,
                tags=["auto-generated", "enhanced"]
            )
            
            return meeting_analysis
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            # Fallback: create basic analysis
            return MeetingAnalysis(
                summary="Meeting analysis completed. Please review the transcription for details.",
                key_points=["Key points extracted from meeting"],
                action_items=[],
                participants=[],
                duration="Unknown",
                meeting_id=meeting_id
            )
            
    except Exception as e:
        logger.error(f"Error calling Mistral AI API: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process transcription: {str(e)}")

@app.post("/process-text", response_model=ProcessingResponse)
@limiter.limit("10/minute")
async def process_text_only(request: TextRequest):
    """
    Process text directly with enhanced RAG context integration
    """
    start_time = time.time()
    
    try:
        meeting_analysis = await process_transcription_with_llm(
            request.text,
            enable_context_search=request.enable_context_search
        )
        
        processing_time = time.time() - start_time
        
        return ProcessingResponse(
            success=True,
            message="Text analysis completed successfully with enhanced context",
            data=meeting_analysis,
            processing_time=processing_time
        )
    except Exception as e:
        return ProcessingResponse(
            success=False,
            message="Failed to process text",
            error=str(e)
        )

@app.post("/export-meeting", response_model=ExportResponse)
@limiter.limit("5/minute")
async def export_meeting_data(request: ExportRequest):
    """
    Export meeting data in multiple formats with professional formatting
    """
    try:
        # Get meeting data from RAG system
        meeting_data = await rag_system.get_meeting_by_id(request.meeting_id)
        
        if not meeting_data:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Prepare export data
        export_data = {
            "meeting_id": request.meeting_id,
            "summary": meeting_data.get("metadata", {}).get("summary", ""),
            "key_points": meeting_data.get("metadata", {}).get("key_points", []),
            "action_items": meeting_data.get("metadata", {}).get("action_items", []),
            "participants": meeting_data.get("metadata", {}).get("participants", []),
            "duration": meeting_data.get("metadata", {}).get("duration", ""),
            "timestamp": meeting_data.get("metadata", {}).get("timestamp", ""),
            "language": meeting_data.get("metadata", {}).get("language", "Unknown")
        }
        
        # Export to requested formats
        export_results = {}
        
        for format_type in request.formats:
            if format_type == "pdf":
                export_results["pdf"] = await export_manager.export_meeting_to_pdf(
                    export_data, None
                )
            elif format_type == "excel":
                export_results["excel"] = await export_manager.export_meeting_to_excel(
                    export_data, None
                )
            elif format_type == "csv":
                export_results["csv"] = await export_manager.export_meeting_to_csv(
                    export_data, None
                )
            elif format_type == "json":
                export_results["json"] = await export_manager.export_meeting_to_json(
                    export_data, None
                )
        
        return ExportResponse(
            success=True,
            message=f"Meeting exported successfully in {len(export_results)} format(s)",
            files=export_results
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        return ExportResponse(
            success=False,
            message="Failed to export meeting data",
            error=str(e)
        )

@app.post("/export-all-formats", response_model=ExportResponse)
@limiter.limit("3/minute")
async def export_all_formats(meeting_id: str):
    """
    Export meeting data to all available formats
    """
    try:
        # Get meeting data
        meeting_data = await rag_system.get_meeting_by_id(meeting_id)
        
        if not meeting_data:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Prepare export data
        export_data = {
            "meeting_id": meeting_id,
            "summary": meeting_data.get("metadata", {}).get("summary", ""),
            "key_points": meeting_data.get("metadata", {}).get("key_points", []),
            "action_items": meeting_data.get("metadata", {}).get("action_items", []),
            "participants": meeting_data.get("metadata", {}).get("participants", []),
            "duration": meeting_data.get("metadata", {}).get("duration", ""),
            "timestamp": meeting_data.get("metadata", {}).get("timestamp", ""),
            "language": meeting_data.get("metadata", {}).get("language", "Unknown")
        }
        
        # Export to all formats
        export_results = await export_manager.export_all_formats(export_data)
        
        return ExportResponse(
            success=True,
            message="Meeting exported to all formats successfully",
            files=export_results
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multi-format export failed: {str(e)}")
        return ExportResponse(
            success=False,
            message="Failed to export meeting to all formats",
            error=str(e)
        )

# WebSocket endpoint for real-time transcription
@app.websocket("/ws/transcription/{meeting_id}")
async def websocket_transcription(websocket: WebSocket, meeting_id: str):
    """Real-time transcription WebSocket endpoint"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
            await manager.send_personal_message(
                f"Connected to meeting {meeting_id}",
                websocket
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Enhanced RAG System Endpoints
@app.post("/rag/add-document", response_model=RAGResponse)
@limiter.limit("10/minute")
async def add_document_to_rag(request: DocumentRequest):
    """Add a reference document to the enhanced RAG system"""
    try:
        # Generate document ID
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        
        # Add document to enhanced RAG system
        success = await rag_system.add_document(
            doc_id=doc_id,
            content=request.content,
            title=request.title,
            doc_type=request.doc_type,
            tags=request.tags
        )
        
        if success:
            return RAGResponse(
                success=True,
                message="Document added to enhanced RAG system successfully",
                data={"doc_id": doc_id, "title": request.title}
            )
        else:
            return RAGResponse(
                success=False,
                message="Failed to add document to RAG system",
                error="RAG system error"
            )
            
    except Exception as e:
        return RAGResponse(
            success=False,
            message="Failed to add document",
            error=str(e)
        )

@app.post("/rag/search", response_model=RAGResponse)
@limiter.limit("20/minute")
async def search_rag_context(request: RAGSearchRequest):
    """Search for relevant context using enhanced semantic search"""
    try:
        # Search for relevant context
        context_items = await rag_system.search_relevant_context(
            query=request.query,
            collection=request.collection,
            n_results=request.n_results
        )
        
        # Filter by similarity threshold
        filtered_items = [
            item for item in context_items 
            if item.get("relevance", 0) >= request.similarity_threshold
        ]
        
        return RAGResponse(
            success=True,
            message=f"Found {len(filtered_items)} relevant items above threshold",
            data={
                "query": request.query,
                "collection": request.collection,
                "results": filtered_items,
                "total_found": len(context_items),
                "filtered_count": len(filtered_items),
                "threshold": request.similarity_threshold
            }
        )
        
    except Exception as e:
        return RAGResponse(
            success=False,
            message="Failed to search RAG system",
            error=str(e)
        )

@app.get("/rag/statistics", response_model=RAGResponse)
@limiter.limit("30/minute")
async def get_rag_statistics():
    """Get comprehensive statistics about the enhanced RAG system"""
    try:
        stats = await rag_system.get_meeting_statistics()
        
        return RAGResponse(
            success=True,
            message="Enhanced RAG system statistics retrieved",
            data=stats
        )
        
    except Exception as e:
        return RAGResponse(
            success=False,
            message="Failed to get RAG statistics",
            error=str(e)
        )

# Keep existing endpoints for backward compatibility
@app.post("/text-to-audio", response_model=TextToAudioResponse)
@limiter.limit("10/minute")
async def convert_text_to_audio(request: TextToAudioRequest):
    """Convert text to audio using Google Text-to-Speech"""
    try:
        # Step 1: Validate input
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        if len(request.text) > 5000:  # Limit text length
            raise HTTPException(status_code=400, detail="Text too long. Maximum 5000 characters allowed.")
        
        # Step 2: Generate filename
        if not request.filename:
            unique_id = uuid.uuid4().hex[:8]
            filename = f"audio_{unique_id}.mp3"
        else:
            filename = request.filename
            if not filename.endswith('.mp3'):
                filename += '.mp3'
        
        # Create uploads directory if it doesn't exist
        uploads_dir = "uploads"
        if not os.path.exists(uploads_dir):
            os.makedirs(uploads_dir)
        
        file_path = os.path.join(uploads_dir, filename)
        
        logger.info(f"🎵 Converting text to audio: {filename}")
        logger.info(f"📝 Text length: {len(request.text)} characters")
        logger.info(f"🌍 Language: {request.language}")
        logger.info(f"🐌 Slow speech: {request.slow}")
        
        # Step 3: Convert text to speech
        try:
            tts = gTTS(text=request.text, lang=request.language, slow=request.slow)
            tts.save(file_path)
        except Exception as tts_error:
            logger.error(f"❌ gTTS error: {str(tts_error)}")
            raise HTTPException(status_code=500, detail=f"Text-to-speech conversion failed: {str(tts_error)}")
        
        # Step 4: Get file information
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            logger.info(f"✅ Audio file generated successfully!")
            logger.info(f"📁 File: {file_path}")
            logger.info(f"📊 Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
            
            return TextToAudioResponse(
                success=True,
                message="Text converted to audio successfully",
                audio_file=filename,
                file_size=file_size
            )
        else:
            raise HTTPException(status_code=500, detail="Audio file was not created")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error converting text to audio: {str(e)}")
        return TextToAudioResponse(
            success=False,
            message="Failed to convert text to audio",
            error=str(e)
        )

@app.get("/download-audio/{filename}")
async def download_audio_file(filename: str):
    """Download generated audio file"""
    try:
        # Validate filename
        if not filename or ".." in filename or "/" in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        # Ensure filename has .mp3 extension
        if not filename.endswith('.mp3'):
            filename += '.mp3'
        
        file_path = os.path.join("uploads", filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        # Return file as download
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="audio/mpeg"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading audio file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download audio file: {str(e)}")

@app.delete("/rag/meeting/{meeting_id}", response_model=RAGResponse)
@limiter.limit("10/minute")
async def delete_meeting_from_rag(meeting_id: str):
    """Delete a meeting from the enhanced RAG system"""
    try:
        success = await rag_system.delete_meeting(meeting_id)
        
        if success:
            return RAGResponse(
                success=True,
                message=f"Meeting {meeting_id} deleted from RAG system"
            )
        else:
            return RAGResponse(
                success=False,
                message="Failed to delete meeting from RAG system"
            )
            
    except Exception as e:
        return RAGResponse(
            success=False,
            message="Failed to delete meeting",
            error=str(e)
        )

@app.delete("/rag/document/{doc_id}", response_model=RAGResponse)
@limiter.limit("10/minute")
async def delete_document_from_rag(doc_id: str):
    """Delete a document from the enhanced RAG system"""
    try:
        success = await rag_system.delete_document(doc_id)
        
        if success:
            return RAGResponse(
                success=True,
                message=f"Document {doc_id} deleted from RAG system"
            )
        else:
            return RAGResponse(
                success=False,
                message="Failed to delete document from RAG system"
            )
            
    except Exception as e:
        return RAGResponse(
            success=False,
            message="Failed to delete document",
            error=str(e)
        )

if __name__ == "__main__":
    import uvicorn
    
    # Start the enhanced server
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )
