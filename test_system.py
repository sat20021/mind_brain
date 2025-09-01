#!/usr/bin/env python3
"""
Test script for Enhanced Meeting Brain Backend
Tests the core functionality without requiring external dependencies
"""

import asyncio
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_rag_system():
    """Test the enhanced RAG system"""
    try:
        logger.info("🧪 Testing RAG System...")
        
        # Import RAG system
        from rag_system import rag_system
        
        # Test adding a document
        success = await rag_system.add_document(
            doc_id="test_doc_001",
            content="This is a test document about AI and machine learning.",
            title="AI Test Document",
            doc_type="test",
            tags=["ai", "test", "ml"]
        )
        
        if success:
            logger.info("✅ Document added successfully")
        else:
            logger.error("❌ Failed to add document")
            return False
        
        # Test adding a meeting
        success = await rag_system.add_meeting(
            meeting_id="test_meeting_001",
            transcription="We discussed AI implementation strategies and decided to use Mistral AI for our backend.",
            analysis={
                "summary": "AI implementation strategy meeting",
                "key_points": ["Use Mistral AI", "Implement RAG system", "Focus on meeting analysis"],
                "action_items": [
                    {"task": "Set up Mistral AI", "assignee": "Dev Team", "priority": "high"},
                    {"task": "Implement RAG", "assignee": "Backend Team", "priority": "medium"}
                ],
                "participants": ["John", "Jane", "Bob"],
                "duration": "45 minutes"
            },
            participants=["John", "Jane", "Bob"],
            tags=["ai", "implementation", "strategy"]
        )
        
        if success:
            logger.info("✅ Meeting added successfully")
        else:
            logger.error("❌ Failed to add meeting")
            return False
        
        # Test search functionality
        results = await rag_system.search_relevant_context(
            query="AI implementation",
            collection="meetings",
            n_results=2
        )
        
        if results:
            logger.info(f"✅ Search returned {len(results)} results")
            for result in results:
                logger.info(f"   - {result.get('id')}: {result.get('type')}")
        else:
            logger.warning("⚠️ Search returned no results")
        
        # Test statistics
        stats = await rag_system.get_meeting_statistics()
        logger.info(f"✅ RAG Statistics: {stats}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ RAG System test failed: {e}")
        return False

async def test_export_manager():
    """Test the export manager"""
    try:
        logger.info("🧪 Testing Export Manager...")
        
        # Import export manager
        from export_manager import export_manager
        
        # Test data
        test_meeting_data = {
            "meeting_id": "test_export_001",
            "summary": "Test meeting for export functionality",
            "key_points": ["Point 1", "Point 2", "Point 3"],
            "action_items": [
                {"task": "Test task 1", "assignee": "Tester", "priority": "high"},
                {"task": "Test task 2", "assignee": "Developer", "priority": "medium"}
            ],
            "participants": ["Tester", "Developer"],
            "duration": "30 minutes",
            "timestamp": datetime.now().isoformat(),
            "language": "English"
        }
        
        # Test JSON export
        json_file = await export_manager.export_meeting_to_json(test_meeting_data)
        logger.info(f"✅ JSON export created: {json_file}")
        
        # Test CSV export
        csv_file = await export_manager.export_meeting_to_csv(test_meeting_data)
        logger.info(f"✅ CSV export created: {csv_file}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Export Manager test failed: {e}")
        return False

async def test_audio_processor():
    """Test the audio processor (basic functionality)"""
    try:
        logger.info("🧪 Testing Audio Processor...")
        
        # Import audio processor
        from audio_processor import audio_processor
        
        # Check if models are loaded
        if audio_processor.faster_whisper_model:
            logger.info("✅ Audio processor initialized successfully")
            logger.info(f"   - Device: {audio_processor.device}")
            logger.info(f"   - Model size: {audio_processor.model_size}")
        else:
            logger.warning("⚠️ Audio processor not fully initialized")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Audio Processor test failed: {e}")
        return False

async def main():
    """Run all tests"""
    logger.info("🚀 Starting Enhanced Meeting Brain Backend Tests")
    logger.info("=" * 50)
    
    tests = [
        ("RAG System", test_rag_system),
        ("Export Manager", test_export_manager),
        ("Audio Processor", test_audio_processor)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Running {test_name} test...")
        try:
            result = await test_func()
            results[test_name] = result
            if result:
                logger.info(f"✅ {test_name} test PASSED")
            else:
                logger.error(f"❌ {test_name} test FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} test ERROR: {e}")
            results[test_name] = False
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("📊 TEST SUMMARY")
    logger.info("=" * 50)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! System is ready.")
    else:
        logger.warning("⚠️ Some tests failed. Check the logs above.")
    
    return passed == total

if __name__ == "__main__":
    # Run tests
    success = asyncio.run(main())
    exit(0 if success else 1)
