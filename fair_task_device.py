import asyncio
import aio_pika
from app_constants import RabbitMqConnectionParams, SystemLoginAccess
from fastapi import FastAPI

app = FastAPI()


async def on_message(message, consumer_name):
    body = message.body.decode()
    print(f"{consumer_name} Received message: {body}")
    print(f"{consumer_name} Finished processing: {body}")
    await message.ack()  # Acknowledge the message after processing


async def consumer_task(name, task_queue):
    connection = await aio_pika.connect_robust(
        host=RabbitMqConnectionParams.HOST,  # RabbitMQ host
        port=5672,         # Default RabbitMQ port
        login=SystemLoginAccess.USER_NAME,
        password=SystemLoginAccess.PASSWORD
    )
    channel = await connection.channel()
    queue = await channel.declare_queue("e6096f43-3e70-445f-b769-f99c96532bb5.COMMAND", durable=True)

    # Set prefetch_count on the channel
    await channel.set_qos(prefetch_count=1)

    await queue.consume(lambda message: on_message(message, name))


@app.get("/health")
async def health_check():
    return {"status": "OK"}


async def main():
    consumer_names = ["Consumer-1"]
    task_queue = "e6096f43-3e70-445f-b769-f99c96532bb5.COMMAND"

    consumer_tasks = [consumer_task(name, task_queue) for name in consumer_names]
    await asyncio.gather(*consumer_tasks)

if __name__ == "__main__":
    while True:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(main())
    # import uvicorn
    # uvicorn.run(app, host="0.0.0.0", port=8080)
    


# RUN: python3 fair_task_device.py
