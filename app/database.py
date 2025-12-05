from pymongo import MongoClient
from app.config import settings

client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[settings.DB_NAME]

news_collection = db["news_articles"]

try:
    # The ismaster command is a lightweight way to confirm a connection
    client.admin.command('ismaster')
    print("✅ Successfully connected to MongoDB.")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")