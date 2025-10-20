# ESC/POS Free Print Service

## Build & run con Docker
```bash
docker build -t escpos-service .
docker run -d --name escpos-service -p 5000:5000 ^
  -e SERVICE_TOKEN=mi_token_opcional ^
  escpos-service
