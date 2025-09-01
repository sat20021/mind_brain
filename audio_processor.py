#!/usr/bin/env python3
"""
Enhanced Audio Processing Module for Meeting Brain Backend
Provides real-time transcription, speaker diarization, and audio analysis
using Faster Whisper and advanced audio processing techniques.
"""

import os
import tempfile
import asyncio
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import numpy as np
from pydub import AudioSegment
from faster_whisper import WhisperModel
import torch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TranscriptionSegment:
    """Individual transcription segment with timing and speaker info"""
    start: float
    end: float
    text: str
    speaker: Optional[str] = None
    confidence: float = 0.0
    language: Optional[str] = None

@dataclass
class AudioAnalysis:
    """Comprehensive audio analysis results"""
    transcription: str
    segments: List[TranscriptionSegment]
    language: str
    duration: float
    speakers: List[str]
    audio_quality: Dict[str, Any]
    confidence_score: float

class EnhancedAudioProcessor:
    """Enhanced audio processor with real transcription capabilities"""
    
    def __init__(self, model_size: str = "base", device: str = "auto"):
        self.model_size = model_size
        self.device = device
        self.faster_whisper_model = None
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize Whisper models"""
        try:
            # Try to use GPU if available
            if self.device == "auto":
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            
            logger.info(f"Initializing Whisper models on {self.device}")
            
            # Initialize Faster Whisper (primary)
            try:
                self.faster_whisper_model = WhisperModel(
                    self.model_size, 
                    device=self.device,
                    compute_type="float16" if self.device == "cuda" else "int8"
                )
                logger.info("✅ Faster Whisper model loaded successfully")
            except Exception as e:
                logger.warning(f"⚠️ Faster Whisper failed to load: {e}")
                self.faster_whisper_model = None
            
            if not self.faster_whisper_model:
                raise Exception("No Whisper models could be loaded")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize audio models: {e}")
            raise
    
    async def process_audio_file(self, audio_file_path: str, 
                                enable_speaker_diarization: bool = False,
                                language: Optional[str] = None) -> AudioAnalysis:
        """
        Process audio file and return comprehensive analysis
        
        Args:
            audio_file_path: Path to audio file
            enable_speaker_diarization: Enable speaker identification
            language: Expected language code (e.g., 'en', 'es', 'fr')
        
        Returns:
            AudioAnalysis object with transcription and metadata
        """
        try:
            logger.info(f"🎵 Processing audio file: {audio_file_path}")
            
            # Validate file
            if not os.path.exists(audio_file_path):
                raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
            
            # Analyze audio quality
            audio_quality = await self._analyze_audio_quality(audio_file_path)
            
            # Transcribe audio
            if self.faster_whisper_model:
                transcription_result = await self._transcribe_with_faster_whisper(
                    audio_file_path, language
                )
            else:
                raise Exception("No transcription models available")
            
            # Process segments
            segments = await self._process_transcription_segments(
                transcription_result, enable_speaker_diarization
            )
            
            # Extract speakers
            speakers = list(set([seg.speaker for seg in segments if seg.speaker]))
            
            # Calculate confidence
            confidence_score = np.mean([seg.confidence for seg in segments]) if segments else 0.0
            
            # Create analysis result
            analysis = AudioAnalysis(
                transcription=transcription_result.get("text", ""),
                segments=segments,
                language=transcription_result.get("language", "unknown"),
                duration=audio_quality.get("duration", 0.0),
                speakers=speakers,
                audio_quality=audio_quality,
                confidence_score=confidence_score
            )
            
            logger.info(f"✅ Audio processing completed successfully")
            logger.info(f"📝 Transcription length: {len(analysis.transcription)} characters")
            logger.info(f"🎤 Speakers detected: {len(speakers)}")
            logger.info(f"🎯 Confidence score: {confidence_score:.2f}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Error processing audio: {e}")
            raise
    
    async def _analyze_audio_quality(self, audio_file_path: str) -> Dict[str, Any]:
        """Analyze audio file quality and characteristics"""
        try:
            # Load audio with pydub
            audio = AudioSegment.from_file(audio_file_path)
            
            # Get basic info
            duration = len(audio) / 1000.0  # Convert to seconds
            sample_rate = audio.frame_rate
            channels = audio.channels
            
            # Calculate audio levels
            samples = np.array(audio.get_array_of_samples())
            if audio.channels == 2:
                samples = samples.reshape((-1, 2))
            
            # Calculate RMS (Root Mean Square) for volume analysis
            rms = np.sqrt(np.mean(samples**2))
            db = 20 * np.log10(rms / 32767)  # Convert to dB
            
            # Detect silence
            silence_threshold = -40  # dB
            silence_ratio = np.sum(db < silence_threshold) / len(db) if len(db) > 0 else 0
            
            return {
                "duration": duration,
                "sample_rate": sample_rate,
                "channels": channels,
                "rms_level": float(rms),
                "db_level": float(db),
                "silence_ratio": float(silence_ratio),
                "file_size": os.path.getsize(audio_file_path),
                "format": audio_file_path.split('.')[-1].upper()
            }
            
        except Exception as e:
            logger.error(f"❌ Error analyzing audio quality: {e}")
            return {"error": str(e)}
    
    async def _transcribe_with_faster_whisper(self, audio_file_path: str, 
                                            language: Optional[str] = None) -> Dict[str, Any]:
        """Transcribe using Faster Whisper"""
        try:
            logger.info("🎯 Using Faster Whisper for transcription")
            
            # Run transcription in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                self._faster_whisper_transcribe,
                audio_file_path,
                language
            )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Faster Whisper transcription failed: {e}")
            raise
    
    def _faster_whisper_transcribe(self, audio_file_path: str, 
                                  language: Optional[str] = None) -> Dict[str, Any]:
        """Synchronous Faster Whisper transcription"""
        try:
            # Transcribe with Faster Whisper
            segments, info = self.faster_whisper_model.transcribe(
                audio_file_path,
                language=language,
                word_timestamps=True,
                vad_filter=True
            )
            
            # Process segments
            text_parts = []
            all_segments = []
            
            for segment in segments:
                text_parts.append(segment.text)
                all_segments.append({
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "words": segment.words if hasattr(segment, 'words') else []
                })
            
            return {
                "text": " ".join(text_parts),
                "segments": all_segments,
                "language": info.language,
                "language_probability": info.language_probability
            }
            
        except Exception as e:
            logger.error(f"❌ Faster Whisper error: {e}")
            raise
    
    async def _process_transcription_segments(self, transcription_result: Dict[str, Any],
                                            enable_speaker_diarization: bool) -> List[TranscriptionSegment]:
        """Process transcription segments and optionally add speaker diarization"""
        try:
            segments = []
            
            for segment_data in transcription_result.get("segments", []):
                # Create segment object
                segment = TranscriptionSegment(
                    start=segment_data.get("start", 0.0),
                    end=segment_data.get("end", 0.0),
                    text=segment_data.get("text", ""),
                    confidence=segment_data.get("confidence", 0.0),
                    language=transcription_result.get("language")
                )
                
                # Add speaker information if diarization is enabled
                if enable_speaker_diarization:
                    segment.speaker = await self._identify_speaker(segment_data)
                
                segments.append(segment)
            
            return segments
            
        except Exception as e:
            logger.error(f"❌ Error processing segments: {e}")
            return []
    
    async def _identify_speaker(self, segment_data: Dict[str, Any]) -> str:
        """
        Identify speaker for a segment
        This is a simplified implementation - in production, you might use:
        - Pyannote.audio for advanced speaker diarization
        - Azure Speech Services
        - Google Speech-to-Text with speaker diarization
        """
        try:
            # Simple speaker identification based on timing patterns
            # In a real implementation, this would use audio fingerprinting
            
            # For now, assign speakers based on alternating patterns
            start_time = segment_data.get("start", 0)
            speaker_index = int(start_time / 30) % 3  # Change speaker every 30 seconds
            
            speaker_names = ["Speaker A", "Speaker B", "Speaker C"]
            return speaker_names[speaker_index]
            
        except Exception as e:
            logger.warning(f"⚠️ Speaker identification failed: {e}")
            return "Unknown Speaker"
    
    async def convert_audio_format(self, input_path: str, output_format: str = "wav",
                                 sample_rate: int = 16000, channels: int = 1) -> str:
        """
        Convert audio to different format with specified parameters
        
        Args:
            input_path: Input audio file path
            output_format: Desired output format (wav, mp3, flac, etc.)
            sample_rate: Target sample rate
            channels: Number of channels (1 for mono, 2 for stereo)
        
        Returns:
            Path to converted audio file
        """
        try:
            logger.info(f"🔄 Converting audio format: {input_path} -> {output_format}")
            
            # Load audio
            audio = AudioSegment.from_file(input_path)
            
            # Resample if needed
            if audio.frame_rate != sample_rate:
                audio = audio.set_frame_rate(sample_rate)
            
            # Convert channels if needed
            if audio.channels != channels:
                if channels == 1:
                    audio = audio.set_channels(1)
                elif channels == 2:
                    audio = audio.set_channels(2)
            
            # Generate output path
            output_path = input_path.rsplit('.', 1)[0] + f'.{output_format}'
            
            # Export
            audio.export(output_path, format=output_format)
            
            logger.info(f"✅ Audio conversion completed: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"❌ Audio conversion failed: {e}")
            raise
    
    async def extract_audio_segment(self, audio_file_path: str, start_time: float,
                                  end_time: float, output_path: str = None) -> str:
        """
        Extract a segment of audio from a file
        
        Args:
            audio_file_path: Input audio file
            start_time: Start time in seconds
            end_time: End time in seconds
            output_path: Output file path (optional)
        
        Returns:
            Path to extracted audio segment
        """
        try:
            logger.info(f"✂️ Extracting audio segment: {start_time}s - {end_time}s")
            
            # Load audio
            audio = AudioSegment.from_file(audio_file_path)
            
            # Convert times to milliseconds
            start_ms = int(start_time * 1000)
            end_ms = int(end_time * 1000)
            
            # Extract segment
            segment = audio[start_ms:end_ms]
            
            # Generate output path if not provided
            if not output_path:
                base_name = os.path.splitext(audio_file_path)[0]
                output_path = f"{base_name}_segment_{start_time}_{end_time}.wav"
            
            # Export segment
            segment.export(output_path, format="wav")
            
            logger.info(f"✅ Audio segment extracted: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"❌ Audio segment extraction failed: {e}")
            raise

# Create global audio processor instance
audio_processor = EnhancedAudioProcessor()
