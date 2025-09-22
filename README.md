# parolu-kun-mi

## How to launch Parolu API on a local dev machine

### Prerequisites

- Docker
- Docker Compose
- AWS Cli (configured)
- AWS SAM

### Steps

From the root folder run:

```bash
docker-compose up -d
sam build --cached
sam local start-api  -p 3001 --profile <aws profile> --docker-network parolu-kun-mi_parolu-network
```
