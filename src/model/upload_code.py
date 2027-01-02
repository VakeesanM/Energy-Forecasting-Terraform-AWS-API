import tarfile
import boto3
import sys

from pathlib import Path
LOC = Path(__file__).resolve().parent

session = boto3.Session(profile_name="energy")
s3 = session.client('s3')

bucket = sys.argv[1]
region = "us-east-1"
with tarfile.open(LOC/"sourcedir.tar.gz", "w:gz") as tar:
    tar.add(LOC/"train.py")
    tar.add(LOC/"inference.py")

s3.upload_file(str(LOC/"sourcedir.tar.gz"), bucket, "code/sourcedir.tar.gz")
code_uri = f"s3://{bucket}/code/sourcedir.tar.gz"

# This registry account ID is specific to us-west-2
image_uri = f"246618743249.dkr.ecr.{region}.amazonaws.com/sagemaker-xgboost:3.2-0"