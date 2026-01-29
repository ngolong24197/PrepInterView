# test.py
print("Testing service imports...\n")

from services.auth_service import AuthService
from services.profile_service import ProfileService
from services.question_service import QuestionService
from services.practice_service import PracticeService
from services.rag_service import RAGService

print("✅ AuthService imported")
print("✅ ProfileService imported")
print("✅ QuestionService imported")
print("✅ PracticeService imported")
print("✅ RAGService imported")

print("\n✅ All services imported successfully!")

# Test password hashing
hashed = AuthService.hash_password("test123")
print(f"\n✅ Password hashing works: {hashed[:30]}...")

verified = AuthService.verify_password("test123", hashed)
print(f"✅ Password verification works: {verified}")
