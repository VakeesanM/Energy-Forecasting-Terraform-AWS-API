import boto3
import time
import sys
import json

region = "us-east-1"
session = boto3.Session(profile_name="energy",  region_name=region)
sm = session.client('sagemaker')

bucket = sys.argv[1]


role_arn = session.client("iam").get_role(RoleName="AmazonSageMaker-ExecutionRole-20260624T184036")["Role"]["Arn"]
code_uri = f"s3://{bucket}/code/sourcedir.tar.gz"
image_uri = f"683313688378.dkr.ecr.{region}.amazonaws.com/sagemaker-xgboost:3.2-0"
job_name = f"Energy-Forecasting-{int(time.time())}"

sm.create_training_job(
    TrainingJobName=job_name,
    RoleArn=role_arn,
    AlgorithmSpecification = {"TrainingImage": image_uri, "TrainingInputMode": "File"},
    HyperParameters={
        "sagemaker_program": json.dumps("train.py"),
        "sagemaker_submit_directory": json.dumps(code_uri),
    },
    InputDataConfig=[{
        "ChannelName": "train",
        "ContentType": "text/csv",
        "DataSource": {"S3DataSource": {
            "S3DataType": "S3Prefix",
            "S3Uri": f"s3://{bucket}/data/",
        }},
    }],
    OutputDataConfig={"S3OutputPath": f"s3://{bucket}/output/"},
    ResourceConfig={"InstanceType": "ml.t3.medium", "InstanceCount": 1, "VolumeSizeInGB": 10},
    StoppingCondition={"MaxRuntimeInSeconds": 900},
    )

sm.get_waiter("training_job_completed_or_stopped").wait(TrainingJobName=job_name)
job = sm.describe_training_job(TrainingJobName=job_name)
print(job["TrainingJobStatus"], job.get("FailureReason", ""))
model_data = job["ModelArtifacts"]["S3ModelArtifacts"]