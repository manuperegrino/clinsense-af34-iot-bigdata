terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    dynamodb = "http://127.0.0.1:4566"
    sns      = "http://127.0.0.1:4566"
    firehose = "http://127.0.0.1:4566"
    lambda   = "http://127.0.0.1:4566"
    iam      = "http://127.0.0.1:4566"
    s3       = "http://127.0.0.1:9000"
  }
}

resource "aws_dynamodb_table" "clinsense_alertas" {
  name         = "clinsense-alertas"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "patient_id"
  range_key    = "ts"

  attribute {
    name = "patient_id"
    type = "S"
  }

  attribute {
    name = "ts"
    type = "S"
  }
}

resource "aws_sns_topic" "clinsense_plantao" {
  name = "clinsense-plantao-urgente"
}

resource "aws_kinesis_firehose_delivery_stream" "clinsense_firehose" {
  name        = "clinsense-firehose"
  destination = "extended_s3"

  extended_s3_configuration {
    role_arn            = "arn:aws:iam::000000000000:role/firehose-role"
    bucket_arn          = "arn:aws:s3:::clinsense-raw"
    buffering_size      = 1
    buffering_interval  = 60
    compression_format  = "UNCOMPRESSED"
  }
}

resource "aws_iam_role" "lambda_exec" {
  name = "clinsense-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_lambda_function" "clinsense_detector" {
  filename         = "../src/detector.zip"
  function_name    = "clinsense_detector"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "detector.handler"
  runtime          = "python3.11"
  source_code_hash = filebase64sha256("../src/detector.zip")
}
