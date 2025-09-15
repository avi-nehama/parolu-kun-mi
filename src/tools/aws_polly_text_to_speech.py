import boto3
import logging
import os
from pathlib import Path
from botocore.client import Config


logger = logging.getLogger("app")

# Language to voice ID mapping
LANGUAGE_VOICE_MAP = {
    "Spanish": "Enrique",
    "German": "Marlene",
    "English": "Amy",
}


def synthesize_speech(text, language="English", output_file="speech.mp3", voice_id="Enrique", region="us-east-2"):
    """
    Convert text to speech using AWS Polly and save as an MP3 file to S3.
    
    :param text: The input text to synthesize.
    :param output_file: Path to save the output audio locally (temporary).
    :param voice_id: Polly voice (e.g., Joanna, Matthew, Amy).
    :param region: AWS region where Polly is available.
    :return: Presigned URL to the uploaded audio file in S3
    """
    # Initialize boto3 Polly client
    polly = boto3.client("polly", region_name=region)
    
    # Initialize S3 client with AWS4 signature version
    s3_client = boto3.client(
        "s3", 
        region_name=region,
        config=boto3.session.Config(signature_version='s3v4')
    )
    bucket_name = os.getenv("S3_BUCKET_NAME")
    
    if not bucket_name:
        raise ValueError("S3_BUCKET_NAME environment variable is required")

    # Request speech synthesis
    response = polly.synthesize_speech(
        Engine="standard",
        LanguageCode="en-US",
        Text=text,
        OutputFormat="mp3",
        VoiceId=LANGUAGE_VOICE_MAP[language],
        
    )

    # Save audio stream to file
    if "AudioStream" in response:
        # Upload to S3
        try:
            # Extract filename from output_file path
            filename = Path(output_file).name
            s3_key = f"audio/{filename}"
            
            # Upload to S3
            s3_client.upload_file(output_file, bucket_name, s3_key)
            logger.info(f"✅ Speech uploaded to S3: s3://{bucket_name}/{s3_key}")
            
            # Generate presigned URL (valid for 1 hour) with AWS4 signature
            presigned_url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': s3_key},
                ExpiresIn=3600  # 1 hour
            )
            logger.info(f"✅ Presigned URL generated for S3 object: {s3_key}")
                        
            return presigned_url
            
        except Exception as e:
            logger.error(f"❌ Failed to upload to S3: {str(e)}")
            raise
    else:
        logger.error("❌ No AudioStream in response")
        raise ValueError("No AudioStream in Polly response")
