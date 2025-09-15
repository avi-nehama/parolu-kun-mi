import boto3
import logging
import os
from pathlib import Path

logger = logging.getLogger("app")

# Language to voice ID mapping
LANGUAGE_VOICE_MAP = {
    "Spanish": "Enrique",
    "German": "Marlene",
    "English": "Amy",
}


def synthesize_speech(text, language="English", output_file="speech.mp3", voice_id="Enrique", region="us-east-1"):
    """
    Convert text to speech using AWS Polly and save as an MP3 file to S3.
    
    :param text: The input text to synthesize.
    :param output_file: Path to save the output audio locally (temporary).
    :param voice_id: Polly voice (e.g., Joanna, Matthew, Amy).
    :param region: AWS region where Polly is available.
    :return: S3 key of the uploaded audio file
    """
    # Initialize boto3 Polly client
    polly = boto3.client("polly", region_name=region)
    
    # Initialize S3 client
    s3_client = boto3.client("s3", region_name=region)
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
        # Save locally first
        with open(output_file, "wb") as f:
            f.write(response["AudioStream"].read())
        logger.info(f"✅ Speech saved locally to {output_file}")
        
        # Upload to S3
        try:
            # Extract filename from output_file path
            filename = Path(output_file).name
            s3_key = f"audio/{filename}"
            
            # Upload to S3
            s3_client.upload_file(output_file, bucket_name, s3_key)
            logger.info(f"✅ Speech uploaded to S3: s3://{bucket_name}/{s3_key}")
            
            # Clean up local file
            os.remove(output_file)
            logger.info(f"✅ Local file cleaned up: {output_file}")
            
            return s3_key
            
        except Exception as e:
            logger.error(f"❌ Failed to upload to S3: {str(e)}")
            raise
    else:
        logger.error("❌ No AudioStream in response")
        raise ValueError("No AudioStream in Polly response")
