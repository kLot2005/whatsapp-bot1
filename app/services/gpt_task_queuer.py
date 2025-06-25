import json
from app.db.redis_client import redis_client

async def queue_gpt_task(phone: str, message: str, prompt: str, postfix: str = ""):
    task = {
        "phone": phone,
        "message": message,
        "prompt": prompt,
        "postfix": postfix
    }
    await redis_client.rpush("gpt_generation_queue", json.dumps(task))
