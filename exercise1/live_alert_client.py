import datetime
import time
from datetime import date

import grpc
import random


from proto import streaming_pb2, streaming_pb2_grpc



class TransientError(Exception):
    pass

def generate_temperatures():
    for i in range(30):
        temperature = float(round(random.uniform(18.0, 30.0), 2))
        print(f"[{i+1}]Generated temperature :{temperature}")
        yield streaming_pb2.TemperatureReading(temperature_celsius=temperature)


def read_ngrok_address():
    with open("ngrok_address.txt",mode="r+",encoding="utf-8") as f:
        address = f.read()
    port = address[-5:]
    host = address[:-6]
    return port, host, address[6:]

def fetch_alerts(response):
    for res in response:
        elapsed = time.monotonic()
        print(f"[{datetime.datetime.now(tz=datetime.UTC)}][Alert] {res.alert_message}")

def fetch_with_backoff(response,max_reties = 4, base_delay = 5):
    for attempt in range(max_reties):
        try:
            fetch_alerts(response)
        except TransientError as e:
            if attempt == max_reties + 1:
                raise

            delay = base_delay * 2 ** attempt + random.uniform(0,0.5)
            print(f"Attempt {attempt + 1} failed ({e}); retrying in {delay:.1f}s")
            time.sleep(delay)



if __name__ == "__main__":

    port, host, address = read_ngrok_address()
    print(f"Port : {port} , Host: {host}")
    print(f"Address : {address}")
    with grpc.insecure_channel(target=address) as channel:
        grpc.channel_ready_future(channel).result(timeout=60)
        print("gRPC connection established")
        stub = streaming_pb2_grpc.LiveAlertServiceStub(channel)
        result = stub.MonitorTemperatures(generate_temperatures(),timeout=10)
        # Exponential backoff

        # TODO: Fix raise error
        fetch_with_backoff(response=result)




    while True:
        time.sleep(10)







