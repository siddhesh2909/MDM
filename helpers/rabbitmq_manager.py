import pika


class RabMqBlockQueueManager:
    def __init__(self, connection_url:str, username:str, 
                 password:str, exchange_name:str, 
                 confitm_delivery:bool = False, 
                 exchange_type:str = "direct"):
        self.exchange_name = exchange_name
        self.channel = None
        self.connection_url = connection_url
        self.confitm_delivery = confitm_delivery
        self.exchange_type = exchange_type
        self.connection = None 
        self.create_connection(username, password)
        self.message = {}

    def create_connection(self, username:str, password:str):
        # Set the connection parameters
        credentials = pika.PlainCredentials(username, password)
        parameters = pika.ConnectionParameters(self.connection_url, 5672, '/', credentials)

        # Establish a connection to the RabbitMQ server
        self.connection  = pika.BlockingConnection(parameters)
        self.channel = self.connection.channel()

        self.set_channels_exchanges_andQueues()
        

    def set_channels_exchanges_andQueues(self):
        if self.confitm_delivery:
            # Enable publisher confirms
            self.channel.confirm_delivery()

        # Declare the exchange (if it doesn't exist) and specify its type
        self.channel.exchange_declare(exchange=self.exchange_name, 
                                 exchange_type=self.exchange_type, durable=True)
        
    def add_queue_and_route(self, queue_name, route_name):
        # Declare the Queue (if it doesn't exist)
        self.channel.queue_declare(queue=queue_name, durable=True)

        # Bind the queue to the exchange
        self.channel.queue_bind(exchange=self.exchange_name, queue=queue_name, routing_key=route_name)

    def get_channel(self):
        return self.channel
    
    def get_connection(self) -> pika.BlockingConnection:
        return self.connection
    
    def set_message(self, key:str, message):
        self.message[key] = message

    def get_message(self, key:str = None)->str:
        if key is None:
            return self.message
        else:
            return self.message[key]
