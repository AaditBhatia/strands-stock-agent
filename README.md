# Strands Stock Agent on AWS Fargate

A production-ready AI-powered stock analysis API built with FastAPI, Strands agents, and deployed on AWS Fargate using CDK.

## Overview

This project demonstrates how to build and deploy an intelligent stock analysis service that:
- Fetches real-time stock data from Yahoo Finance. Cool learning - Add headers to avoid getting throttled !!!
- Analyzes individual stocks and compares them to market trends. Provides market sentiment analysis across major indices
- All Responses are Streamed !! Thank you Fast API :) 
- Runs as a scalable, serverless containerized application on AWS

## Example usage - 

(venv) aaditbh@80a997346231 StrandsProject % curl -X POST http://AgentF-Agent-f9ubGEFqW5iK-1584589469.us-w
est-1.elb.amazonaws.com/analyze-stock \
>   -H 'Content-Type: application/json' \
>   -d '{"prompt": "How is AAPL performing compared to the market?"}'
## Apple (AAPL) Performance vs Market Analysis

**Current AAPL Performance:**
- **Current Price:** $271.49 (+$5.24, +1.97%)
- **Previous Close:** $266.25
- **Daily Range:** $265.82 - $273.32
- **Volume:** 59.03M shares
- **52-Week Range:** $169.21 - $277.32

**Market Context:**
- **S&P 500:** +0.98%
- **Dow Jones:** +1.08%  
- **NASDAQ:** +0.88%
- **VIX (Volatility):** -11.32% (indicating reduced market fear)

## Performance Comparison:

**AAPL is OUTPERFORMING the market today:**

✅ **Apple (+1.97%)** vs **S&P 500 (+0.98%)** = **+0.99% outperformance**
✅ **Apple (+1.97%)** vs **NASDAQ (+0.88%)** = **+1.09% outperformance**  
✅ **Apple (+1.97%)** vs **Dow Jones (+1.08%)** = **+0.89% outperformance**

## Key Insights:

1. **Strong Individual Performance:** Apple is gaining nearly twice as much as the broader market indices
2. **Healthy Volume:** 59M shares traded shows solid investor interest
3. **Near 52-Week Highs:** Currently at $271.49, just $5.83 below its 52-week high of $277.32
4. **Market Environment:** The declining VIX (-11.32%) suggests reduced market volatility, creating a favorable environment for individual stock gains

**Summary:** Apple is demonstrating strong relative strength today, outperforming all major indices by approximately 1% while the overall market is also posting solid gains. This suggests positive sentiment specifically toward Apple beyond the general market optimism.%                                                 
(venv) aaditbh@80a997346231 StrandsProject % open http://$SERVICE_URL/docs

## Architecture

```
Internet
   ↓
Application Load Balancer (Port 80)
   ↓
┌─────────────────────────────────────┐
│         ECS Cluster                 │
│  ┌──────────────┐  ┌──────────────┐│
│  │  Container 1 │  │  Container 2 ││  ← 2 instances for HA
│  │  (Fargate)   │  │  (Fargate)   ││
│  │              │  │              ││
│  │  FastAPI     │  │  FastAPI     ││
│  │  + Strands   │  │  + Strands   ││
│  │  + Uvicorn   │  │  + Uvicorn   ││
│  │  Port 8000   │  │  Port 8000   ││
│  └──────────────┘  └──────────────┘│
└─────────────────────────────────────┘
         ↓                    ↓
    CloudWatch Logs      AWS Bedrock
    (monitoring)         (AI models)
```

### Key Components

- **VPC**: Isolated network with 2 availability zones for high availability
- **Application Load Balancer**: Public entry point that distributes traffic.
- **ECS Fargate Service**: Runs 2 container instances without managing servers
- **ECR**: Stores the Docker image
- **CloudWatch**: Centralized logging and monitoring
- **IAM Roles**: Secure permissions for Bedrock API access

## Features

### API Endpoints

1. **`GET /health`** - Health check endpoint
2. **`POST /analyze-stock`** - Analyze individual stocks with market comparison
3. **`POST /market-indicators`** - Get overall market direction and trends

And ofcourse the endpoints FastAPI provides, such as **/docs**

### AI Capabilities

- **Stock Analysis**: Fetches stock data and compares performance to market indices
- **Market Trends Tool**: Built-in tool that retrieves S&P 500, Dow Jones, NASDAQ, and VIX data
- **Intelligent Comparison**: AI agent automatically compares stock performance against broader market
- **Streaming Responses**: Real-time response streaming for better UX

## Project Structure

```
StrandsProject/
├── docker/
│   ├── Dockerfile              # Container definition
│   ├── requirements.txt        # Python dependencies
│   └── app/
│       └── app.py             # FastAPI application
├── lib/
│   └── agent-fargate-stack.ts # CDK infrastructure code
├── bin/
│   └── cdk-app.ts             # CDK entry point
├── cdk.json                   # CDK configuration
├── package.json               # Node.js dependencies
└── tsconfig.json              # TypeScript configuration
```

## Prerequisites

- Python 3.13 or earlier (3.14 has compatibility issues with pydantic-core)
- Node.js and npm
- AWS CLI configured with credentials
- AWS CDK CLI (`npm install -g aws-cdk`)
- Docker or Podman

## Setup

### 1. Install Python Dependencies

```bash
# Create virtual environment with Python 3.13
python3.13 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r docker/requirements.txt
```

### 2. Install Node Dependencies

```bash
npm install
```

### 3. Configure AWS

I was pasting my credentials in the shell

### 4. Bootstrap CDK (First Time Only)

```bash
npx cdk bootstrap
```

## Local Development

### Run Locally

```bash
# Activate virtual environment
source venv/bin/activate

# Run the app
python docker/app/app.py
```

# Running the app after making some changes 
lsof -ti:8000 | xargs kill -9    

### Test Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Analyze stock
curl -X POST http://localhost:8000/analyze-stock \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "How is AAPL performing compared to the market?"}'

# Market indicators
curl -X POST http://localhost:8000/market-indicators \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "What is the current market direction?"}'

# Interactive API docs
open http://localhost:8000/docs
```

## Deployment

### Deploy to AWS

```bash
# Deploy the stack
npx cdk deploy

# Note the output URL
# AgentServiceEndpoint = AgentLB-xxxxx.us-west-1.elb.amazonaws.com
```

### Test Production Deployment

```bash
# Set the service URL
SERVICE_URL=$(aws cloudformation describe-stacks --stack-name AgentFargateStack --query "Stacks[0].Outputs[?ExportName=='AgentServiceEndpoint'].OutputValue" --output text)

# Health check
curl http://$SERVICE_URL/health

# Analyze stock
curl -X POST http://$SERVICE_URL/analyze-stock \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "What is TSLA stock price?"}'

# View API docs
open http://$SERVICE_URL/docs
```

### Update Deployment

```bash
# Make changes to your code
# Then redeploy
npx cdk deploy
```

### Destroy Infrastructure

```bash
npx cdk destroy
```

## How It Works (+My learnings)

### Docker Image Build & Push

1. CDK reads `agent-fargate-stack.ts`
2. `DockerImageAsset` triggers Docker build from `docker/Dockerfile`
3. Image is automatically pushed to ECR
4. Task definition references the ECR image URI

### Container Orchestration

1. **Task Definition** defines:
   - Which Docker image to use
   - CPU/memory allocation (256 CPU, 512MB RAM)
   - IAM roles for AWS permissions
   - Environment variables and logging

2. **ECS Service** manages:
   - Running 2 container instances
   - Health monitoring and auto-restart
   - Rolling deployments
   - Load balancer integration

3. **Fargate** handles:
   - Server provisioning (you don't manage EC2)
   - Container runtime
   - Scaling infrastructure

### AI Agent Flow

1. Request hits load balancer
2. Routed to healthy container
3. FastAPI receives request
4. Strands agent:
   - Uses `http_request` tool to fetch stock data
   - Calls `get_market_trends()` tool for market indices
   - Analyzes and compares performance
   - Streams response back
5. Response returned through load balancer

## Key Concepts

### Docker Image vs Container

- **Docker Image**: Static template stored in ECR (like a recipe)
- **Container**: Running instance of the image (like the actual cake)
- One image can spawn multiple containers

### Task Definition vs Task

- **Task Definition**: Blueprint with image reference, CPU, memory, IAM roles
- **Task**: Actual running container based on the task definition

### ECS Service

- Orchestrates containers at scale
- Maintains desired count (2 containers)
- Handles health checks and restarts
- Manages deployments and rollbacks

### Fargate vs EC2

- **Fargate**: Serverless - AWS manages infrastructure
- **EC2**: You manage the instances that run containers

## Troubleshooting

### Python 3.14 Compatibility Issue

```bash
# Error: PyO3's maximum supported version (3.13)
# Solution: Use Python 3.13 or earlier
python3.13 -m venv venv
```

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Yahoo Finance Rate Limiting

The agent handles rate limiting gracefully. If you encounter issues:
- Wait a few minutes between requests
- Consider using Alpha Vantage API with an API key
- Add User-Agent headers (already configured in prompts)

### CDK Bootstrap Required

```bash
# Error: This stack uses assets, so the toolkit stack must be deployed
npx cdk bootstrap
```

### Docker Build Fails

```bash
# Ensure Podman machine is running
podman machine start

# Or use Docker
docker info
```

## Q&A: Understanding the Project

### Q: How do I install pip?

**A:** On macOS, pip comes with Python 3. Check with `pip3 --version`. If missing, install via Homebrew: `brew install python`

### Q: What is Fargate?

**A:** AWS Fargate is a serverless compute engine for containers. You don't manage servers - just define your container specs and Fargate runs them. You pay only for what you use.

### Q: How can I use Strands with Fargate?

**A:** Strands is a Python framework for building AI agents. Package it in a Docker container with FastAPI, then deploy to Fargate. This project shows exactly how to do that.

### Q: What is an ECS Task Definition?

**A:** A task definition is a blueprint that tells AWS how to run your container. It specifies the Docker image, CPU/memory, IAM roles, environment variables, and logging configuration.

### Q: What's the difference between a Docker image and a container?

**A:** 
- **Docker Image**: Static template stored on disk (like a program installer)
- **Container**: Running instance of that image (like the program running in memory)
- One image can create many containers

### Q: Where is the code for pushing the Docker image to ECR?

**A:** It's automatic! When you create a `DockerImageAsset` in CDK, it handles building, tagging, and pushing to ECR during `cdk deploy`. No manual push commands needed.

### Q: How does `cdk deploy` know to use `agent-fargate-stack.ts`?

**A:** 
1. `cdk.json` specifies the entry point: `"app": "npx tsx bin/cdk-app.ts"`
2. `bin/cdk-app.ts` imports and instantiates `AgentFargateStack`
3. CDK executes the stack and deploys the infrastructure

### Q: Is a task definition a Docker image?

**A:** No. A task definition is a configuration that *references* a Docker image. It's like a recipe that says "use this image, with this much CPU/memory, these IAM roles, etc."

### Q: What does ECS do?

**A:** ECS (Elastic Container Service) is a container orchestrator. It:
- Schedules where containers run
- Monitors health and restarts failed containers
- Maintains desired count (you want 2, it keeps 2 running)
- Handles deployments and scaling
- Connects containers to load balancers

### Q: Why am I getting no response from my endpoint?

**A:** Common causes:
- Wrong function called (we fixed the bug where `/analyze-stock` called the weather agent)
- Agent waiting for `ready_to_summarize()` tool call before streaming
- API rate limiting from Yahoo Finance
- Check server logs for details

### Q: How does the `get_market_trends()` tool work?

**A:** It's a custom Strands tool that:
1. Fetches data for S&P 500, Dow, NASDAQ, and VIX
2. Parses the JSON responses
3. Calculates price changes and percentages
4. Returns formatted market summary
5. Agent uses this to compare individual stocks to market

## Technologies Used

- **FastAPI**: Modern Python web framework
- **Strands**: AI agent framework with tool support
- **Uvicorn**: ASGI server for FastAPI
- **AWS CDK**: Infrastructure as Code
- **AWS Fargate**: Serverless container platform
- **AWS ECS**: Container orchestration
- **AWS ECR**: Container registry
- **Application Load Balancer**: Traffic distribution
- **CloudWatch**: Logging and monitoring
- **Docker/Podman**: Containerization

## Cost Considerations

- **Fargate**: ~$0.04/hour per container (2 containers = ~$60/month)
- **Load Balancer**: ~$16/month + data transfer
- **ECR**: $0.10/GB/month for storage
- **CloudWatch Logs**: $0.50/GB ingested

Total estimated cost: ~$80-100/month for this setup.

## Future Enhancements

- Add authentication/API keys
- Implement caching for stock data
- Add more financial data sources (Alpha Vantage, Finnhub)
- Set up auto-scaling based on traffic
- Add CloudWatch alarms for monitoring
- Implement CI/CD pipeline
- Add HTTPS with ACM certificate
- Create custom domain with Route53

## License

MIT

## Contributing

Pull requests welcome! Please ensure:
- Code follows existing style
- Tests pass locally
- Documentation is updated

## Support

For issues or questions, please open a GitHub issue.

---

Built with ❤️ using AWS CDK, FastAPI, and Strands.
