# claims-lambda-platform

## Upload artifacts to S3
```
 python .\upload_zip_multipart.py --zip-file-path ".\lambda_function.py" --bucket-name "ct-proclaim-dev-benadj-agentic-ai" --bucket-prefix "artifacts/sop_reasoner_lambda_1"
```

## Deploy the Lambda
```
python .\deploy_lambda_latest_artifact.py --s3-bucket-name "ct-proclaim-dev-benadj-agentic-ai" --s3-key-prefix "artifacts/sop_reasoner_lambda_1/" --lambda-name "agentic-claims-sop-reasoner-lambda"
```
## Upload multiple files to S3 from ONE folder 

```
python .\upload_directory_multipart.py --folder-path "C:\temp\artifacts" --bucket-name "ct-proclaim-dev-benadj-agentic-ai" --bucket-prefix "claims_json" 
```
