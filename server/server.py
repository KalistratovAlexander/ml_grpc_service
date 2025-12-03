import os
import time
from concurrent import futures

import grpc
import joblib
from grpc_reflection.v1alpha import reflection

import model_pb2
import model_pb2_grpc


MODEL_PATH = os.getenv("MODEL_PATH", "models/model.pkl")
MODEL_VERSION = os.getenv("MODEL_VERSION", "v1.0.0")
PORT = int(os.getenv("PORT", "50051"))


class PredictionServiceServicer(model_pb2_grpc.PredictionServiceServicer):
    def __init__(self):
        # грузим модель при старте сервера
        self.model = joblib.load(MODEL_PATH)

    def Health(self, request, context):
        return model_pb2.HealthResponse(
            status="ok",
            modelVersion=MODEL_VERSION,
        )

    def Predict(self, request, context):
        features = list(request.features)
        if not features:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details("features must not be empty")
            return model_pb2.PredictResponse()

        import numpy as np

        X = np.array(features).reshape(1, -1)
        proba = self.model.predict_proba(X)[0]
        pred_class = self.model.predict(X)[0]

        confidence = float(max(proba))
        prediction = str(pred_class)

        return model_pb2.PredictResponse(
            prediction=prediction,
            confidence=confidence,
            modelVersion=MODEL_VERSION,
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    model_pb2_grpc.add_PredictionServiceServicer_to_server(
        PredictionServiceServicer(), server
    )

    SERVICE_NAMES = (
        model_pb2.DESCRIPTOR.services_by_name["PredictionService"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(SERVICE_NAMES, server)

    server.add_insecure_port(f"[::]:{PORT}")
    print(f"Starting gRPC server on port {PORT}...")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)


if __name__ == "__main__":
    serve()
