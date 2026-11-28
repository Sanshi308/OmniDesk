import azure.functions as func,json
from worker.processor import process
app=func.FunctionApp()
@app.service_bus_queue_trigger(arg_name='message',queue_name='messages',connection='SERVICEBUS_CONNECTION')
def consume(message:func.ServiceBusMessage):process(json.loads(message.get_body()))
