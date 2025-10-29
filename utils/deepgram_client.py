import logging
from deepgram import DeepgramClient, PrerecordedOptions, FileSource
from config import (
    DEEPGRAM_API_KEY,
    DEEPGRAM_MODEL,
    DEEPGRAM_LANGUAGE,
    DEEPGRAM_SMART_FORMAT,
    DEEPGRAM_PUNCTUATE,
    DEEPGRAM_PARAGRAPHS
)

logger = logging.getLogger(__name__)

def transcribe_audio_with_deepgram(audio_path: str) -> dict:
    """
    Transcribe audio file using Deepgram API
    
    Args:
        audio_path: Path to audio file
    
    Returns:
        Dict with 'text' (raw transcript) and 'metadata'
    """
    try:
        logger.info(f"Starting Deepgram transcription for: {audio_path}")
        
        # Initialize Deepgram client
        deepgram = DeepgramClient(DEEPGRAM_API_KEY)
        
        # Read audio file
        with open(audio_path, 'rb') as audio:
            buffer_data = audio.read()
        
        payload: FileSource = {
            "buffer": buffer_data,
        }
        
        # Configure transcription options
        options = PrerecordedOptions(
            model=DEEPGRAM_MODEL,
            language=DEEPGRAM_LANGUAGE,
            smart_format=DEEPGRAM_SMART_FORMAT,
            punctuate=DEEPGRAM_PUNCTUATE,
            paragraphs=DEEPGRAM_PARAGRAPHS,
            utterances=True,
            diarize=False  # Set to True if you need speaker diarization
        )
        
        # Make transcription request
        logger.info("Sending request to Deepgram API...")
        response = deepgram.listen.rest.v("1").transcribe_file(payload, options)
        
        # Extract transcript
        transcript_data = response.to_dict()
        
        # Get the main transcript text
        if transcript_data and 'results' in transcript_data:
            channels = transcript_data['results']['channels']
            if channels and len(channels) > 0:
                alternatives = channels[0]['alternatives']
                if alternatives and len(alternatives) > 0:
                    transcript_text = alternatives[0]['transcript']
                    
                    # Get paragraphs if available
                    paragraphs = alternatives[0].get('paragraphs', {})
                    
                    logger.info(f"Transcription completed. Length: {len(transcript_text)} characters")
                    
                    return {
                        'text': transcript_text,
                        'paragraphs': paragraphs,
                        'metadata': {
                            'model': DEEPGRAM_MODEL,
                            'language': DEEPGRAM_LANGUAGE,
                            'confidence': alternatives[0].get('confidence', 0)
                        }
                    }
        
        raise Exception("No transcript found in Deepgram response")
        
    except Exception as e:
        logger.error(f"Deepgram transcription failed: {str(e)}")
        raise


def format_deepgram_paragraphs(paragraphs_data: dict) -> str:
    """
    Format Deepgram paragraphs response into readable text
    
    Args:
        paragraphs_data: Paragraphs data from Deepgram
    
    Returns:
        Formatted text with paragraph breaks
    """
    if not paragraphs_data or 'paragraphs' not in paragraphs_data:
        return ""
    
    formatted_text = []
    for paragraph in paragraphs_data['paragraphs']:
        # Get all sentences in paragraph
        sentences = paragraph.get('sentences', [])
        paragraph_text = ' '.join([s.get('text', '') for s in sentences])
        formatted_text.append(paragraph_text)
    
    return '\n\n'.join(formatted_text)