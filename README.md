# EcomInsight — Real-Time E-Commerce Data Platform

A cloud-native, event-driven data engineering platform that simulates an e-commerce business, streams transactional events through Apache Kafka, processes them using Databricks and Apache Spark, and delivers analytics through a medallion architecture.

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/)
[![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-Confluent%20Cloud-darkturquoise?logo=apachekafka)](https://www.confluent.io/)
[![Apache Spark](https://img.shields.io/badge/Apache%20Spark-Structured%20Streaming-E25A1C?logo=apachespark)](https://spark.apache.org/)
[![Databricks](https://img.shields.io/badge/Databricks-Lakeflow%20%7C%20Delta%20Lake-red?logo=databricks)](https://www.databricks.com/)
[![AWS](https://img.shields.io/badge/AWS-Cloud%20Infrastructure-orange?logo=amazonaws)](https://aws.amazon.com/)
[![Terraform](https://img.shields.io/badge/Terraform-Infrastructure%20as%20Code-844FBA?logo=terraform)](https://www.terraform.io/)

---

## Table of Contents

- [Overview](#overview)
- [Business Use Case](#business-use-case)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Data Engineering Design](#data-engineering-design)
- [Data Pipeline](#data-pipeline)
- [Data Model](#data-model)
- [Analytics and Dashboard](#analytics-and-dashboard)
- [Infrastructure and CI/CD](#infrastructure-and-cicd)
- [Repository Structure](#repository-structure)
- [Local Development](#local-development)
- [Configuration and Deployment](#configuration-and-deployment)
- [Monitoring and Operations](#monitoring-and-operations)
- [Engineering Considerations](#engineering-considerations)
- [Future Improvements](#future-improvements)


---

## Overview

EcomInsight is a real-time e-commerce data platform built to demonstrate an end-to-end modern data engineering workflow.

The platform generates synthetic e-commerce events, publishes them to Confluent Cloud Kafka, processes them through Databricks Lakeflow pipelines, and transforms them into analytics-ready datasets using the Bronze, Silver, and Gold medallion architecture.

The platform covers the complete lifecycle of an event:

1. Generate synthetic business events using Python.
2. Publish events to Kafka from an AWS Lambda function.
3. Ingest events continuously into Databricks.
4. Preserve raw event payloads in the Bronze layer.
5. Parse, validate, and transform events in Silver.
6. Maintain event history and current-state representations.
7. Build business-level aggregations in Gold.
8. Expose analytics through Metric Views and an AI/BI dashboard.

The system uses a combination of continuous streaming and scheduled analytical processing to balance data freshness with compute efficiency.

## Business Use Case

An e-commerce business generates events continuously across different business domains:

- Customer registration and updates
- Customer address changes
- Product and category updates
- Inventory updates
- Order creation and status changes
- Order item creation
- Payment initiation and status updates
- Warehouse information

These events originate from different business entities and need to be consolidated into a reliable analytical platform.

EcomInsight simulates this environment and provides a centralized data foundation for answering questions such as:

- How much revenue is generated from delivered orders?
- Which products contribute the most revenue and units sold?
- Which customers generate the highest lifetime spend?
- What is the current inventory position across warehouses?
- What percentage of payment attempts succeed?
- Which warehouses have products with low stock?

The data is synthetic and intended for engineering demonstrations and portfolio use.

---

## Architecture

### High-Level Architecture

```mermaid
flowchart TD
    A["Amazon EventBridge Scheduler<br/>Every 5 minutes"] --> B["AWS Lambda<br/>Python Event Generator"]
    B <--> S["Amazon S3<br/>Generator State"]
    B --> C["Confluent Cloud Kafka"]

    C --> D["Databricks Bronze<br/>Continuous Ingestion"]
    D --> E["Databricks Silver<br/>Continuous Transformation"]
    E --> F["Databricks Gold<br/>Triggered Refresh Every 15 Minutes"]
    F --> G["Databricks Metric Views"]
    G --> H["Databricks AI/BI Dashboard"]

    I["GitHub Actions<br/>CI/CD"] --> J["Amazon ECR"]
    J --> B

    T["Terraform"] -.-> B
    T -.-> S
    T -.-> J
    T -.-> I
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Amazon EventBridge Scheduler | Invokes the event generator periodically |
| AWS Lambda | Generates synthetic events and publishes them to Kafka |
| Amazon S3 | Persists generator state between Lambda invocations |
| Confluent Cloud Kafka | Provides the event streaming platform |
| Databricks Lakeflow | Orchestrates Bronze and Silver streaming pipelines |
| Delta Lake | Provides reliable storage for the medallion layers |
| Databricks SQL | Supports analytical queries and semantic metrics |
| Metric Views | Define reusable business metrics and dimensions |
| AI/BI Dashboard | Presents business analytics |
| Terraform | Manages AWS infrastructure as code |
| GitHub Actions | Automates code quality checks and deployment |

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python 3.13 |
| Data Validation | Pydantic |
| Synthetic Data | Faker |
| Streaming Platform | Confluent Cloud Kafka |
| Event Producer | confluent-kafka-python |
| Cloud | AWS |
| Compute | AWS Lambda |
| Scheduling | Amazon EventBridge Scheduler |
| Object Storage | Amazon S3 |
| Container Registry | Amazon ECR |
| Data Processing | Apache Spark, PySpark |
| Streaming Processing | Spark Structured Streaming |
| Data Platform | Databricks Lakeflow |
| Storage Format | Delta Lake |
| Analytics | Databricks SQL, Metric Views |
| Infrastructure as Code | Terraform |
| CI/CD | GitHub Actions, AWS IAM OIDC |
| Dependency Management | uv |
| Code Quality | Ruff, pre-commit |
| Testing | pytest |

---

## Data Engineering Design

### 1. Event Generation

The event generator is implemented in Python using Pydantic models to validate event payloads.

It generates business entities and transactional events while maintaining relationships between generated records.

Examples include:

- Customers and customer addresses
- Products, categories, and product-category mappings
- Warehouses and inventory
- Orders and order items
- Payments

The generator maintains state across invocations using Amazon S3.

This allows subsequent Lambda executions to reuse previously generated entities rather than generating an entirely unrelated dataset each time.

### 2. Event Envelope

Events are published using a common envelope structure.

```json
{
  "event_id": "unique-event-id",
  "event_type": "ORDER_CREATED",
  "event_time": "2026-12-10T10:30:00Z",
  "event_version": 1,
  "schema_version": "1.0",
  "producer": "ecom-event-generator",
  "entity_id": "entity-reference",
  "payload": {
    "order_id": "order-reference",
    "customer_id": "customer-reference",
    "order_status": "CREATED"
  }
}
```

The common envelope provides:

- Unique event identification
- Event type classification
- Event-time tracking
- Event and schema versioning
- Producer identification
- Entity reference
- Domain-specific payload

The envelope separates common event metadata from entity-specific business data.

### 3. Kafka Producer

The Python producer publishes serialized events to Confluent Cloud Kafka.

Key implementation considerations include:

- SASL_SSL authentication using SASL/PLAIN.
- Idempotent producer configuration.
- Kafka message keys.
- Delivery callbacks and error handling.
- Producer flushing before Lambda execution completes.

### 4. Stateful Event Generation

Lambda loads the previous generator state from S3, restores the required entity models, generates a new event batch, publishes it to Kafka, and persists the updated state.

This provides continuity between scheduled executions.

The generator state is separate from the actual transactional event stream. Kafka remains the source of events consumed by the Databricks pipelines.

---

## Data Pipeline

EcomInsight follows the Medallion Architecture.

### Bronze Layer - Raw Event Ingestion

**Source:** Confluent Cloud Kafka

**Processing:** Continuous Spark Structured Streaming

**Target:** `ecom_insight_dev.bronze.kafka_events`

Responsibilities:

- Consume events from Kafka.
- Preserve raw event payloads.
- Capture Kafka metadata.
- Maintain streaming progress using checkpoints.
- Support incremental ingestion.

The Bronze layer acts as the raw landing layer for downstream transformations.

### Silver Layer - Data Transformation

**Source:** Bronze Delta tables

**Processing:** Continuous Databricks Lakeflow pipeline

**Target:** `ecom_insight_dev.silver`

Responsibilities:

- Parse the common event envelope.
- Extract domain-specific payload attributes.
- Apply schema validation and data transformations.
- Preserve event history.
- Maintain current-state representations.
- Retain event and ingestion metadata.

#### Event History

Silver maintains event history for business entities so that individual changes are not lost when newer events arrive.

This supports historical analysis and traceability.

#### Current-State Processing

For selected entities, Silver also maintains current-state tables using SCD Type 1 processing.

The current-state representation reflects the latest available entity state rather than retaining every historical version as a separate current-state record.

The implementation uses event sequencing and business keys to determine the latest state.

### Gold Layer - Business Analytics

**Source:** Silver tables

**Processing:** Triggered Databricks pipeline update

**Refresh frequency:** Every 15 minutes

**Target:** `ecom_insight_dev.gold`

Gold contains analytics-ready datasets designed around business questions and reporting requirements.

| Gold Dataset | Purpose | Grain |
|---|---|---|
| `gold_sales` | Sales and delivered-order performance | Order date and currency |
| `gold_product_performance` | Product sales and revenue performance | Product |
| `gold_customer_analytics` | Customer orders and lifetime spend | Customer |
| `gold_inventory_analytics` | Product inventory across warehouses | Product and warehouse |
| `gold_payment_analytics` | Payment attempts and outcomes | Payment method and payment status |
| `gold_warehouse_analytics` | Warehouse-level inventory analysis | Warehouse |

Gold transformations include business aggregations, latest-state selection, joins, and derived metrics.

Examples:

- Delivered revenue is calculated using delivered orders.
- Product performance is derived from order item data associated with delivered orders.
- Customer lifetime spend uses delivered-order revenue.
- Payment analysis considers the latest payment state.
- Inventory analytics preserve the product-warehouse grain.

---

## Analytics and Dashboard

Gold datasets provide the foundation for reusable analytics.

Databricks Metric Views act as the semantic layer, defining business dimensions and measures over Gold data.

The AI/BI dashboard presents business-level insights such as:

- Sales performance
- Delivered orders and revenue
- Product performance
- Payment outcomes
- Warehouse inventory

![EcomInsight Databricks Dashboard](docs/images/ecominsight-dashboard.png)
<sub>*Those prices are steep!* 😅</sub>

The dashboard is refreshed after the Gold processing task so that it can display the latest available analytical results.

---

## Infrastructure and CI/CD

### Infrastructure as Code

AWS infrastructure is managed using Terraform.

The infrastructure includes:

- AWS Lambda function
- Amazon ECR repository
- Lambda execution IAM role and policies
- Amazon S3 generator-state bucket
- EventBridge Scheduler and execution role
- CloudWatch log group
- GitHub Actions OIDC identity provider
- GitHub deployment IAM role and permissions

Terraform uses an S3 remote backend for state management.

Infrastructure resources are imported and managed through Terraform to maintain consistency between the deployed environment and infrastructure configuration.

### CI Pipeline

GitHub Actions runs automated quality checks on pushes and pull requests to the main branch.

The CI workflow includes:

1. Python environment setup.
2. Dependency installation using uv.
3. Ruff formatting validation.
4. Ruff lint checks.
5. pytest unit tests.

### CD Pipeline

The deployment workflow automates Lambda container deployment.

High-level deployment flow:

1. CI completes successfully.
2. Deployment workflow checks whether relevant application or container files changed.
3. GitHub Actions authenticates with AWS using OIDC.
4. Docker builds the Lambda image.
5. The image is pushed to Amazon ECR.
6. Lambda is updated to use the newly published image.

This avoids storing long-lived AWS access keys in GitHub repository secrets.

---

## Repository Structure

```text
ecom-insight/
│
├── .github/
│   └── workflows/
│       ├── ci.yaml
│       └── deploy.yml
│
├── data/
│   ├── categories.json
│   ├── customers.json
│   ├── customer_addresses.json
│   ├── events.json
│   ├── inventory.json
│   ├── products.json
│   ├── product_categories.json
│   └── warehouse.json
│
├── docs/
│
├── ecom/
│   ├── config/
│   │   └── settings.py
│   │
│   ├── generators/
│   │   ├── customer_generator.py
│   │   ├── event_generator.py
│   │   ├── inventory_generator.py
│   │   ├── order_generator.py
│   │   ├── payment_generator.py
│   │   └── product_generator.py
│   │
│   ├── handlers/
│   │   └── lambda_handler.py
│   │
│   ├── producers/
│   │   └── kafka_producer.py
│   │
│   └── schemas/
│       ├── common.py
│       ├── customer.py
│       ├── inventory.py
│       ├── order.py
│       ├── payment.py
│       ├── product.py
│       └── shipment.py
│
├── pipelines/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── terraform/
│   ├── versions.tf
│   ├── providers.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── locals.tf
│   ├── backend.tf
│   ├── main.tf
│   └── ... infrastructure resource definitions
│
├── tests/
│   └── unit/
│       ├── test_common.py
│       ├── test_customer.py
│       ├── test_inventory.py
│       ├── test_order.py
│       ├── test_payment.py
│       ├── test_product.py
│       └── test_shipment.py
│
├── .dockerignore
├── .gitignore
├── .pre-commit-config.yaml
├── .python-version
├── Dockerfile
├── LICENSE
├── Makefile
├── main.py
├── pyproject.toml
└── uv.lock
```

---

## Local Development

### Prerequisites

- Python 3.13+
- uv
- Git
- Docker (for building the Lambda container image)
- AWS CLI (for AWS operations)
- Terraform (for infrastructure management)

### Clone the Repository

```bash
git clone https://github.com/ManishW315/ecom-insight.git

cd ecom-insight
```

### Install Dependencies

```bash
uv sync --all-groups
```

### Run Code Formatting

```bash
uv run ruff format .
```

### Run Lint Checks

```bash
uv run ruff check .
```

### Run Tests

```bash
uv run pytest
```

### Run All Quality Checks

```bash
make check
```

Refer to the Makefile for the available development commands.

---

## Configuration and Deployment

The application uses environment variables for runtime configuration.

Important configuration variables include:

| Variable | Purpose |
|---|---|
| `AWS_REGION` | AWS deployment region |
| `S3_STATE_BUCKET` | Generator state bucket |
| `S3_STATE_KEY` | Generator state object key |
| `KAFKA_BOOTSTRAP_SERVERS` | Confluent Kafka bootstrap endpoint |
| `KAFKA_TOPIC` | Kafka topic used by the producer |
| `KAFKA_API_KEY` | Confluent API key |
| `KAFKA_API_SECRET` | Confluent API secret |
| `ORDER_COUNT` | Number of orders generated per invocation |
| `CUSTOMER_COUNT` | Number of customers generated per invocation |
| `PRODUCT_COUNT` | Number of products generated per invocation |
| `PAYMENT_SUCCESS_RATE` | Configured payment success probability |


### AWS Deployment

The Lambda application is packaged as a Docker container image and deployed through Amazon ECR.

Terraform manages the AWS infrastructure.

### Databricks Deployment

Databricks pipelines are configured to consume the Kafka topic and process the Bronze, Silver, and Gold layers.

Confluent credentials are stored in a Databricks secret scope rather than embedded in pipeline source code.

The Databricks workspace, catalog, schemas, pipelines, Metric Views, dashboard, and job configuration are managed within the Databricks environment.

Deployment requires the appropriate AWS, Confluent Cloud, and Databricks accounts and permissions.

---

## Monitoring and Operations

The platform uses the monitoring capabilities of its underlying services.

| Service | Operational Monitoring |
|---|---|
| AWS Lambda | Invocation metrics, execution duration, errors and CloudWatch logs |
| EventBridge | Scheduled invocation status and execution history |
| Confluent Cloud | Topic messages, producer delivery and consumer activity |
| Databricks Bronze | Pipeline updates, ingestion progress and event logs |
| Databricks Silver | Transformation progress and pipeline failures |
| Databricks Gold | Job execution history and refresh status |
| Databricks SQL | Dashboard query and refresh behavior |
| AWS Cost Explorer | AWS service-level expenditure |

Operational checks should include:

- Failed Lambda invocations.
- Kafka producer delivery failures.
- Kafka consumer lag.
- Databricks pipeline failures.
- Unexpected duplicate or invalid events.
- Gold refresh failures.
- Dashboard freshness.
- Cloud resource costs.

---

## Engineering Considerations

The project incorporates several practical data engineering concepts.

| Area | Implementation |
|---|---|
| Event-driven ingestion | Kafka-based event streaming |
| Event contract | Common versioned event envelope |
| Producer reliability | Kafka acknowledgements and idempotent producer configuration |
| Stateful generation | S3-backed generator state |
| Incremental ingestion | Spark Structured Streaming |
| Storage reliability | Delta Lake |
| Data architecture | Bronze, Silver and Gold medallion layers |
| Historical processing | Event-history tables |
| Current-state processing | SCD Type 1 |
| Business analytics | Gold aggregation tables |
| Semantic layer | Databricks Metric Views |
| Orchestration | Continuous streaming pipelines and scheduled Gold refresh |
| Infrastructure management | Terraform |
| Automated deployment | GitHub Actions and AWS OIDC |

---

## Future Improvements

Potential extensions include:

- Automated data-quality monitoring and alerting.
- More comprehensive generator and integration tests.
- Explicit event replay and recovery demonstrations.
- Advanced schema evolution and compatibility handling.
- Kafka consumer-lag monitoring and alerting.
- Incremental Gold processing optimizations.
- Expanded business analytics and dashboard capabilities.
- More detailed operational runbooks.

These are potential extensions rather than prerequisites for the current platform.

---

Thanks for exploring EcomInsight. Happy building! 😄
