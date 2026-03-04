from youtube_client import get_youtube_client

yt = get_youtube_client()

def search_artist(name: str):
    """Search for an artist's YouTube channel by name."""
    response = yt.search().list(
        q=name,
        part='snippet',
        type='channel',
        maxResults=1
    ).execute()

    items = response.get('items', [])
    if not items:
        return None

    channel_id = items[0]['snippet']['channelId']

    stats = yt.channels().list(
        id=channel_id,
        part='snippet,statistics'
    ).execute()

    return stats['items'][0] if stats['items'] else None


def get_top_videos(channel_id: str, max_results: int = 10):
    """Return most popular videos for a channel."""
    response = yt.search().list(
        channelId=channel_id,
        part='snippet',
        order='viewCount',
        type='video',
        maxResults=max_results
    ).execute()

    items = response.get('items', [])
    if not items:
        return []

    video_ids = [item['id']['videoId'] for item in items]

    stats = yt.videos().list(
        id=','.join(video_ids),
        part='statistics,snippet'
    ).execute()

    return stats.get('items', [])