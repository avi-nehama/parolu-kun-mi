# parolu-kun-mi

## How to launch Parolu API on a local dev machine

### Prerequisites

- Docker
- Docker Compose
- AWS Cli (configured)
- AWS SAM ([Installation Guide](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html))
- OpenAI API key

### Steps

From the root folder run:

```bash
docker-compose up -d
sam build --cached
sam local start-api  -p 3001 --profile <aws profile> --docker-network parolu-kun-mi_parolu-network
```

## How to run backend tests:
#### Run all tests:
```bash
# From the project root directory
python3 -m pytest tests/ -v
```
#### Run specific test in specific file
```bash
python3 -m pytest tests/tests/test_practice_session.py::test_update_completed_practice_session_returns_400 -v
```
