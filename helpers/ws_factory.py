from helpers.exceptions import WsSendError
from fastapi.security import OAuth2PasswordBearer
from fastapi import WebSocket


# Define a dictionary to keep track of channels and their subscribers
ws_channel_dict = {

}


def get_ws_channels()-> dict[str, WebSocket]:
    return ws_channel_dict

# Function to add a user to a channel
def subscribe_to_channel(channel_name: str, user: str, connection: WebSocket):
    if not (channel_name in ws_channel_dict):
        ws_channel_dict[channel_name] = {}

    ws_channel_dict[channel_name][user] = connection
    print(f"{user} subscribed to channel {channel_name}")

# Function to remove a user from a channel
def unsubscribe_from_channel(channel_name: str, user:str):
    if channel_name in ws_channel_dict:
        ws_channel_dict[channel_name]
        if user in ws_channel_dict[channel_name]:
            del ws_channel_dict[channel_name][user]
        print(f"{user} unsubscribed from channel {channel_name}")

# Function to handle messages in a channel
def handle_message(channel_name:str, user:str, message:str):
    # You can implement your custom logic here to handle messages in a channel
    print(f"Message received in channel {channel_name} from user {user}: {message}")

# # Function to save active websocket connections
# def save_connection(user:str, connection: WebSocket):
#     # Initialize user if not exist
#     ws_connections[user] = connection
#     print(f"{user} connection saved")

# Get websocket connection for a user
def get_connection(channel_name:str, user:str):
    # Save the connection
    print(f"{user} get connection")
    if channel_name in ws_channel_dict:
        ws_channel_dict[channel_name]
        if user in ws_channel_dict[channel_name]:
            return ws_channel_dict[channel_name][user]
    return None

async def ws_send_text(ws_connection: WebSocket, message:str):
    await ws_connection.send_text(message)
    
    