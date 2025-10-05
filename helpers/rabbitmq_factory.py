from base64 import b64encode
from datetime import datetime, timedelta
from threading import Thread
import threading
import time
import uuid

import pika

from helpers.rabbitmq_manager import RabMqBlockQueueManager
from models.api_models import ApiResponse
import json

# from aiormq import ProbableAuthenticationError
from models.device_models import Device, DeviceCommand
import asyncio
from app_constants import *
from helpers.exceptions import *
import http.client


def send_device_command(device: Device, command_type:str, command: DeviceCommand):
    command_exchange_name = f"iot_device.{ChannelTypes.COMMAND}"
    command_queue_name = f'{device.group_id}.{device.id}'
    command_route = f'{device.group_id}.{device.id}.{ChannelTypes.COMMAND}'
    if not (device.parent_id == Defaults.DEFAULT_GROUP_ID):
        # route data through primary device
        command_queue_name = f'{device.group_id}.{device.parent_id}'
        command_route = f'{device.group_id}.{device.parent_id}.{device.id}.{str.upper(command_type)}'

    command_dict = command.model_dump()
    payload = json.dumps(command_dict["commands"])

    rmq_channel_manager = RabMqBlockQueueManager(
        connection_url=RabbitMqConnectionParams.HOST,
        username=SystemLoginAccess.USER_NAME,
        password=SystemLoginAccess.PASSWORD,
        exchange_name=command_exchange_name,
        exchange_type='topic',
        confitm_delivery=True)

    rmq_channel_manager.add_queue_and_route(command_queue_name, command_route)

    channel = rmq_channel_manager.get_channel()

    reply_queue = channel.queue_declare(queue='', exclusive=True)
    reply_correlation_id = str(uuid.uuid4())
    # Wait for the response on the reply queue

    def on_reply_message_received(ch, method, properties, body):
        if properties.correlation_id == reply_correlation_id:
            rmq_channel_manager.set_message(key="reply_message_received", message=str(body))

    channel.basic_consume(queue=reply_queue.method.queue, auto_ack=True,
                          on_message_callback=on_reply_message_received)
    
    

    channel.basic_publish(
        exchange=command_exchange_name,
        routing_key=command_route,
        body=payload,
        mandatory=True,
        properties=pika.BasicProperties(content_type='text/plain',
                                        delivery_mode=pika.DeliveryMode.Transient,
                                        reply_to=reply_queue.method.queue,
                                        correlation_id=reply_correlation_id))
    

    
    stop_event = threading.Event()
    def consume_responses(stopping_event):
        if stopping_event.is_set():
            channel.stop_consuming()
        else:
            channel.start_consuming()
    
    # if ack is required, start consuming
    if command.command_ack:
        t = Thread(target=consume_responses, daemon=True, args=(stop_event,))
        t.start()
        time.sleep(5)
        stop_event.set()

        if rmq_channel_manager.get_message(key="reply_message_received") is None:
            return ApiResponse(status="ack-error",
                            message="error: message sent but confirmation not received. Device may be offline",
                            status_code=404)
        return ApiResponse(status="success", message=rmq_channel_manager.get_message(key="reply_message_received"), status_code=201)
    
    
    return ApiResponse(status="success", message="payload sent", status_code=200)


def delete_device_from_rabbitmq_user(username):
    delete_rabbitmq_user(username=username)


def delete_rabbitmq_user(username):
    conn = http.client.HTTPConnection(host=RabbitMqConnectionParams.HOST,
                                      port=RabbitMqConnectionParams.PORT)
    # Encode the username and password for basic authentication
    auth = b64encode(f"{SystemLoginAccess.USER_NAME}:{SystemLoginAccess.PASSWORD}".encode(
        "utf-8")).decode("utf-8")
    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json"
    }
    conn.request("DELETE", f"/api/users/{username}", headers=headers)
    response = conn.getresponse()
    data = response.read()

    if response.status == 404 or (response.status >= 200 and response.status < 210):
        return
    else:
        print(f"Error setting permissions: {data.decode('utf-8')}")
        raise UNKNOWN_EXCEPTION


def create_rabbitmq_user(username, password):
    conn = http.client.HTTPConnection(host=RabbitMqConnectionParams.HOST,
                                      port=RabbitMqConnectionParams.PORT)
    payload = json.dumps({
        "name": username,
        "password": password,
        "tags": ""
    })

    # Encode the username and password for basic authentication
    auth = b64encode(f"{SystemLoginAccess.USER_NAME}:{SystemLoginAccess.PASSWORD}".encode(
        "utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json"
    }

    conn.request("PUT", f"/api/users/{username}", payload, headers)
    res = conn.getresponse()
    data = res.read()

    if res.status >= 200 and res.status < 210:
        return
    else:
        print(f"Error setting permissions: {data.decode('utf-8')}")
        raise UNKNOWN_EXCEPTION


def permit_rabbitmq_user(username):
    conn = http.client.HTTPConnection(host=RabbitMqConnectionParams.HOST,
                                      port=RabbitMqConnectionParams.PORT)

    vhost = "/"  # vhost = "/" or encoded "%2F"

    payload = json.dumps({
        "user": username,
        "vhost": vhost,
        "configure": ".*",
        "write": ".*",
        "read": ".*"
    })

    # Encode the username and password for basic authentication
    auth = b64encode(f"{SystemLoginAccess.USER_NAME}:{SystemLoginAccess.PASSWORD}".encode(
        "utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json"
    }

    conn.request("PUT", f"/api/permissions/%2F/{username}", payload, headers)
    res = conn.getresponse()
    data = res.read()

    if res.status >= 200 and res.status < 210:
        return
    else:
        print(f"Error setting permissions: {data.decode('utf-8')}")
        raise UNKNOWN_EXCEPTION
