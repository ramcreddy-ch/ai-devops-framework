# ============================================================
# AWS MSK (Managed Streaming for Kafka) Module
# ============================================================

resource "aws_msk_configuration" "main" {
  name              = "${var.cluster_name}-config"
  kafka_versions    = [var.kafka_version]
  server_properties = <<-EOT
    auto.create.topics.enable=${var.auto_create_topics}
    default.replication.factor=${var.replication_factor}
    min.insync.replicas=${var.min_insync_replicas}
    num.io.threads=8
    num.network.threads=5
    num.partitions=${var.default_partitions}
    num.replica.fetchers=2
    replica.lag.time.max.ms=30000
    socket.receive.buffer.bytes=102400
    socket.request.max.bytes=104857600
    socket.send.buffer.bytes=102400
    unclean.leader.election.enable=false
    log.retention.hours=${var.log_retention_hours}
    log.segment.bytes=${var.log_segment_bytes}
    zookeeper.session.timeout.ms=18000
  EOT
}

resource "aws_security_group" "msk" {
  name_prefix = "${var.cluster_name}-msk-"
  description = "MSK cluster security group"
  vpc_id      = var.vpc_id

  ingress {
    description     = "Kafka broker plaintext"
    from_port       = 9092
    to_port         = 9092
    protocol        = "tcp"
    security_groups = var.client_security_group_ids
  }

  ingress {
    description     = "Kafka broker TLS"
    from_port       = 9094
    to_port         = 9094
    protocol        = "tcp"
    security_groups = var.client_security_group_ids
  }

  ingress {
    description     = "Kafka broker SASL/SCRAM"
    from_port       = 9096
    to_port         = 9096
    protocol        = "tcp"
    security_groups = var.client_security_group_ids
  }

  ingress {
    description     = "JMX metrics"
    from_port       = 11001
    to_port         = 11002
    protocol        = "tcp"
    security_groups = var.client_security_group_ids
  }

  ingress {
    description = "Inter-broker communication"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    self        = true
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.tags, {
    Name = "${var.cluster_name}-msk-sg"
  })

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_kms_key" "msk" {
  count                   = var.create_kms_key ? 1 : 0
  description             = "MSK encryption key for ${var.cluster_name}"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = var.tags
}

resource "aws_cloudwatch_log_group" "msk" {
  name              = "/aws/msk/${var.cluster_name}"
  retention_in_days = 30

  tags = var.tags
}

resource "aws_msk_cluster" "main" {
  cluster_name           = var.cluster_name
  kafka_version          = var.kafka_version
  number_of_broker_nodes = var.broker_count

  broker_node_group_info {
    instance_type   = var.broker_instance_type
    client_subnets  = var.private_subnet_ids
    security_groups = [aws_security_group.msk.id]

    storage_info {
      ebs_storage_info {
        volume_size = var.broker_ebs_volume_size
      }
    }
  }

  configuration_info {
    arn      = aws_msk_configuration.main.arn
    revision = aws_msk_configuration.main.latest_revision
  }

  encryption_info {
    encryption_at_rest_kms_key_arn = var.create_kms_key ? aws_kms_key.msk[0].arn : null

    encryption_in_transit {
      client_broker = "TLS"
      in_cluster    = true
    }
  }

  open_monitoring {
    prometheus {
      jmx_exporter {
        enabled_in_broker = true
      }
      node_exporter {
        enabled_in_broker = true
      }
    }
  }

  logging_info {
    broker_logs {
      cloudwatch_logs {
        enabled   = true
        log_group = aws_cloudwatch_log_group.msk.name
      }
    }
  }

  enhanced_monitoring = "PER_TOPIC_PER_PARTITION"

  tags = merge(var.tags, {
    Name = var.cluster_name
  })
}
