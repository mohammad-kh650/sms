import pika, json, time, mysql.connector

while True:
    try:
        db = mysql.connector.connect(
            host="mysql",
            user="root",
            password="123",
            database="sms_service"
        )
        break
    except:
        print("⏳ Waiting for MySQL...")
        time.sleep(5)

cursor = db.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    receiver VARCHAR(20),
    text VARCHAR(255),
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
db.commit()

connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq', credentials=pika.PlainCredentials('root', '123')))
channel = connection.channel()
channel.queue_declare(queue='sms_queue', durable=True)

def callback(ch, method, properties, body):
    msg = json.loads(body)
    cursor.execute("INSERT INTO messages (receiver, text, status) VALUES (%s, %s, %s)", 
                   (msg["to"], msg["text"], "received"))
    db.commit()
    print(f"📥 Received and saved: {msg}")

channel.basic_consume(queue='sms_queue', on_message_callback=callback, auto_ack=True)
print("✅ Waiting for messages...")
channel.start_consuming()

