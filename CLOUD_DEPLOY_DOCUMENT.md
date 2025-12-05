# AWS EKS Deployment Guide - API Test Suite

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Architecture Overview](#architecture-overview)
3. [AWS Infrastructure Setup](#aws-infrastructure-setup)
4. [Docker Image Build & Push](#docker-image-build--push)
5. [EKS Cluster Setup](#eks-cluster-setup)
6. [Application Deployment](#application-deployment)
7. [Verification & Testing](#verification--testing)
8. [Monitoring & Logging](#monitoring--logging)
9. [Scaling & Performance](#scaling--performance)
10. [Maintenance & Updates](#maintenance--updates)
11. [Troubleshooting](#troubleshooting)
12. [Cost Optimization](#cost-optimization)
13. [Security Best Practices](#security-best-practices)

---

## Prerequisites

### Required Tools

Install the following tools on your local machine:

#### 1. AWS CLI
```bash
# Windows (PowerShell)
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi

# Verify installation
aws --version
# Expected: aws-cli/2.x.x Python/3.x.x Windows/10 exe/AMD64
```

#### 2. kubectl
```bash
# Windows (PowerShell)
curl -LO "https://dl.k8s.io/release/v1.28.0/bin/windows/amd64/kubectl.exe"
Move-Item kubectl.exe C:\Windows\System32\

# Verify installation
kubectl version --client
```

#### 3. eksctl
```bash
# Windows (PowerShell)
choco install eksctl

# Or download from GitHub
curl -LO "https://github.com/weaveworks/eksctl/releases/latest/download/eksctl_Windows_amd64.zip"
Expand-Archive eksctl_Windows_amd64.zip -DestinationPath C:\eksctl
$env:PATH += ";C:\eksctl"

# Verify installation
eksctl version
```

#### 4. Docker Desktop
```bash
# Download from: https://www.docker.com/products/docker-desktop/
# Install and start Docker Desktop

# Verify installation
docker --version
docker-compose --version
```

#### 5. Helm (Optional but recommended)
```bash
# Windows (PowerShell)
choco install kubernetes-helm

# Verify installation
helm version
```

### AWS Account Requirements

- **IAM User/Role** with following permissions:
  - EC2 Full Access
  - EKS Full Access
  - ECR Full Access
  - CloudFormation Full Access
  - VPC Full Access
  - IAM Limited Access (for service roles)
  - EFS Full Access (for persistent storage)

- **AWS Region:** Choose a region (e.g., `us-east-1`, `us-west-2`)

### Configure AWS CLI

```bash
# Configure AWS credentials
aws configure

# Enter:
# AWS Access Key ID: YOUR_ACCESS_KEY
# AWS Secret Access Key: YOUR_SECRET_KEY
# Default region name: us-east-1
# Default output format: json

# Verify configuration
aws sts get-caller-identity
```

---

## Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        AWS Cloud                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                    VPC (10.0.0.0/16)                  │  │
│  │                                                       │  │
│  │  ┌──────────────┐           ┌──────────────┐        │  │
│  │  │ Public Subnet│           │Public Subnet │        │  │
│  │  │  10.0.1.0/24 │           │ 10.0.2.0/24  │        │  │
│  │  │              │           │              │        │  │
│  │  │   ┌──────┐   │           │   ┌──────┐   │        │  │
│  │  │   │ ALB  │───┼───────────┼───│ ALB  │   │        │  │
│  │  │   └──┬───┘   │           │   └──┬───┘   │        │  │
│  │  └──────┼───────┘           └──────┼───────┘        │  │
│  │         │                          │                │  │
│  │  ┌──────┼───────────────────────────┼──────────┐   │  │
│  │  │      │   EKS Control Plane       │          │   │  │
│  │  └──────┼───────────────────────────┼──────────┘   │  │
│  │         │                          │                │  │
│  │  ┌──────▼──────────┐       ┌───────▼──────────┐    │  │
│  │  │ Private Subnet  │       │ Private Subnet   │    │  │
│  │  │  10.0.3.0/24    │       │  10.0.4.0/24     │    │  │
│  │  │                 │       │                  │    │  │
│  │  │  ┌───────────┐  │       │  ┌───────────┐  │    │  │
│  │  │  │ EKS Node  │  │       │  │ EKS Node  │  │    │  │
│  │  │  │  Group    │  │       │  │  Group    │  │    │  │
│  │  │  │           │  │       │  │           │  │    │  │
│  │  │  │ ┌───────┐ │  │       │  │ ┌───────┐ │  │    │  │
│  │  │  │ │ Pod 1 │ │  │       │  │ │ Pod 2 │ │  │    │  │
│  │  │  │ └───────┘ │  │       │  │ └───────┘ │  │    │  │
│  │  │  └─────┬─────┘  │       │  └─────┬─────┘  │    │  │
│  │  └────────┼────────┘       └────────┼────────┘    │  │
│  │           │                         │              │  │
│  │           └─────────┬───────────────┘              │  │
│  │                     │                              │  │
│  │              ┌──────▼──────┐                       │  │
│  │              │     EFS     │                       │  │
│  │              │  (Storage)  │                       │  │
│  │              └─────────────┘                       │  │
│  └───────────────────────────────────────────────────┘  │
│                                                          │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │     ECR     │  │   Secrets    │  │ CloudWatch   │  │
│  │  (Registry) │  │   Manager    │  │  (Logging)   │  │
│  └─────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### Component Details

| Component | Description | Purpose |
|-----------|-------------|---------|
| **ALB** | Application Load Balancer | Routes external traffic to pods |
| **EKS Control Plane** | Managed Kubernetes control plane | Manages cluster operations |
| **EKS Node Group** | EC2 instances running pods | Compute resources |
| **ECR** | Elastic Container Registry | Stores Docker images |
| **EFS** | Elastic File System | Persistent storage for reports |
| **Secrets Manager** | AWS Secrets Manager | Stores sensitive credentials |
| **CloudWatch** | AWS CloudWatch | Logging and monitoring |

---

## AWS Infrastructure Setup

### Step 1: Create ECR Repository

```bash
# Set variables
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export ECR_REPO_NAME=api-test-suite

# Create ECR repository
aws ecr create-repository \
    --repository-name $ECR_REPO_NAME \
    --region $AWS_REGION \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256

# Expected output:
# {
#     "repository": {
#         "repositoryArn": "arn:aws:ecr:us-east-1:123456789012:repository/api-test-suite",
#         "registryId": "123456789012",
#         "repositoryName": "api-test-suite",
#         "repositoryUri": "123456789012.dkr.ecr.us-east-1.amazonaws.com/api-test-suite"
#     }
# }

# Save the repository URI
export ECR_REPO_URI=$(aws ecr describe-repositories \
    --repository-names $ECR_REPO_NAME \
    --region $AWS_REGION \
    --query 'repositories[0].repositoryUri' \
    --output text)

echo "ECR Repository URI: $ECR_REPO_URI"
```

### Step 2: Configure ECR Lifecycle Policy (Optional)

```bash
# Create lifecycle policy to retain only last 10 images
cat > ecr-lifecycle-policy.json << EOF
{
    "rules": [
        {
            "rulePriority": 1,
            "description": "Keep last 10 images",
            "selection": {
                "tagStatus": "any",
                "countType": "imageCountMoreThan",
                "countNumber": 10
            },
            "action": {
                "type": "expire"
            }
        }
    ]
}
EOF

aws ecr put-lifecycle-policy \
    --repository-name $ECR_REPO_NAME \
    --region $AWS_REGION \
    --lifecycle-policy-text file://ecr-lifecycle-policy.json
```

---

## Docker Image Build & Push

### Step 1: Build Docker Image Locally

```bash
# Navigate to project directory
cd C:\python-workspace\test-suite

# Build Docker image
docker build -t api-test-suite:latest .

# Expected output:
# Successfully built <image-id>
# Successfully tagged api-test-suite:latest

# Verify image
docker images | findstr api-test-suite
```

### Step 2: Test Docker Image Locally

```bash
# Run container locally
docker run -d -p 7860:7860 --name api-test-suite-test api-test-suite:latest

# Wait for startup
Start-Sleep -Seconds 10

# Test the endpoint
curl http://localhost:7860

# Check logs
docker logs api-test-suite-test

# Stop and remove test container
docker stop api-test-suite-test
docker rm api-test-suite-test
```

### Step 3: Test with Docker Compose

```bash
# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Step 4: Tag and Push to ECR

```bash
# Login to ECR
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO_URI

# Expected output:
# Login Succeeded

# Tag image with ECR URI
docker tag api-test-suite:latest $ECR_REPO_URI:latest
docker tag api-test-suite:latest $ECR_REPO_URI:v2.0.0

# Push images to ECR
docker push $ECR_REPO_URI:latest
docker push $ECR_REPO_URI:v2.0.0

# Verify images in ECR
aws ecr list-images --repository-name $ECR_REPO_NAME --region $AWS_REGION

# Expected output:
# {
#     "imageIds": [
#         {
#             "imageDigest": "sha256:...",
#             "imageTag": "latest"
#         },
#         {
#             "imageDigest": "sha256:...",
#             "imageTag": "v2.0.0"
#         }
#     ]
# }
```

---

## EKS Cluster Setup

### Step 1: Create EKS Cluster with eksctl

```bash
# Set cluster name
export CLUSTER_NAME=api-test-suite-cluster
export AWS_REGION=us-east-1

# Create cluster configuration file
cat > cluster-config.yaml << EOF
apiVersion: eksctl.io/v1alpha5
kind: ClusterConfig

metadata:
  name: $CLUSTER_NAME
  region: $AWS_REGION
  version: "1.28"

vpc:
  cidr: 10.0.0.0/16
  nat:
    gateway: Single  # Use "HighlyAvailable" for production

managedNodeGroups:
  - name: api-test-ng-1
    instanceType: t3.medium
    desiredCapacity: 2
    minSize: 2
    maxSize: 10
    volumeSize: 50
    privateNetworking: true
    labels:
      role: worker
      environment: production
    tags:
      nodegroup-role: worker
    iam:
      withAddonPolicies:
        imageBuilder: true
        autoScaler: true
        ebs: true
        efs: true
        albIngress: true
        cloudWatch: true

addons:
  - name: vpc-cni
    version: latest
  - name: coredns
    version: latest
  - name: kube-proxy
    version: latest
  - name: aws-ebs-csi-driver
    version: latest

cloudWatch:
  clusterLogging:
    enableTypes: ["*"]
EOF

# Create the EKS cluster (takes 15-20 minutes)
eksctl create cluster -f cluster-config.yaml

# Expected output:
# 2024-11-30 10:00:00 [ℹ]  eksctl version 0.x.x
# 2024-11-30 10:00:01 [ℹ]  using region us-east-1
# ...
# 2024-11-30 10:15:00 [✔]  EKS cluster "api-test-suite-cluster" in "us-east-1" region is ready
```

### Step 2: Verify Cluster Access

```bash
# Update kubeconfig
aws eks update-kubeconfig --region $AWS_REGION --name $CLUSTER_NAME

# Verify connection
kubectl get nodes

# Expected output:
# NAME                                          STATUS   ROLES    AGE   VERSION
# ip-10-0-3-123.us-east-1.compute.internal     Ready    <none>   5m    v1.28.x
# ip-10-0-4-124.us-east-1.compute.internal     Ready    <none>   5m    v1.28.x

# Check cluster info
kubectl cluster-info

# Check all resources
kubectl get all --all-namespaces
```

### Step 3: Install AWS Load Balancer Controller

```bash
# Download IAM policy
curl -O https://raw.githubusercontent.com/kubernetes-sigs/aws-load-balancer-controller/v2.6.0/docs/install/iam_policy.json

# Create IAM policy
aws iam create-policy \
    --policy-name AWSLoadBalancerControllerIAMPolicy \
    --policy-document file://iam_policy.json

# Create service account
eksctl create iamserviceaccount \
  --cluster=$CLUSTER_NAME \
  --namespace=kube-system \
  --name=aws-load-balancer-controller \
  --role-name AmazonEKSLoadBalancerControllerRole \
  --attach-policy-arn=arn:aws:iam::$AWS_ACCOUNT_ID:policy/AWSLoadBalancerControllerIAMPolicy \
  --approve

# Install AWS Load Balancer Controller using Helm
helm repo add eks https://aws.github.io/eks-charts
helm repo update

helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=$CLUSTER_NAME \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller

# Verify installation
kubectl get deployment -n kube-system aws-load-balancer-controller

# Expected output:
# NAME                           READY   UP-TO-DATE   AVAILABLE   AGE
# aws-load-balancer-controller   2/2     2            2           1m
```

### Step 4: Install EFS CSI Driver

```bash
# Create IAM policy for EFS
cat > efs-csi-driver-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "elasticfilesystem:DescribeAccessPoints",
        "elasticfilesystem:DescribeFileSystems",
        "elasticfilesystem:DescribeMountTargets",
        "elasticfilesystem:CreateAccessPoint",
        "elasticfilesystem:DeleteAccessPoint",
        "ec2:DescribeAvailabilityZones"
      ],
      "Resource": "*"
    }
  ]
}
EOF

aws iam create-policy \
    --policy-name AmazonEKS_EFS_CSI_Driver_Policy \
    --policy-document file://efs-csi-driver-policy.json

# Create service account for EFS CSI driver
eksctl create iamserviceaccount \
    --cluster=$CLUSTER_NAME \
    --namespace=kube-system \
    --name=efs-csi-controller-sa \
    --attach-policy-arn=arn:aws:iam::$AWS_ACCOUNT_ID:policy/AmazonEKS_EFS_CSI_Driver_Policy \
    --approve \
    --region=$AWS_REGION

# Install EFS CSI driver
kubectl apply -k "github.com/kubernetes-sigs/aws-efs-csi-driver/deploy/kubernetes/overlays/stable/?ref=release-1.7"

# Verify installation
kubectl get pods -n kube-system | findstr efs
```

### Step 5: Create EFS File System

```bash
# Get VPC ID
export VPC_ID=$(aws eks describe-cluster \
    --name $CLUSTER_NAME \
    --region $AWS_REGION \
    --query "cluster.resourcesVpcConfig.vpcId" \
    --output text)

echo "VPC ID: $VPC_ID"

# Get CIDR block
export CIDR_BLOCK=$(aws ec2 describe-vpcs \
    --vpc-ids $VPC_ID \
    --region $AWS_REGION \
    --query "Vpcs[0].CidrBlock" \
    --output text)

echo "CIDR Block: $CIDR_BLOCK"

# Create security group for EFS
export EFS_SG_ID=$(aws ec2 create-security-group \
    --group-name api-test-suite-efs-sg \
    --description "Security group for EFS mount targets" \
    --vpc-id $VPC_ID \
    --region $AWS_REGION \
    --query 'GroupId' \
    --output text)

echo "EFS Security Group ID: $EFS_SG_ID"

# Add ingress rule to allow NFS traffic
aws ec2 authorize-security-group-ingress \
    --group-id $EFS_SG_ID \
    --protocol tcp \
    --port 2049 \
    --cidr $CIDR_BLOCK \
    --region $AWS_REGION

# Create EFS file system
export EFS_ID=$(aws efs create-file-system \
    --performance-mode generalPurpose \
    --throughput-mode bursting \
    --encrypted \
    --region $AWS_REGION \
    --tags Key=Name,Value=api-test-suite-efs \
    --query 'FileSystemId' \
    --output text)

echo "EFS File System ID: $EFS_ID"

# Wait for EFS to become available
aws efs describe-file-systems \
    --file-system-id $EFS_ID \
    --region $AWS_REGION \
    --query 'FileSystems[0].LifeCycleState' \
    --output text

# Get subnet IDs
export SUBNET_IDS=$(aws ec2 describe-subnets \
    --filters "Name=vpc-id,Values=$VPC_ID" "Name=tag:aws:cloudformation:logical-id,Values=SubnetPrivate*" \
    --region $AWS_REGION \
    --query 'Subnets[*].SubnetId' \
    --output text)

echo "Subnet IDs: $SUBNET_IDS"

# Create mount targets in each subnet
for SUBNET_ID in $SUBNET_IDS; do
    echo "Creating mount target in subnet: $SUBNET_ID"
    aws efs create-mount-target \
        --file-system-id $EFS_ID \
        --subnet-id $SUBNET_ID \
        --security-groups $EFS_SG_ID \
        --region $AWS_REGION
done

# Wait for mount targets to become available (takes 2-3 minutes)
Start-Sleep -Seconds 180

# Verify mount targets
aws efs describe-mount-targets \
    --file-system-id $EFS_ID \
    --region $AWS_REGION

echo "EFS setup complete. File System ID: $EFS_ID"
```

---

## Application Deployment

### Step 1: Update Kubernetes Manifests

```bash
# Navigate to kubernetes directory
cd C:\python-workspace\test-suite\kubernetes

# Update deployment.yaml with correct ECR image URI
$ECR_IMAGE = "$ECR_REPO_URI:latest"
(Get-Content deployment.yaml) -replace '<AWS_ACCOUNT_ID>\.dkr\.ecr\.<AWS_REGION>\.amazonaws\.com/api-test-suite:latest', $ECR_IMAGE | Set-Content deployment.yaml

# Update storageclass.yaml with EFS file system ID
(Get-Content storageclass.yaml) -replace 'fs-XXXXXXXXX', $EFS_ID | Set-Content storageclass.yaml
```

### Step 2: Create Namespace

```bash
# Create namespace
kubectl apply -f namespace.yaml

# Verify namespace
kubectl get namespaces

# Expected output should include:
# NAME          STATUS   AGE
# api-testing   Active   5s
```

### Step 3: Deploy Storage Components

```bash
# Create StorageClass
kubectl apply -f storageclass.yaml

# Verify StorageClass
kubectl get storageclass

# Create PersistentVolumeClaims
kubectl apply -f pvc.yaml

# Verify PVCs
kubectl get pvc -n api-testing

# Expected output:
# NAME                        STATUS   VOLUME    CAPACITY   ACCESS MODES   STORAGECLASS   AGE
# api-test-reports-pvc        Bound    pvc-xxx   10Gi       RWX            efs-sc         10s
# api-test-generated-pvc      Bound    pvc-yyy   5Gi        RWX            efs-sc         10s
# api-test-postman-pvc        Bound    pvc-zzz   5Gi        RWX            efs-sc         10s
```

### Step 4: Deploy Secrets (Optional)

```bash
# Create secrets manually (recommended over YAML file)
kubectl create secret generic api-test-secrets \
    --from-literal=username=joydeep \
    --from-literal=password=123456 \
    -n api-testing

# Verify secrets
kubectl get secrets -n api-testing

# Describe secret (don't show values)
kubectl describe secret api-test-secrets -n api-testing
```

### Step 5: Deploy Application

```bash
# Deploy the application
kubectl apply -f deployment.yaml

# Check deployment status
kubectl get deployments -n api-testing

# Expected output:
# NAME             READY   UP-TO-DATE   AVAILABLE   AGE
# api-test-suite   2/2     2            2           30s

# Check pods
kubectl get pods -n api-testing

# Expected output:
# NAME                             READY   STATUS    RESTARTS   AGE
# api-test-suite-xxxxxxxxx-xxxxx   1/1     Running   0          30s
# api-test-suite-xxxxxxxxx-xxxxx   1/1     Running   0          30s

# Check pod logs
kubectl logs -f deployment/api-test-suite -n api-testing

# Expected output should show Gradio startup:
# ================================================================================
# API Testing Suite - Swagger/OpenAPI Integration
# ================================================================================
# * Running on http://0.0.0.0:7860
```

### Step 6: Deploy Service

```bash
# Create service
kubectl apply -f service.yaml

# Verify service
kubectl get svc -n api-testing

# Expected output:
# NAME                      TYPE           CLUSTER-IP      EXTERNAL-IP      PORT(S)        AGE
# api-test-suite-service    LoadBalancer   10.100.x.x      <pending>        80:30123/TCP   10s

# Wait for LoadBalancer to get external IP (takes 2-3 minutes)
kubectl get svc -n api-testing -w

# Once EXTERNAL-IP shows a DNS name:
# NAME                      TYPE           CLUSTER-IP      EXTERNAL-IP                                                              PORT(S)        AGE
# api-test-suite-service    LoadBalancer   10.100.x.x      a1234567890abcdef.us-east-1.elb.amazonaws.com                          80:30123/TCP   3m
```

### Step 7: Deploy Ingress (Optional - for custom domain)

```bash
# Update ingress.yaml with your domain
# Edit the file and replace "api-test-suite.yourdomain.com" with actual domain

# Apply ingress
kubectl apply -f ingress.yaml

# Verify ingress
kubectl get ingress -n api-testing

# Expected output:
# NAME                     CLASS   HOSTS                           ADDRESS                                                                 PORTS   AGE
# api-test-suite-ingress   alb     api-test-suite.yourdomain.com   k8s-apitesti-apitests-xxxxxxxxxx.us-east-1.elb.amazonaws.com          80      1m

# Get ALB address
kubectl get ingress -n api-testing -o jsonpath='{.items[0].status.loadBalancer.ingress[0].hostname}'

# Update your domain DNS to point to this ALB address
```

### Step 8: Deploy Horizontal Pod Autoscaler

```bash
# Deploy HPA
kubectl apply -f hpa.yaml

# Verify HPA
kubectl get hpa -n api-testing

# Expected output:
# NAME                  REFERENCE                   TARGETS         MINPODS   MAXPODS   REPLICAS   AGE
# api-test-suite-hpa    Deployment/api-test-suite   10%/70%, 20%/80%   2         10        2          30s
```

---

## Verification & Testing

### Step 1: Access the Application

```bash
# Get the LoadBalancer URL
$LOAD_BALANCER_URL = kubectl get svc api-test-suite-service -n api-testing -o jsonpath='{.status.loadBalancer.ingress[0].hostname}'

echo "Application URL: http://$LOAD_BALANCER_URL"

# Test the endpoint
curl http://$LOAD_BALANCER_URL

# Open in browser
Start-Process "http://$LOAD_BALANCER_URL"
```

### Step 2: Test Application Functionality

```bash
# Check if Gradio UI is accessible
curl -I http://$LOAD_BALANCER_URL

# Expected output:
# HTTP/1.1 200 OK
# Content-Type: text/html; charset=utf-8

# Test from PowerShell with timeout
$response = Invoke-WebRequest -Uri "http://$LOAD_BALANCER_URL" -TimeoutSec 10
$response.StatusCode
# Should return: 200
```

### Step 3: Verify Pod Health

```bash
# Check pod status
kubectl get pods -n api-testing -o wide

# Check pod details
kubectl describe pod -l app=api-test-suite -n api-testing

# Check pod logs
kubectl logs -l app=api-test-suite -n api-testing --tail=50

# Check resource usage
kubectl top pods -n api-testing
```

### Step 4: Verify Persistent Storage

```bash
# Get pod name
$POD_NAME = kubectl get pods -n api-testing -l app=api-test-suite -o jsonpath='{.items[0].metadata.name}'

# Check mounted volumes
kubectl exec -n api-testing $POD_NAME -- df -h

# Expected output should show mounted EFS volumes:
# Filesystem                                              Size  Used Avail Use% Mounted on
# 127.0.0.1:/                                             8.0E     0  8.0E   0% /app/reports
# 127.0.0.1:/                                             8.0E     0  8.0E   0% /app/generated_tests
# 127.0.0.1:/                                             8.0E     0  8.0E   0% /app/postman_collections

# Test write access
kubectl exec -n api-testing $POD_NAME -- touch /app/reports/test.txt
kubectl exec -n api-testing $POD_NAME -- ls -la /app/reports/
```

### Step 5: Test Application Features

```bash
# Get pod name for exec
$POD_NAME = kubectl get pods -n api-testing -l app=api-test-suite -o jsonpath='{.items[0].metadata.name}'

# Test Python and dependencies
kubectl exec -n api-testing $POD_NAME -- python --version
kubectl exec -n api-testing $POD_NAME -- pip list

# Test Gradio
kubectl exec -n api-testing $POD_NAME -- python -c "import gradio; print('Gradio version:', gradio.__version__)"

# Test pytest
kubectl exec -n api-testing $POD_NAME -- pytest --version
```

---

## Monitoring & Logging

### Step 1: CloudWatch Container Insights

```bash
# Enable Container Insights for the cluster
aws eks update-cluster-config \
    --region $AWS_REGION \
    --name $CLUSTER_NAME \
    --logging '{"clusterLogging":[{"types":["api","audit","authenticator","controllerManager","scheduler"],"enabled":true}]}'

# Install CloudWatch agent
kubectl apply -f https://raw.githubusercontent.com/aws-samples/amazon-cloudwatch-container-insights/latest/k8s-deployment-manifest-templates/deployment-mode/daemonset/container-insights-monitoring/quickstart/cwagent-fluentd-quickstart.yaml

# Verify installation
kubectl get pods -n amazon-cloudwatch
```

### Step 2: View Logs in CloudWatch

```bash
# Open CloudWatch console
Start-Process "https://console.aws.amazon.com/cloudwatch/home?region=$AWS_REGION#logsV2:log-groups"

# View logs for specific pod
$POD_NAME = kubectl get pods -n api-testing -l app=api-test-suite -o jsonpath='{.items[0].metadata.name}'

aws logs tail /aws/containerinsights/$CLUSTER_NAME/application --follow --filter-pattern "$POD_NAME"
```

### Step 3: Set Up CloudWatch Alarms

```bash
# Create SNS topic for alerts
aws sns create-topic --name api-test-suite-alerts --region $AWS_REGION

# Subscribe email to topic
aws sns subscribe \
    --topic-arn arn:aws:sns:$AWS_REGION:$AWS_ACCOUNT_ID:api-test-suite-alerts \
    --protocol email \
    --notification-endpoint your-email@example.com

# Create alarm for high CPU
aws cloudwatch put-metric-alarm \
    --alarm-name api-test-suite-high-cpu \
    --alarm-description "Alert when CPU exceeds 80%" \
    --metric-name CPUUtilization \
    --namespace AWS/EKS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2 \
    --alarm-actions arn:aws:sns:$AWS_REGION:$AWS_ACCOUNT_ID:api-test-suite-alerts

# Create alarm for pod failures
aws cloudwatch put-metric-alarm \
    --alarm-name api-test-suite-pod-failures \
    --alarm-description "Alert when pods are not ready" \
    --metric-name pod_number_of_containers \
    --namespace ContainerInsights \
    --statistic Average \
    --period 300 \
    --threshold 1 \
    --comparison-operator LessThanThreshold \
    --evaluation-periods 1 \
    --alarm-actions arn:aws:sns:$AWS_REGION:$AWS_ACCOUNT_ID:api-test-suite-alerts
```

### Step 4: Kubernetes Dashboard (Optional)

```bash
# Deploy Kubernetes Dashboard
kubectl apply -f https://raw.githubusercontent.com/kubernetes/dashboard/v2.7.0/aio/deploy/recommended.yaml

# Create admin user
cat > dashboard-admin.yaml << EOF
apiVersion: v1
kind: ServiceAccount
metadata:
  name: admin-user
  namespace: kubernetes-dashboard
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: admin-user
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: cluster-admin
subjects:
- kind: ServiceAccount
  name: admin-user
  namespace: kubernetes-dashboard
EOF

kubectl apply -f dashboard-admin.yaml

# Get token for dashboard login
kubectl -n kubernetes-dashboard create token admin-user

# Start proxy
kubectl proxy

# Access dashboard at:
# http://localhost:8001/api/v1/namespaces/kubernetes-dashboard/services/https:kubernetes-dashboard:/proxy/
```

---

## Scaling & Performance

### Manual Scaling

```bash
# Scale deployment manually
kubectl scale deployment api-test-suite -n api-testing --replicas=5

# Verify scaling
kubectl get deployment api-test-suite -n api-testing

# Scale node group
eksctl scale nodegroup --cluster=$CLUSTER_NAME --name=api-test-ng-1 --nodes=5 --region=$AWS_REGION
```

### Auto-Scaling Configuration

```bash
# HPA is already configured, but you can modify it:
kubectl edit hpa api-test-suite-hpa -n api-testing

# Update min/max replicas:
# minReplicas: 3
# maxReplicas: 15

# Check HPA status
kubectl get hpa api-test-suite-hpa -n api-testing -w

# Describe HPA for more details
kubectl describe hpa api-test-suite-hpa -n api-testing
```

### Load Testing

```bash
# Install Apache Bench or use hey
choco install apache-httpd

# Run load test
ab -n 10000 -c 100 http://$LOAD_BALANCER_URL/

# Or use hey (Go-based tool)
# Download from: https://github.com/rakyll/hey
hey -n 10000 -c 100 http://$LOAD_BALANCER_URL/

# Monitor during load test
kubectl top pods -n api-testing
kubectl get hpa -n api-testing -w
```

---

## Maintenance & Updates

### Update Application

```bash
# 1. Build new Docker image
docker build -t api-test-suite:v2.0.1 .

# 2. Tag and push to ECR
docker tag api-test-suite:v2.0.1 $ECR_REPO_URI:v2.0.1
docker tag api-test-suite:v2.0.1 $ECR_REPO_URI:latest
docker push $ECR_REPO_URI:v2.0.1
docker push $ECR_REPO_URI:latest

# 3. Update deployment
kubectl set image deployment/api-test-suite \
    api-test-suite=$ECR_REPO_URI:v2.0.1 \
    -n api-testing

# 4. Check rollout status
kubectl rollout status deployment/api-test-suite -n api-testing

# 5. Verify new pods
kubectl get pods -n api-testing

# If issues occur, rollback:
kubectl rollout undo deployment/api-test-suite -n api-testing
```

### Backup Strategy

```bash
# Backup Kubernetes manifests
kubectl get all -n api-testing -o yaml > backup-$(date +%Y%m%d).yaml

# Backup EFS data (create snapshot)
aws efs create-replication-configuration \
    --source-file-system-id $EFS_ID \
    --destinations Region=$AWS_REGION

# Backup secrets
kubectl get secret api-test-secrets -n api-testing -o yaml > secrets-backup-$(date +%Y%m%d).yaml
```

### Cluster Upgrade

```bash
# Check current version
kubectl version

# Upgrade control plane
eksctl upgrade cluster --name=$CLUSTER_NAME --region=$AWS_REGION --approve

# Upgrade node groups
eksctl upgrade nodegroup \
    --name=api-test-ng-1 \
    --cluster=$CLUSTER_NAME \
    --region=$AWS_REGION \
    --kubernetes-version=1.29

# Update add-ons
eksctl update addon --name vpc-cni --cluster $CLUSTER_NAME --region $AWS_REGION --force
eksctl update addon --name coredns --cluster $CLUSTER_NAME --region $AWS_REGION --force
eksctl update addon --name kube-proxy --cluster $CLUSTER_NAME --region $AWS_REGION --force
```

---

## Troubleshooting

### Common Issues

#### Issue 1: Pods Not Starting

```bash
# Check pod status
kubectl get pods -n api-testing

# Describe pod for events
kubectl describe pod <pod-name> -n api-testing

# Check logs
kubectl logs <pod-name> -n api-testing

# Common causes:
# - Image pull error: Check ECR permissions
# - Volume mount error: Check EFS mount targets
# - Resource limits: Check node capacity
```

#### Issue 2: Service Not Accessible

```bash
# Check service
kubectl get svc -n api-testing

# Check endpoints
kubectl get endpoints -n api-testing

# Check if pods are ready
kubectl get pods -n api-testing -o wide

# Test from within cluster
kubectl run -it --rm debug --image=busybox --restart=Never -- sh
wget -O- http://api-test-suite-service.api-testing.svc.cluster.local
```

#### Issue 3: EFS Mount Issues

```bash
# Check EFS mount targets
aws efs describe-mount-targets --file-system-id $EFS_ID

# Check security group rules
aws ec2 describe-security-groups --group-ids $EFS_SG_ID

# Check PVC status
kubectl get pvc -n api-testing

# Check StorageClass
kubectl get storageclass

# Describe PVC for errors
kubectl describe pvc api-test-reports-pvc -n api-testing
```

#### Issue 4: High CPU/Memory Usage

```bash
# Check resource usage
kubectl top pods -n api-testing
kubectl top nodes

# Check limits and requests
kubectl describe pod <pod-name> -n api-testing | findstr -i "limits\|requests"

# Increase resources in deployment.yaml:
# resources:
#   requests:
#     memory: "1Gi"
#     cpu: "1000m"
#   limits:
#     memory: "4Gi"
#     cpu: "4000m"

# Apply changes
kubectl apply -f deployment.yaml
```

#### Issue 5: Image Pull Errors

```bash
# Check ECR login
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO_URI

# Verify image exists
aws ecr describe-images --repository-name api-test-suite --region $AWS_REGION

# Check pod events
kubectl describe pod <pod-name> -n api-testing

# Verify IAM roles for node group
eksctl get iamserviceaccount --cluster $CLUSTER_NAME --region $AWS_REGION
```

### Debugging Commands

```bash
# Get all resources in namespace
kubectl get all -n api-testing

# Get events
kubectl get events -n api-testing --sort-by='.lastTimestamp'

# Exec into pod
kubectl exec -it <pod-name> -n api-testing -- /bin/bash

# Port forward to pod
kubectl port-forward <pod-name> -n api-testing 7860:7860

# Check DNS resolution
kubectl run -it --rm debug --image=busybox --restart=Never -- nslookup api-test-suite-service.api-testing.svc.cluster.local

# Check network policies
kubectl get networkpolicies -n api-testing
```

---

## Cost Optimization

### Cost Analysis

```bash
# Enable Cost Allocation Tags
aws ce get-cost-and-usage \
    --time-period Start=2024-11-01,End=2024-11-30 \
    --granularity MONTHLY \
    --metrics BlendedCost \
    --group-by Type=TAG,Key=eks:cluster-name

# View EKS costs
aws ce get-cost-and-usage \
    --time-period Start=2024-11-01,End=2024-11-30 \
    --granularity MONTHLY \
    --metrics BlendedCost \
    --filter file://cost-filter.json

# cost-filter.json:
{
  "Tags": {
    "Key": "eks:cluster-name",
    "Values": ["api-test-suite-cluster"]
  }
}
```

### Cost Optimization Strategies

#### 1. Use Spot Instances

```bash
# Create spot instance node group
cat > spot-nodegroup.yaml << EOF
apiVersion: eksctl.io/v1alpha5
kind: ClusterConfig

metadata:
  name: $CLUSTER_NAME
  region: $AWS_REGION

managedNodeGroups:
  - name: api-test-ng-spot
    instanceTypes: ["t3.medium", "t3a.medium", "t2.medium"]
    spot: true
    desiredCapacity: 2
    minSize: 1
    maxSize: 5
    labels:
      lifecycle: spot
    taints:
      - key: spotInstance
        value: "true"
        effect: NoSchedule
    tags:
      nodegroup-type: spot
EOF

eksctl create nodegroup -f spot-nodegroup.yaml
```

#### 2. Schedule Downscaling

```bash
# Create CronJob to scale down during off-hours
cat > schedule-scaler.yaml << EOF
apiVersion: batch/v1
kind: CronJob
metadata:
  name: scale-down-off-hours
  namespace: api-testing
spec:
  schedule: "0 22 * * *"  # 10 PM daily
  jobTemplate:
    spec:
      template:
        spec:
          serviceAccountName: deployment-scaler
          containers:
          - name: kubectl
            image: bitnami/kubectl:latest
            command:
            - /bin/sh
            - -c
            - kubectl scale deployment api-test-suite -n api-testing --replicas=1
          restartPolicy: OnFailure
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: scale-up-business-hours
  namespace: api-testing
spec:
  schedule: "0 8 * * *"  # 8 AM daily
  jobTemplate:
    spec:
      template:
        spec:
          serviceAccountName: deployment-scaler
          containers:
          - name: kubectl
            image: bitnami/kubectl:latest
            command:
            - /bin/sh
            - -c
            - kubectl scale deployment api-test-suite -n api-testing --replicas=2
          restartPolicy: OnFailure
EOF

kubectl apply -f schedule-scaler.yaml
```

#### 3. Right-Size Resources

```bash
# Install metrics server if not present
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Monitor resource usage over time
kubectl top pods -n api-testing --containers

# Adjust resources based on actual usage
kubectl set resources deployment api-test-suite -n api-testing \
    --requests=cpu=250m,memory=256Mi \
    --limits=cpu=1000m,memory=1Gi
```

### Estimated Monthly Costs

| Component | Configuration | Est. Monthly Cost |
|-----------|--------------|-------------------|
| EKS Control Plane | 1 cluster | $72 |
| EC2 Instances (t3.medium) | 2 nodes × 24/7 | $60 |
| EFS Storage | 20 GB | $6 |
| Data Transfer | 100 GB out | $9 |
| ALB | 1 load balancer | $23 |
| CloudWatch Logs | 10 GB | $5 |
| **Total** | | **~$175/month** |

**Note:** Costs can be reduced to ~$100/month with spot instances and off-hour scaling.

---

## Security Best Practices

### 1. Enable Pod Security Standards

```bash
# Create pod security policy
cat > pod-security-policy.yaml << EOF
apiVersion: v1
kind: Namespace
metadata:
  name: api-testing
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
EOF

kubectl apply -f pod-security-policy.yaml
```

### 2. Network Policies

```bash
# Create network policy
cat > network-policy.yaml << EOF
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-test-suite-netpol
  namespace: api-testing
spec:
  podSelector:
    matchLabels:
      app: api-test-suite
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: api-testing
    ports:
    - protocol: TCP
      port: 7860
  egress:
  - to:
    - namespaceSelector: {}
    ports:
    - protocol: TCP
      port: 443  # HTTPS
    - protocol: TCP
      port: 53   # DNS
EOF

kubectl apply -f network-policy.yaml
```

### 3. Secrets Management with AWS Secrets Manager

```bash
# Install External Secrets Operator
helm repo add external-secrets https://charts.external-secrets.io
helm install external-secrets \
    external-secrets/external-secrets \
    -n external-secrets-system \
    --create-namespace

# Create IAM policy for Secrets Manager
aws iam create-policy \
    --policy-name EKSSecretsManagerPolicy \
    --policy-document '{
      "Version": "2012-10-17",
      "Statement": [{
        "Effect": "Allow",
        "Action": [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret"
        ],
        "Resource": "arn:aws:secretsmanager:*:*:secret:api-test-suite/*"
      }]
    }'

# Create service account with IAM role
eksctl create iamserviceaccount \
    --name api-test-suite-sa \
    --namespace api-testing \
    --cluster $CLUSTER_NAME \
    --region $AWS_REGION \
    --attach-policy-arn arn:aws:iam::$AWS_ACCOUNT_ID:policy/EKSSecretsManagerPolicy \
    --approve
```

### 4. Enable Audit Logging

```bash
# Enable audit logging
aws eks update-cluster-config \
    --name $CLUSTER_NAME \
    --region $AWS_REGION \
    --logging '{"clusterLogging":[{"types":["api","audit","authenticator"],"enabled":true}]}'

# View audit logs
aws logs tail /aws/eks/$CLUSTER_NAME/cluster --follow
```

### 5. Regular Security Updates

```bash
# Scan images for vulnerabilities
aws ecr start-image-scan \
    --repository-name api-test-suite \
    --image-id imageTag=latest \
    --region $AWS_REGION

# Get scan results
aws ecr describe-image-scan-findings \
    --repository-name api-test-suite \
    --image-id imageTag=latest \
    --region $AWS_REGION

# Update base image regularly
# In Dockerfile, change FROM python:3.11-slim to latest patch version
```

---

## Cleanup & Decommission

### Delete Application

```bash
# Delete Kubernetes resources
kubectl delete -f kubernetes/hpa.yaml
kubectl delete -f kubernetes/ingress.yaml
kubectl delete -f kubernetes/service.yaml
kubectl delete -f kubernetes/deployment.yaml
kubectl delete -f kubernetes/pvc.yaml
kubectl delete -f kubernetes/storageclass.yaml
kubectl delete -f kubernetes/secrets.yaml
kubectl delete -f kubernetes/namespace.yaml

# Or delete entire namespace
kubectl delete namespace api-testing
```

### Delete EFS

```bash
# Delete mount targets first
$MOUNT_TARGETS = aws efs describe-mount-targets --file-system-id $EFS_ID --query 'MountTargets[*].MountTargetId' --output text

foreach ($MT in $MOUNT_TARGETS) {
    aws efs delete-mount-target --mount-target-id $MT --region $AWS_REGION
}

# Wait for mount targets to be deleted
Start-Sleep -Seconds 60

# Delete EFS file system
aws efs delete-file-system --file-system-id $EFS_ID --region $AWS_REGION

# Delete security group
aws ec2 delete-security-group --group-id $EFS_SG_ID --region $AWS_REGION
```

### Delete EKS Cluster

```bash
# Delete cluster (this will delete all resources including nodes)
eksctl delete cluster --name $CLUSTER_NAME --region $AWS_REGION

# This takes 10-15 minutes and will delete:
# - Node groups
# - Auto Scaling groups
# - Security groups
# - VPC (if created by eksctl)
# - CloudFormation stacks
```

### Delete ECR Repository

```bash
# Delete all images first
aws ecr batch-delete-image \
    --repository-name api-test-suite \
    --region $AWS_REGION \
    --image-ids $(aws ecr list-images --repository-name api-test-suite --region $AWS_REGION --query 'imageIds[*]' --output json)

# Delete repository
aws ecr delete-repository \
    --repository-name api-test-suite \
    --region $AWS_REGION \
    --force
```

### Clean Up IAM Roles and Policies

```bash
# List service accounts created by eksctl
eksctl get iamserviceaccount --cluster $CLUSTER_NAME --region $AWS_REGION

# Delete IAM policies
aws iam delete-policy --policy-arn arn:aws:iam::$AWS_ACCOUNT_ID:policy/AWSLoadBalancerControllerIAMPolicy
aws iam delete-policy --policy-arn arn:aws:iam::$AWS_ACCOUNT_ID:policy/AmazonEKS_EFS_CSI_Driver_Policy
aws iam delete-policy --policy-arn arn:aws:iam::$AWS_ACCOUNT_ID:policy/EKSSecretsManagerPolicy
```

---

## Quick Reference Commands

### Daily Operations

```bash
# Check cluster health
kubectl get nodes
kubectl get pods -n api-testing
kubectl get svc -n api-testing

# View logs
kubectl logs -f deployment/api-test-suite -n api-testing

# Scale application
kubectl scale deployment api-test-suite -n api-testing --replicas=3

# Update image
kubectl set image deployment/api-test-suite api-test-suite=$ECR_REPO_URI:v2.0.1 -n api-testing

# Restart deployment
kubectl rollout restart deployment/api-test-suite -n api-testing

# Check resource usage
kubectl top pods -n api-testing
kubectl top nodes
```

### Emergency Commands

```bash
# Force delete stuck pod
kubectl delete pod <pod-name> -n api-testing --grace-period=0 --force

# Drain node for maintenance
kubectl drain <node-name> --ignore-daemonsets --delete-emptydir-data

# Cordon node (prevent scheduling)
kubectl cordon <node-name>

# Uncordon node
kubectl uncordon <node-name>

# Get cluster events
kubectl get events --all-namespaces --sort-by='.lastTimestamp'
```

---

## Appendix

### A. Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `GRADIO_SERVER_NAME` | Server bind address | `0.0.0.0` | No |
| `GRADIO_SERVER_PORT` | Server port | `7860` | No |
| `PYTHONUNBUFFERED` | Disable Python buffering | `1` | No |
| `DEFAULT_API_URL` | Default API URL | - | No |
| `DEFAULT_USERNAME` | Default username | - | No |
| `DEFAULT_PASSWORD` | Default password | - | No |

### B. Port Reference

| Port | Service | Protocol |
|------|---------|----------|
| 7860 | Gradio UI | HTTP |
| 443 | HTTPS (ALB) | HTTPS |
| 80 | HTTP (ALB) | HTTP |
| 2049 | EFS | NFS |

### C. AWS Service Endpoints

```
ECR: https://<account-id>.dkr.ecr.<region>.amazonaws.com
EKS: https://eks.<region>.amazonaws.com
EFS: https://elasticfilesystem.<region>.amazonaws.com
Secrets Manager: https://secretsmanager.<region>.amazonaws.com
CloudWatch: https://logs.<region>.amazonaws.com
```

### D. Useful Links

- **EKS Documentation:** https://docs.aws.amazon.com/eks/
- **kubectl Cheat Sheet:** https://kubernetes.io/docs/reference/kubectl/cheatsheet/
- **eksctl Documentation:** https://eksctl.io/
- **Gradio Documentation:** https://gradio.app/docs/
- **AWS CLI Reference:** https://docs.aws.amazon.com/cli/

---

## Summary

You now have a complete, production-ready deployment of the API Test Suite on AWS EKS with:

✅ **Containerized application** with multi-stage Docker build  
✅ **Kubernetes orchestration** with deployments, services, and ingress  
✅ **Persistent storage** using EFS for reports and collections  
✅ **Auto-scaling** with HPA based on CPU and memory  
✅ **Load balancing** with AWS ALB  
✅ **Monitoring** with CloudWatch Container Insights  
✅ **Security** with IAM roles, secrets management, and network policies  
✅ **Cost optimization** strategies  

**Next Steps:**
1. Set up CI/CD pipeline for automated deployments
2. Configure custom domain with Route 53
3. Enable SSL/TLS with ACM certificates
4. Implement backup and disaster recovery procedures
5. Set up multi-region deployment for high availability

---

**Document Version:** 1.0  
**Last Updated:** November 30, 2024  
**Author:** API Test Suite Team  
**Support:** For issues or questions, refer to the Troubleshooting section or create a GitHub issue.
