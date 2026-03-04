from googleapiclient.discovery import build
from dotenv import load_dotenv
import os

load_dotenv()

def get_youtube_client():
    return build(
        'youtube', 'v3',
        developerKey=os.getenv('YOUTUBE_API_KEY')
    )