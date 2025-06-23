import httpx
import asyncio
from app.config import META_ACCESS_TOKEN, META_PHONE_NUMBER_ID
from app.logger_config import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from aiolimiter import AsyncLimiter

# Ограничитель скорости: 1 сообщение в секунду
limiter = AsyncLimiter(1, 1)

RETRY_BASE_DELAY = 1
MAX_RETRIES = 5
TIMEOUT = 10.0

def normalize_phone(phone: str) -> str:
    phone = phone.strip().replace(" ", "").replace("(", "").replace(")", "").replace("-", "")
    if phone.startswith("+7"):
        phone = "7" + phone[2:]
    elif phone.startswith("8"):
        phone = "7" + phone[1:]
    elif phone.startswith("+"):
        phone = phone[1:]  # убираем любой другой "+"
    return phone

class TwilioAPIError(Exception):
    """Оставляем старое название, чтобы ничего не менять в проекте"""
    pass

@retry(
    stop=stop_after_attempt(MAX_RETRIES),
    wait=wait_exponential(multiplier=RETRY_BASE_DELAY, min=RETRY_BASE_DELAY, max=30),
    retry=retry_if_exception_type((httpx.RequestError, TwilioAPIError)),
    reraise=True
)
async def send_whatsapp_response(to_number: str, message: str) -> bool:
    to_number = normalize_phone(to_number)

    # 🔧 Специальная временная обработка для Sandbox Meta (тестовый костыль)
    if to_number == "77071214296":
        to_number = "787071214296"

    async with limiter:
        url = f"https://graph.facebook.com/v18.0/{META_PHONE_NUMBER_ID}/messages"
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": message}
        }

        headers = {
            "Authorization": f"Bearer {META_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=payload
                )

                if response.status_code in (200, 201):
                    message_id = response.json().get("messages", [{}])[0].get("id", "unknown")
                    logger.info(f"[META][{to_number}] Сообщение отправлено. ID: {message_id}")
                    return True

                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'No error message')
                error_code = error_data.get('error', {}).get('code', 'unknown')

                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 1))
                    logger.warning(f"[META][{to_number}] Rate limit. Retry after {retry_after}s")
                    await asyncio.sleep(retry_after)
                    raise TwilioAPIError("Rate limit exceeded")

                logger.error(f"[META][{to_number}] Ошибка {error_code}: {error_msg}")
                raise TwilioAPIError(f"Meta API error: {error_code} - {error_msg}")

        except httpx.RequestError as e:
            logger.error(f"[META][{to_number}] Сетевая ошибка: {str(e)}")
            raise
        except Exception as e:
            logger.exception(f"[META][{to_number}] Неожиданная ошибка: {str(e)}")
            raise TwilioAPIError(str(e))

    return False
