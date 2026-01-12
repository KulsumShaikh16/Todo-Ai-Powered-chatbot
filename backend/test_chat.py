import httpx
import asyncio
from sqlmodel import Session, select
from db import engine
from models import User

async def test_chat():
    # 1. Fetch a valid user_id from DB using the existing engine
    with Session(engine) as session:
        statement = select(User).limit(1)
        user = session.exec(statement).first()
        if not user:
            print("No users found in database. Run reset_schema.py first.")
            return
        user_id = user.id
        print(f"Using user_id: {user_id}")

    url = f"http://127.0.0.1:8000/api/chat/{user_id}"
    payload = {
        "message": "Hello! Show me my tasks."
    }
    
    print(f"Sending message to {url}...")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print(f"Response: {response.json()}")
            else:
                print(f"Error Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat())
