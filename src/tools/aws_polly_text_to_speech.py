import boto3
import logging
from ..config import get_language

logger = logging.getLogger("app")

# Language to voice ID mapping
LANGUAGE_VOICE_MAP = {
    "Spanish": "Enrique",
    "German": "Marlene",
    "English": "Amy",
}


def synthesize_speech(text, output_file="speech.mp3", voice_id="Enrique", region="us-east-1"):
    """
    Convert text to speech using AWS Polly and save as an MP3 file.
    
    :param text: The input text to synthesize.
    :param output_file: Path to save the output audio.
    :param voice_id: Polly voice (e.g., Joanna, Matthew, Amy).
    :param region: AWS region where Polly is available.
    """
    # Initialize boto3 Polly client
    polly = boto3.client("polly", region_name=region)

    # Request speech synthesis
    response = polly.synthesize_speech(
        Engine="standard",
        LanguageCode="es-ES",
        Text=text,
        OutputFormat="mp3",
        VoiceId=LANGUAGE_VOICE_MAP[get_language()],
        
    )

    # Save audio stream to file
    if "AudioStream" in response:
        with open(output_file, "wb") as f:
            f.write(response["AudioStream"].read())
        logger.info(f"✅ Speech saved to {output_file}")
    else:
        logger.error("❌ No AudioStream in response")
