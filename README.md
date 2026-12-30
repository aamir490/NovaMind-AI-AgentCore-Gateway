<div align="center">

# NovaMind AI — AWS AgentCore Gateway

### From Natural-Language Questions to Secure Business Tool Execution

**Agentic AI · Model Context Protocol (MCP) · AWS Serverless Architecture**

![AWS](https://img.shields.io/badge/AWS-AgentCore%20Gateway-FF9900?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Amazon Nova](https://img.shields.io/badge/Amazon%20Nova-2%20Lite-232F3E?style=flat-square)
![MCP](https://img.shields.io/badge/Protocol-MCP-6254A3?style=flat-square)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Version](https://img.shields.io/badge/Version-1.0-16865C?style=flat-square)

**Built by Aamir** | [GitHub profile](https://github.com/aamir490)

</div>

---

## The Story Behind NovaMind AI

Building an AI chatbot is one thing. Connecting an AI agent to the right business tools, securing those connections, and ensuring that the agent answers from actual records rather than guesses is a different engineering challenge.

I wanted to explore a fundamental question: **How can an AI agent discover and execute business capabilities through a standardized, secure interface?**

That question led to NovaMind AI — a focused, hands-on AWS learning lab built around Amazon Bedrock AgentCore Gateway. Instead of embedding thousands of product and order records in a prompt, the agent discovers a small set of read-only business tools and invokes only the operations it needs. Amazon Nova 2 Lite handles reasoning and answer generation, Strands manages the agent execution loop, and AWS Lambda retrieves the requested facts.

The goal was not to build another large chatbot platform. It was to understand the connection between models, agents, tools, permissions and measurable execution — the foundations of practical agentic AI engineering.

> **Core idea:** A model reasons, an agent orchestrates, a gateway connects, and a business tool retrieves the facts.

## Business Use Case — Intelligent Inventory & Order Assistant

Imagine a retail support team that needs to answer questions about product pricing, stock availability and order status. Instead of manually searching multiple interfaces, a support operator can ask questions in natural language.

| Business question | Tool selected by the agent | Expected capability |
| --- | --- | --- |
| What is the price of product P1001? | `inventory___get_price` | Retrieve product price and currency |
| Is product P1001 in stock? | `inventory___get_stock` | Retrieve available quantity |
| What is the status of ORD-1001? | `inventory___track_order` | Retrieve order status |
| Give me the price and stock of P1001 and status of ORD-1001. | All three tools | Combine several business facts in one answer |

This pattern is applicable to customer support, inventory operations and internal business assistants. The lab itself uses synthetic data, has no commerce integration, and cannot create orders or modify stock.

## What is Amazon Bedrock AgentCore?

Amazon Bedrock AgentCore is a set of modular services for building, deploying and operating AI agents. It is designed to work with different agent frameworks and foundation models, while providing capabilities for secure access to tools and data, scalable agent operation and production monitoring. Teams can use the services together or adopt only the parts their design needs. [AWS AgentCore overview](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)

For this project, AgentCore is the AWS platform that provides the Gateway used by the agent to reach business tools. The agent itself runs locally with Strands, and Amazon Bedrock provides model inference; this project does not deploy an AgentCore Runtime. That separation makes the Gateway's role easier to see in a small learning application.

### How AgentCore fits this project

The project keeps the agent and model interaction in the local application, while AgentCore Gateway provides the managed connection to remote tools.

![AgentCore Gateway connects an MCP client to tools and resources](agw_pic/agentcore-gwy.png)

## What is AgentCore Gateway?

AgentCore Gateway provides an endpoint through which agents can discover and use tools. It can connect to existing MCP servers and turn supported sources such as APIs and AWS Lambda functions into MCP-compatible tools. A Gateway can organize multiple targets, giving an agent a consistent way to discover capabilities and call the selected tool. AWS documents Gateway targets, tool discovery and authorization as core Gateway concepts. [Gateway core concepts](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-core-concepts.html) · [Create a Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-create-api.html)

In NovaMind AI, the local Strands agent uses an MCP client to discover three read-only inventory operations. Gateway routes those calls to an AWS Lambda target, which reads the project's synthetic product and order records. This keeps tool execution separate from model reasoning and gives the agent a standard interface for retrieving current task facts instead of relying on facts embedded in its prompt.

### From a question to a business tool

With a Gateway-connected agent, the model can select a suitable tool and use the returned result to answer a question. The diagram compares that flow with a chatbot that has no connection to business data.

![A Gateway-connected agent selects a tool to retrieve business data](agw_pic/AgentCore_Gateway.png)

## AWS Solution Architecture

![NovaMind AI AWS AgentCore Gateway Architecture](assets/00_aws_architecture_diagram.png)

The application runs on a local workstation. AWS provides managed model inference and remote tool connectivity. The diagram is a conceptual overview; the exact logical connections are shown below.

```mermaid
flowchart LR
    U[Business user / Browser]
    subgraph Local[Local application]
        UI[Streamlit UI]
        A[Strands agent]
        C[MCP client / SigV4]
        J[Local JSON catalog snapshots]
        UI --> A
        UI <-->|Manual tools| C
        A <--> C
        UI --> J
    end
    subgraph AWS[AWS managed services]
        B[Amazon Bedrock / Nova 2 Lite]
        G[AgentCore Gateway / MCP]
        L[AWS Lambda / Inventory target]
        D[Packaged synthetic JSON]
        I[AWS IAM]
        W[Amazon CloudWatch Logs]
        G <-->|Lambda invocation / IAM role| L
        L --> D
        L --> W
        I -.-> G
        I -.-> L
    end
    U <--> UI
    A <-->|Bedrock Converse| B
    C <-->|MCP / AWS IAM SigV4| G
```

### Component responsibilities

| Layer | Responsibility |
| --- | --- |
| Streamlit | Five-page local application for exploration, chat and catalogs |
| Strands Agents SDK | Agent execution loop, model interaction and tool orchestration |
| Amazon Bedrock | Model inference with the Nova 2 Lite US inference profile |
| AgentCore Gateway | MCP tool discovery, authenticated connectivity and routing |
| AWS Lambda | Read-only inventory and order lookup logic |
| AWS IAM | Inbound authentication and scoped service-role permissions |
| CloudWatch Logs | Lambda execution logging |
| JSON datasets | Deterministic product and order snapshots packaged with Lambda; separate local copies for browsing |

Gateway is not the model or the agent runtime. The local agent calls Bedrock directly, and the Gateway invokes Lambda using its service role. No AgentCore Runtime, S3 bucket, hosted frontend or external database is required by this design.

## How the Agent Works

1. A user submits a natural-language business question through the local chat interface.
2. The MCP client authenticates using IAM/SigV4 and discovers the available tools through AgentCore Gateway.
3. Strands sends the question and tool definitions to Amazon Nova 2 Lite through Bedrock Converse.
4. The model selects the necessary tool and arguments; Strands executes the requested MCP tool call.
5. AgentCore Gateway routes the operation to the Lambda target. Lambda reads the packaged JSON records and returns the result.
6. Strands supplies the tool result to the model. The model may request additional tools when needed, within application-level limits, or produce a final answer.
7. Streamlit presents the response with execution evidence, reported token usage, latency and estimated model cost.

### MCP tool catalog

| Exposed tool | Input | Business result |
| --- | --- | --- |
| `inventory___get_price` | `product_id` | Product name, price, currency |
| `inventory___get_stock` | `product_id` | Product name, stock, availability |
| `inventory___track_order` | `order_id` | Order status |

The `inventory` prefix corresponds to the Gateway target. Each operation is read-only; nonexistent records return a business-level error instead of fabricated data.

## Technology Stack

| Category | Technology |
| --- | --- |
| Agent framework | Strands Agents SDK 1.71.0 |
| Foundation model | Amazon Nova 2 Lite (`us.amazon.nova-2-lite-v1:0`) |
| Inference API | Amazon Bedrock Converse |
| Tool gateway | Amazon Bedrock AgentCore Gateway |
| Protocol / transport | MCP 1.30.0, Streamable HTTP, HTTPX 0.28.1 |
| Authentication | AWS IAM, AWS Signature Version 4 |
| Tool backend | AWS Lambda, Python 3.12 |
| AWS SDK | Boto3 1.45.9 |
| Frontend | Streamlit 1.69.0 |
| Data | Synthetic JSON snapshots |
| Logging | Amazon CloudWatch Logs, local execution evidence |
| Validation | Python `unittest`, manual MCP checks, browser smoke testing |
| Development | AWS CLI, PowerShell, Kiro, Git and GitHub |

Direct Python dependency versions are pinned in [`requirements.txt`](requirements.txt). They reflect the lab's tested environment, not a claim that they are the latest versions.

## Application Features

| Page | What it demonstrates |
| --- | --- |
| **Introduction** | Project architecture, technical concepts and execution walkthrough |
| **Gateway Explorer** | Tool discovery, input schemas and manual MCP invocation without LLM inference |
| **Agentic AI Chat** | Automatic tool selection, multi-tool orchestration, execution indicator, history and usage metrics |
| **Product Catalog** | Search, filter, sort and browse 5,000 local product records |
| **Order Catalog** | Search, filter, sort and browse 25,000 local order records |

Catalog shortcuts prepare AI question drafts but do not submit inference automatically. The loading animation indicates a request in progress, not measured per-service tracing.

## Project Screenshots

<!-- NOVAMIND_SCREENSHOTS_START -->
### Application experience

#### Introduction

![Introduction](assets/screenshots/project_pic/001_introduction.png)

#### .2 Running

![.2 Running](assets/screenshots/project_pic/01.2_Running.png)

#### .3 Gatway Explorer

![.3 Gatway Explorer](assets/screenshots/project_pic/01.3_gatway_explorer.png)

#### .4 Gatway Explorer

![.4 Gatway Explorer](assets/screenshots/project_pic/01.4-gatway_explorer.png)

#### .5 Gatway Explorer

![.5 Gatway Explorer](assets/screenshots/project_pic/01.5_gatway_explorer.png)

#### .6 Best Agentic Chat

![.6 Best Agentic Chat](assets/screenshots/project_pic/01.6_best_agentic_chat.png)

#### .7 Best Agentic Chat With Evidence

![.7 Best Agentic Chat With Evidence](assets/screenshots/project_pic/01.7_best_agentic_chat_with-evidence.png)

#### Agenticai Playground

![Agenticai Playground](assets/screenshots/project_pic/02_agenticAi_playground.png)

#### Agenticai Chat

![Agenticai Chat](assets/screenshots/project_pic/03_AgenticAi_chat.png)

#### Agenticai Chat With Evidence

![Agenticai Chat With Evidence](assets/screenshots/project_pic/04_AgenticAi_chat_with_evidence.png)

#### Agenticai Chat With Evidence.

![Agenticai Chat With Evidence.](assets/screenshots/project_pic/05_AgenticAi_chat_with_evidence..png)

#### Agenticai Chat With Evidence.

![Agenticai Chat With Evidence.](assets/screenshots/project_pic/06_AgenticAi_chat_with_evidence..png)

#### Agenticai Chat With Evidence.

![Agenticai Chat With Evidence.](assets/screenshots/project_pic/07_AgenticAi_chat_with_evidence..png)

#### Agenticai Chat With Evidence.

![Agenticai Chat With Evidence.](assets/screenshots/project_pic/08_AgenticAi_chat_with_evidence..png)

#### Agenticai Withchat Evedence

![Agenticai Withchat Evedence](assets/screenshots/project_pic/09_AgenticAi_withchat_evedence.png)

#### Product Catalog

![Product Catalog](assets/screenshots/project_pic/09_product_catalog.png)

#### Ordercatlog Search

![Ordercatlog Search](assets/screenshots/project_pic/10_orderCatlog_search.png)

### AWS infrastructure

<details>
<summary>View AWS Console screenshots</summary>

#### Agentcore Gateway Config

![Agentcore Gateway Config](assets/screenshots/aws_resource_pics/02_agentcore_gateway_config.png)

#### Lambda Function

![Lambda Function](assets/screenshots/aws_resource_pics/03_lambda_function.png)

#### Cloudwatch Logs

![Cloudwatch Logs](assets/screenshots/aws_resource_pics/04_cloudwatch_logs.png)

#### Gateway Iam Role

![Gateway Iam Role](assets/screenshots/aws_resource_pics/05_gateway_iam_role.png)

#### Bedrock Inference Profile

![Bedrock Inference Profile](assets/screenshots/aws_resource_pics/06_bedrock_inference_profile.png)

#### Agentcore Gateway Observility

![Agentcore Gateway Observility](assets/screenshots/aws_resource_pics/1_agentcore_gateway_observility.png)

</details>

<!-- NOVAMIND_SCREENSHOTS_END -->

## Dataset Design

| Dataset | Records | Storage |
| --- | ---: | --- |
| Products | 5,000 | `src/lambda_tools/data/products.json` |
| Orders | 25,000 | `src/lambda_tools/data/orders.json` |
| **Total** | **30,000** | Synthetic JSON records |

The datasets are generated for reproducible learning and testing. Product prices and order states are simulated. The Lambda deployment includes copies of the data; the local catalog pages read their own copies. There is no live database synchronization or real customer information intended in the dataset.

## Security, Reliability & Cost Awareness

The architecture uses separate Lambda and Gateway IAM roles, scoped resource permissions, signed MCP requests and a narrow tool allowlist. The public source uses configuration templates instead of personal AWS resource identifiers.

Application-level controls include:

| Control | Lab boundary |
| --- | --- |
| Tool access | Three read-only inventory operations |
| Model attempts | At most 5 model HTTP attempts per question |
| Output limit | 512 tokens per model call |
| Model request size | 12,000 serialized bytes maximum |
| Retries | Automatic SDK retries disabled |
| Question slots | Five pilot questions, then up to 30 custom slots after the pilot completion condition |
| Model budget | Local estimated USD $0.10 model-inference budget |
| Runtime evidence | Local `.runtime/evidence/` ledger and attempt locks, excluded from Git |

The budget uses configured token-price assumptions and conservative planning checks. It is not an AWS account spending cap; Gateway, Lambda and logging costs are separate. It can be bypassed by another client or source modifications. Verify current [AWS Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) before live use.

Keep the app on localhost. It does not implement multi-user identity isolation, production authorization or persistent conversational memory. Do not commit AWS credentials, account-specific configuration or private execution evidence.

## Testing & Observed Results

The original learning lab was developed and tested incrementally: deterministic dataset checks, direct Lambda invocations, MCP discovery and tool invocations, then live agent requests.

| Validation | Result / scope |
| --- | --- |
| Inventory unit tests | 9/9 passed during original lab validation |
| MCP discovery | 3/3 tools discovered in the original deployment |
| Direct Lambda and MCP checks | 4/4 each; results matched in the original deployment |
| Publication tests | 15 offline tests included (9 inventory + 6 portability/catalog tests) |
| Publication preflight | 21 source files scanned; no reported missing required files or Python syntax errors before sanitization |

### Example live agent execution (historical)

**Question:** What is the price of product P1001?

| Observed metric | Result |
| --- | --- |
| Answer from synthetic data | INR 74,999 |
| Model calls | 2 |
| MCP tool calls | 1 |
| Reported input / output tokens | 2,314 / 53 |
| End-to-end agent latency | Approximately 3.01 seconds |
| Estimated model-inference cost | USD $0.0008267 (lab rate assumptions) |

These are historical observations from the original deployment, not a performance benchmark, verified billing amount or live regression result for the sanitized GitHub edition. Re-run offline tests and independently authorize live checks for a new deployment. Final browser acceptance and live regression for the portable copy are not claimed here.

## Repository Structure

```text
NovaMind-AI-AgentCore-Gateway/
├── assets/                     # Architecture and screenshots
├── docs/aws-setup.md            # Manual AWS deployment and cleanup notes
├── frontend/                   # Local Streamlit UI and five pages
├── infrastructure/             # IAM and Gateway target JSON templates
├── schemas/inventory_tools.json
├── scripts/data/                # Synthetic data generator
├── src/
│   ├── agent/                  # Strands agent and bounded CLI pilot
│   ├── lambda_tools/           # Inventory Lambda handler and JSON data
│   └── mcp_client/             # SigV4 transport, discovery and configuration
├── tests/                      # Offline inventory and portability tests
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Run the local application

Use Python 3.12 and PowerShell from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run frontend/Introduction.py --server.address 127.0.0.1 --server.port 8501 --theme.base dark --theme.primaryColor '#34d399'
```

Open <http://127.0.0.1:8501>. Introduction and the two catalogs work without AWS credentials. Gateway Explorer and AI Chat need a configured deployment for live operations.

### 2. Configure your own AWS deployment

Follow the [manual AWS setup guide](docs/aws-setup.md). It describes Lambda packaging, IAM templates, Gateway creation, target registration and cleanup. It is not an automated or independently verified one-command deployment.

Before launching Streamlit, configure these environment variables in your PowerShell session:

```powershell
$env:AWS_PROFILE = 'your-profile'
$env:AWS_REGION = 'us-east-1'
$env:NOVAMIND_GATEWAY_URL = 'https://YOUR-GATEWAY-ID.gateway.bedrock-agentcore.us-east-1.amazonaws.com/mcp'
```

Replace the placeholders with your own deployment values. The AWS profile is optional if using the normal Boto3 credential chain. This lab accepts the standard `us-east-1` Gateway MCP endpoint and uses the US Nova 2 Lite inference profile. Check model access, IAM permissions and pricing before inference. Restart Streamlit after configuration.

### 3. Validate the Gateway before using the AI agent

```powershell
# Live MCP discovery; no LLM inference
.\.venv\Scripts\python.exe src/mcp_client/gateway_client.py

# Four live MCP tool checks; no model calls
.\.venv\Scripts\python.exe src/mcp_client/invoke_tools.py
```

Both commands contact AWS and may incur charges. Once discovery and tool checks succeed, use the chat page for the five bounded pilot questions. Each explicit chat submission can incur inference charges. The optional CLI pilot `src/agent/inventory_agent.py --live` reserves the first question using the same local ledger; do not run it if you already attempted question 01.

### 4. Cleanup

After experimentation, stop Streamlit and follow the [cleanup notes](docs/aws-setup.md) to remove only resources dedicated to your lab. Check AWS billing independently. The public repository does not depend on the original author's AWS deployment remaining online.

## Key Engineering Learnings

This project explores the difference between inference and tool execution, MCP discovery versus invocation, IAM-authenticated remote tool access, automatic tool selection, and multi-tool result synthesis. It also demonstrates why reproducible data, scoped permissions, observable execution and explicit cost limits matter when building agents.

The result is a focused foundation for further work in AWS agentic AI engineering, rather than a claim of production readiness.

## Official AWS References

- [AgentCore Gateway core concepts](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-core-concepts.html)
- [Create a Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-create-api.html)
- [Configure Lambda targets](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-add-target-lambda.html)
- [Gateway inbound authorization](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-inbound-auth.html)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)

---

<div align="center">

### Built by Aamir

**Learning by building — from cloud engineering to agentic AI.**

[Explore my GitHub portfolio](https://github.com/aamir490)

</div>
