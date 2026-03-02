# ============================================================
# AWS IAM Module
# ============================================================
# Creates IAM roles and policies for platform services.
# ============================================================

# --- Platform Admin Role ---
resource "aws_iam_role" "platform_admin" {
  name = "${var.project_name}-platform-admin"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        AWS = var.trusted_account_arns
      }
      Condition = {
        Bool = { "aws:MultiFactorAuthPresent" = "true" }
      }
    }]
  })

  max_session_duration = 7200

  tags = merge(var.tags, {
    Role = "platform-admin"
  })
}

# --- CI/CD Pipeline Role ---
resource "aws_iam_role" "cicd_pipeline" {
  name = "${var.project_name}-cicd-pipeline"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRoleWithWebIdentity"
        Effect = "Allow"
        Principal = {
          Federated = var.oidc_provider_arn
        }
        Condition = {
          StringLike = {
            "${var.oidc_provider_url}:sub" = "system:serviceaccount:cicd:*"
          }
        }
      },
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "codebuild.amazonaws.com"
        }
      }
    ]
  })

  tags = merge(var.tags, {
    Role = "cicd-pipeline"
  })
}

resource "aws_iam_role_policy" "cicd_pipeline" {
  name = "${var.project_name}-cicd-pipeline-policy"
  role = aws_iam_role.cicd_pipeline.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ECRAccess"
        Effect = "Allow"
        Action = [
          "ecr:GetAuthorizationToken",
          "ecr:BatchCheckLayerAvailability",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage",
          "ecr:PutImage",
          "ecr:InitiateLayerUpload",
          "ecr:UploadLayerPart",
          "ecr:CompleteLayerUpload",
        ]
        Resource = "*"
      },
      {
        Sid    = "EKSAccess"
        Effect = "Allow"
        Action = [
          "eks:DescribeCluster",
          "eks:ListClusters",
        ]
        Resource = "*"
      },
      {
        Sid    = "S3StateAccess"
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket",
        ]
        Resource = [
          "arn:aws:s3:::${var.project_name}-terraform-state",
          "arn:aws:s3:::${var.project_name}-terraform-state/*",
        ]
      },
    ]
  })
}

# --- Monitoring Role (IRSA) ---
resource "aws_iam_role" "monitoring" {
  name = "${var.project_name}-monitoring"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRoleWithWebIdentity"
      Effect = "Allow"
      Principal = {
        Federated = var.oidc_provider_arn
      }
      Condition = {
        StringEquals = {
          "${var.oidc_provider_url}:sub" = "system:serviceaccount:monitoring:prometheus"
        }
      }
    }]
  })

  tags = merge(var.tags, {
    Role = "monitoring"
  })
}

resource "aws_iam_role_policy" "monitoring" {
  name = "${var.project_name}-monitoring-policy"
  role = aws_iam_role.monitoring.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "cloudwatch:GetMetricData",
        "cloudwatch:ListMetrics",
        "cloudwatch:GetMetricStatistics",
        "logs:GetLogEvents",
        "logs:DescribeLogGroups",
        "logs:DescribeLogStreams",
        "tag:GetResources",
      ]
      Resource = "*"
    }]
  })
}

# --- Kafka Client Role (IRSA) ---
resource "aws_iam_role" "kafka_client" {
  name = "${var.project_name}-kafka-client"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRoleWithWebIdentity"
      Effect = "Allow"
      Principal = {
        Federated = var.oidc_provider_arn
      }
      Condition = {
        StringLike = {
          "${var.oidc_provider_url}:sub" = "system:serviceaccount:kafka:*"
        }
      }
    }]
  })

  tags = merge(var.tags, {
    Role = "kafka-client"
  })
}
