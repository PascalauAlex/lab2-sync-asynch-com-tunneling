import socket
import time
from idlelib.debugger_r import restart_subprocess_debugger

import grpc
import random


from proto import streaming_pb2, streaming_pb2_grpc

def generate_temperatures():
    for i in range(30):
        temperature = float(round(random.uniform(18.0, 30.0), 2))
        print(f"[{i+1}]Generated temperature :{temperature}")
        time.sleep(3)
        yield streaming_pb2.TemperatureReading(temperature_celsius=temperature)


def read_ngrok_address():
    with open("ngrok_address.txt",mode="r+",encoding="utf-8") as f:
        address = f.read()
    port = address[-5:]
    host = address[:-6]
    return port, host, address[6:]


if __name__ == "__main__":

    port, host, address = read_ngrok_address()
    print(f"Port : {port} , Host: {host}")
    print(f"Address : {address}")
    with grpc.insecure_channel(target=address) as channel:
        grpc.channel_ready_future(channel).result(timeout=10)
        print("gRPC connection established")
        stub = streaming_pb2_grpc.LiveAlertServiceStub(channel)
        result = stub.MonitorTemperatures(generate_temperatures())
        try:
            for r in result:
                print("Alert",r)
        except grpc.RpcError as e:
            print(f"RPC failed : {e.code()} {e.details()}")



    while True:
        time.sleep(10)







