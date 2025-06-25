import asyncio
import json
import os
import httpx
from datetime import datetime
from app.db.redis_client import redis_client
from app.db.database import save_message
from app.logger_config import logger
from app.db.database import connect_db, disconnect_db

API_KEY = os.getenv("DEEPSEEK_API_KEY")
API_URL = os.getenv("OPENAI_API_BASE", "https://api.deepseek.com")

# Функция генерации ответа через DeepSeek GPT
async def generate_reply(phone, message, prompt):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": message}
        ]
    }

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(f"{API_URL}/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']


async def gpt_worker():
    logger.info("🚀 GPT worker запущен и ожидает задачи...")
    while True:
        try:
            task_json = await redis_client.blpop("gpt_generation_queue", timeout=0)
            task = json.loads(task_json[1])

            phone = task["phone"]
            message = task["message"]
            prompt = task["prompt"]
            postfix = task.get("postfix", "")

            logger.info(f"[{phone}] - Начал генерацию GPT")

            start_time = datetime.now()
            reply = await generate_reply(phone, message, prompt)
            exec_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"[{phone}] - GPT сгенерировал ответ за {exec_time:.2f} сек")

            if not reply or len(reply.strip()) < 10:
                logger.warning(f"[{phone}] - GPT сгенерировал пустой или слишком короткий ответ.")
                reply = "Извините, возникла ошибка генерации ответа. Пожалуйста, попробуйте позже."

            # Добавляем postfix, если есть
            if postfix:
                reply = f"{reply.strip()}\n\n{postfix}"

            await save_message(phone, reply, role="assistant")
            logger.info(f"[{phone}] - Ответ GPT сохранён в базу")

            await redis_client.rpush("send_message_queue", json.dumps({
                "phone": phone,
                "text": reply
            }))
            logger.info(f"[{phone}] - Ответ добавлен в очередь send_message_queue")

        except Exception as e:
            logger.exception(f"❌ Ошибка при обработке задачи GPT worker: {e}")
            await asyncio.sleep(1)


async def start():
    await connect_db()
    logger.info("✅ Подключено к базе данных")
    
    await gpt_worker()

    await disconnect_db()
    logger.info("✅ Соединение с базой закрыто")

if __name__ == "__main__":
    try:
        asyncio.run(start())
    except KeyboardInterrupt:
        logger.info("GPT Worker остановлен пользователем")
