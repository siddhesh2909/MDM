from datetime import datetime
import uuid
from models.ws_models import WsResponse, WsResponseData
from helpers.permissions import has_access
from helpers.ws_factory import get_connection, get_ws_channels, handle_message, subscribe_to_channel, unsubscribe_from_channel
from helpers.user_helper import get_user_email, get_user_info_by_email
from fastapi import APIRouter
from app_constants import *
from fastapi import FastAPI, WebSocket, Depends
from fastapi.security import OAuth2PasswordBearer
import jwt

app = FastAPI()


router = APIRouter(
    prefix="",
    tags=["Web Socket Controller"]
)

# Define a WebSocket route with authentication


@router.websocket("/ws/{token}")
async def websocket_endpoint(websocket: WebSocket, token: str):
    is_router_token = True if token[:14] == Keys.ROUTER_KEY_BASE and token == Keys.ROUTER_KEY_BASE + Keys.WS_API_KEY else False

    user_info = None

    if is_router_token:
        user_info = get_user_info_by_email(DefaultRouterUser.EMAIL)
    else:
        user_info = get_user_info_by_email(get_user_email(token))

    # Allow access to socket
    access = has_access(access_types=[AccessTypes.ADMIN, AccessTypes.VIEWER,
                                      AccessTypes.DEVICE_ROUTER],
                                      groupId=Defaults.DEFAULT_GROUP_ID,
                                      user=user_info, throw_exception=False)
    if access == False:
        websocket.close()
        return
    
    await websocket.accept()
    server_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')

    try:
        while True:
            data = await websocket.receive_text()
            # Check if the received data is in the format "subscribe:channel_name"
            if data.startswith("subscribe:"):
                # Acknoledge subscribe
                channel_name = data.split(":")[1]
                subscribe_to_channel(channel_name=channel_name, user=user_info.email, connection=websocket)
                response_message = WsResponse(
                    id=str(uuid.uuid4()),
                    time=server_time,
                    sender=SenderTypes.SERVER,
                    channel=channel_name,
                    type=data.split(":")[0])
                await websocket.send_text(response_message.model_dump_json())

            elif data.startswith("unsubscribe:"):
                # Acknoledge unsubscribe
                channel_name = data.split(":")[1]
                unsubscribe_from_channel(channel_name, user_info.email)
                response_message = WsResponse(
                    id=str(uuid.uuid4()),
                    time=server_time,
                    sender=SenderTypes.SERVER,
                    channel=channel_name,
                    type=data.split(":")[0])
                await websocket.send_text(response_message.model_dump_json())

            else:
                # Allow access to socket
                access = has_access(access_types=[AccessTypes.ADMIN,
                                                  AccessTypes.DEVICE_ROUTER],
                                    groupId=Defaults.DEFAULT_GROUP_ID,
                                    user=user_info, throw_exception=False)
                
                # For now, only ADMIN and DEVICE_ROUTER can send messages over ws
                if access == False:
                    return
                
                # Send the message to the channel if it starts with "channel_name:"
                message_id = str(uuid.uuid4())
                for channel_name, subscribers in get_ws_channels().items():
                    if data.startswith(f"{channel_name}:"):
                        data_to_send = data.split(":|")  # [channel:type:payload]
                        for subscriber, ws_connection in subscribers.items():
                            if subscriber != user_info.email:
                                response_message = WsResponse(
                                    id=message_id,
                                    sender=SenderTypes.DEVICE_ROUTER,
                                    channel=channel_name,
                                    type=data_to_send[1],
                                    data=WsResponseData(payload=data_to_send[2]))
                                await ws_connection.send_text(response_message.model_dump_json())
                            else:
                                handle_message(channel_name,
                                               user_info.email,
                                               data[len(channel_name) + 1:])
                                
    except Exception as e:
        # Handle exceptions and remove the user from subscribed channels
        print(f'error: {str(e)}')
        raise e