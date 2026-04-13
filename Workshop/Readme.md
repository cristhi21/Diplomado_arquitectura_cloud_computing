# Workshop AWS
https://catalog.us-east-1.prod.workshops.aws/workshops/b3fc5f7a-ff34-41fa-a9f2-4cd9e093e6ff/en-US

# Clone Repo
git clone https://github.com/aws-samples/serverless-observability-workshop

# Docker
docker ps
docker info

# SAM
sam --version

# Install, Build and Deploy the application
cd ~/environment/serverless-observability-workshop/code/sample-app
npm install
sam build -u
sam deploy -g

# Fix SAM Issue (Only if apply)
docker context ls
docker context use default
sam build

# SAM Deploy
sam deploy -g --profile admin

