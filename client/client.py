import grpc
import model_pb2
import model_pb2_grpc


def run():
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = model_pb2_grpc.PredictionServiceStub(channel)

        # health
        health_resp = stub.Health(model_pb2.HealthRequest(), timeout=5)
        print("Health:", health_resp)

        # features for prediction
        predict_resp = stub.Predict(
            model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2]),
            timeout=5,
        )
        print("Predict:", predict_resp)


if __name__ == "__main__":
    run()
