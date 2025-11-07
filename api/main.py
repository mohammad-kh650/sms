from fastapi import FastAPI
from pydantic import BaseModel
import pika, json, logging

app = FastAPI()

# تنظیم لاگر برای دیدن لاگ‌ها در ترمینال
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class Message(BaseModel):
    to: str
    text: str

def get_channel():
    """اتصال به RabbitMQ"""
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host="172.18.0.4",
                credentials=pika.PlainCredentials("root", "123")
            )
        )
        channel = connection.channel()
        channel.queue_declare(queue="sms_queue", durable=True)
        return connection, channel
    except Exception as e:
        logging.error(f"❌ خطا در اتصال به RabbitMQ: {e}")
        raise

@app.post("/send")
def send_sms(msg: Message):
    """ارسال پیام جدید به صف از طریق JSON body"""
    try:
        connection, channel = get_channel()

        message = {"to": msg.to, "text": msg.text}
        channel.basic_publish(
            exchange="",
            routing_key="sms_queue",
            body=json.dumps(message)
        )

        logging.info(f"📤 پیام ارسال شد: {message}")

        connection.close()
        return {"status": "ok", "message": "پیام به صف ارسال شد", "data": message}

    except Exception as e:
        logging.error(f"❌ خطا در ارسال پیام: {e}")
        return {"status": "error", "error": str(e)}

