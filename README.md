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