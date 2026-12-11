import grpc
from concurrent import futures

from proto import streaming_pb2, streaming_pb2_grpc


class LiveAlertService(streaming_pb2_grpc.LiveAlertServiceServicer):
    def MonitorTemperatures(self, request_iterator, context):
        print("="*60)
        print("READING BATCHES")
        request_no = 0
        alert_no = 0
        for idx , temp in enumerate(request_iterator):
            request_no += 1
            recorded_temperature = temp.temperature_celsius
            print(f"Reading: {idx + 1} : {recorded_temperature} ")
            if recorded_temperature > 28:
                alert_no += 1
                yield streaming_pb2.TemperatureAlert(alert_message=f"Temperature {recorded_temperature} is above 28!")
        print(f"Readings count: {request_no}")
        print(f"Alerts emitted: {alert_no}")


if __name__ == "__main__":
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    streaming_pb2_grpc.add_LiveAlertServiceServicer_to_server(servicer=LiveAlertService(),server=server)
    channel = server.add_insecure_port('[::]:50052')
    server.start()
    print("Server is listening on port 50052",flush=True)
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)

