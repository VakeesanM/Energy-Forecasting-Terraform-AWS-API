output "bucket"{
    description = "Name of Data Bucket"
    value = aws_s3_bucket.data_bucket.bucket
}