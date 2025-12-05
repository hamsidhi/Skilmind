# backend/test_imports.py
# Comprehensive test script to verify all imports work

import sys

def test_imports():
    """Test all critical imports"""
    
    tests = [
        ("config", lambda: __import__('backend.config')),
        ("database_connection", lambda: __import__('backend.database_connection')),
        ("embedder", lambda: __import__('backend.rag.embedder')),
        ("chroma_manager", lambda: __import__('backend.rag.chroma_manager')),
        ("agent1_classifier", lambda: __import__('backend.agents.agent1_classifier')),
        ("agent2_generator", lambda: __import__('backend.agents.agent2_generator')),
        ("pipeline_orchestrator", lambda: __import__('backend.services.pipeline_orchestrator')),
        ("tts_service", lambda: __import__('backend.services.tts_service')),
        ("users_router", lambda: __import__('backend.routers.users')),
        ("personas_router", lambda: __import__('backend.routers.personas')),
        ("curricula_router", lambda: __import__('backend.routers.curricula')),
        ("tts_router", lambda: __import__('backend.routers.tts')),
        ("health_router", lambda: __import__('backend.routers.health')),
        ("app", lambda: __import__('backend.app')),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        try:
            test_func()
            print(f"✅ {test_name:30} - PASS")
            passed += 1
        except Exception as e:
            print(f"❌ {test_name:30} - FAIL: {str(e)}")
            failed += 1

    print(f"\n{'='*60}")
    print(f"Results: {passed} passed, {failed} failed")
    print(f"{'='*60}")

    if failed == 0:
        print("🎉 All tests passed! Your system is ready to go!")
        return True
    else:
        print("⚠️  Some tests failed. Review the errors above.")
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
