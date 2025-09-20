import boto3
import logging
import os
from pathlib import Path
import uuid

logger = logging.getLogger("app")

# Language to voice ID mapping
LANGUAGE_VOICE_MAP = {
    "Spanish": "Enrique",
    "German": "Marlene",
    "English": "Amy",
}


def synthesize_speech(text: str, language: str = "English", voice_id: str = "Enrique"):
    """
    Convert text to speech using AWS Polly and save as an MP3 file to S3.
    
    :param text: The input text to synthesize.
    :param voice_id: Polly voice (e.g., Joanna, Matthew, Amy).
    :return: Presigned URL to the uploaded audio file in S3
    """
    region = "us-east-2"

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

    audio_stream = response['AudioStream']
    audio_filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"


    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=audio_filename,
            Body=audio_stream.read(),  # Read the entire audio stream
            ContentType=f'audio/mp3' # Set the correct content type
        )            
        
        # Generate presigned URL (valid for 1 hour) with AWS4 signature
        presigned_url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': audio_filename},
                ExpiresIn=3600  # 1 hour
        )
                        
        return presigned_url
            
    except Exception as e:
        logger.error(f"❌ Failed to handle speech file: {str(e)}")
        raise
  