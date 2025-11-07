import pika, json, time

connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq', credentials=pika.PlainCredentials('root', '123')))
channel = connection.channel()
channel.queue_declare(queue='sms_queue', durable=True)

i = 0
while True:
    message = {"id": i, "to": "+989123456789", "text": f"Test message {i}"}
    channel.basic_publish(exchange='', routing_key='sms_queue', body=json.dumps(message))
    print(f"📤 Sent: {message}")
    i += 1
    time.sleep(5)

