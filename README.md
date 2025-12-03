# gRPC ML Service

Проект представляет собой gRPC-сервис для обслуживания ML-модели.
Сервис предоставляет два метода:
- Health — возвращает состояние сервиса и версию модели.
- Predict — возвращает предсказание модели и значение confidence.

Сервис запускается локально или в Docker-контейнере.

## Структура проекта

```
ml_grpc_service/
 ├── protos/
 │    └── model.proto
 ├── server/
 │    └── server.py
 ├── client/
 │    └── client.py
 ├── models/
 │    └── model.pkl
 ├── model_pb2.py
 ├── model_pb2_grpc.py
 ├── requirements.txt
 ├── Dockerfile
 └── README.md
```

## Установка и запуск локально

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Генерация Python-кода из model.proto

```bash
python -m grpc_tools.protoc \
  -I=./protos \
  --python_out=. \
  --grpc_python_out=. \
  protos/model.proto
```

![Скриншот](screenshots/grpc_tools.png)


После выполнения появятся файлы `model_pb2.py` и `model_pb2_grpc.py`.

![Скриншот](screenshots/grpc_tools_model.png)

### 3. Запуск сервера

```bash
python -m server.server
```

### 4. Запуск клиента для тестирования

```bash
python -m client.client
```

![Скриншот](screenshots/client_test.png)

## Переменные окружения

Используемые переменные окружения:

- `MODEL_PATH=/app/models/model.pkl`
- `MODEL_VERSION=v1.0.0`
- `PORT=50051`

## Сборка и запуск Docker-контейнера

### 1. Сборка образа

```bash
docker build -t grpc-ml-service .
```
![Скриншот](screenshots/docker_build.png)

### 2. Запуск контейнера

```bash
docker run -p 50051:50051 grpc-ml-service
```

Сервис будет доступен на порту 50051.

## Проверка работоспособности

### Проверка Health через grpcurl

```bash
grpcurl -plaintext localhost:50051 mlservice.v1.PredictionService.Health
```

Ответ:

```json
{
  "status": "ok",
  "modelVersion": "v1.0.0"
}
```

### Проверка Predict через Python-клиент

```bash
python -m client.client
```

Ответ:

```
Health: status: "ok" modelVersion: "v1.0.0"
Predict: prediction: "0" confidence: 0.98 modelVersion: "v1.0.0"
```

![Скриншот](screenshots/final_test.png)

## API

### Метод Health

**Request**

```
HealthRequest {}
```

**Response**

```json
{
  "status": "ok",
  "modelVersion": "v1.0.0"
}
```

### Метод Predict

**Request**

```json
{
  "features": [5.1, 3.5, 1.4, 0.2]
}
```

**Response**

```json
{
  "prediction": "0",
  "confidence": 0.98,
  "modelVersion": "v1.0.0"
}
```