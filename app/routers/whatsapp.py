from fastapi import APIRouter, Request
from app.core.menedger import dialog_menedger
from app.config import VERIFY_TOKEN
from app.logger_config import logger

router = APIRouter()

@router.get("/whatsapp")
async def verify(request: Request):
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == VERIFY_TOKEN:
        return int(params.get("hub.challenge"))
    return "Verification failed"

@router.post("/whatsapp")
async def webhook(request: Request):
    try:
        data = await request.json()
        entry_list = data.get('entry', [])
        for entry in entry_list:
            changes = entry.get('changes', [])
            for change in changes:
                value = change.get('value', {})
                messages = value.get('messages', [])
                
                if messages:
                    for message in messages:
                        from_number = message.get('from')
                        message_text = None

                        if 'text' in message:
                            message_text = message['text']['body']
                        elif 'button' in message:
                            message_text = message['button']['text']
                        else:
                            logger.info(f"[{from_number}] - Получен не текстовый тип сообщения.")

                        if from_number and message_text:
                            logger.info(f"[{from_number}] - Получено сообщение: {message_text}")
                            await dialog_menedger(from_number, message_text)
                        else:
                            logger.warning(f"[{from_number}] - Нет текста или номера в сообщении")

    except Exception as e:
        logger.exception(f"❌ Ошибка при обработке webhook: {e}")

    return {"status": "ok"}
