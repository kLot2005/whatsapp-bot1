# app/routers/whatsapp.py

from fastapi import APIRouter, Request
from app.core.menedger import dialog_menedger

router = APIRouter()

VERIFY_TOKEN = "danil2004"  # любой секретный текст

@router.get("/whatsapp")
async def verify(request: Request):
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == VERIFY_TOKEN:
        return int(params.get("hub.challenge"))
    return "Verification failed"

@router.post("/whatsapp")
async def webhook(request: Request):
    data = await request.json()
    print("Получено сообщение:", data)

    try:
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
                            message_text = message['button']['text']  # кнопочные ответы
                        else:
                            print("Получен не текстовый тип сообщения.")

                        if from_number and message_text:
                            print(f"Сообщение от {from_number}: {message_text}")
                            await dialog_menedger(from_number, message_text)
                        else:
                            print("Нет текста или номера в сообщении")

    except Exception as e:
        print(f"❌ Ошибка при обработке webhook: {e}")

    return {"status": "ok"}
