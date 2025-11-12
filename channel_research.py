#!/usr/bin/env python3
"""
Channel Research Script
Extract information about YouTube channels using yt-dlp
"""

import json
import subprocess
import sys
from datetime import datetime
from typing import Dict, List, Optional


def get_channel_info(channel_url: str) -> Optional[Dict]:
    """
    Extract channel information using yt-dlp

    Args:
        channel_url: YouTube channel URL

    Returns:
        Dictionary containing channel information
    """
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--playlist-end', '5',  # Get first 5 videos for sample
            '--skip-download',
            channel_url
        ]

        print(f"Fetching channel info from: {channel_url}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)

        # Parse JSON lines (one per video)
        videos = []
        for line in result.stdout.strip().split('\n'):
            if line:
                videos.append(json.loads(line))

        if not videos:
            print("No videos found")
            return None

        # Extract channel info from first video
        first_video = videos[0]

        channel_info = {
            'channel_name': first_video.get('channel', 'Unknown'),
            'channel_id': first_video.get('channel_id', 'Unknown'),
            'channel_url': first_video.get('channel_url', channel_url),
            'uploader': first_video.get('uploader', 'Unknown'),
            'subscriber_count': first_video.get('channel_follower_count', 'Unknown'),
            'sample_videos': [],
            'total_videos_checked': len(videos),
            'extraction_date': datetime.now().isoformat()
        }

        # Add sample video information
        for video in videos[:5]:
            video_info = {
                'title': video.get('title', 'Unknown'),
                'video_id': video.get('id', 'Unknown'),
                'url': video.get('webpage_url', 'Unknown'),
                'duration': video.get('duration', 0),
                'view_count': video.get('view_count', 0),
                'upload_date': video.get('upload_date', 'Unknown'),
                'description': video.get('description', '')[:200],  # First 200 chars
                'has_subtitles': bool(video.get('subtitles')),
                'has_auto_captions': bool(video.get('automatic_captions')),
            }
            channel_info['sample_videos'].append(video_info)

        return channel_info

    except subprocess.CalledProcessError as e:
        print(f"Error fetching channel info: {e}")
        print(f"stderr: {e.stderr}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def get_playlist_info(playlist_url: str) -> Optional[Dict]:
    """
    Extract playlist information using yt-dlp

    Args:
        playlist_url: YouTube playlist URL

    Returns:
        Dictionary containing playlist information
    """
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--flat-playlist',
            '--skip-download',
            playlist_url
        ]

        print(f"Fetching playlist info from: {playlist_url}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)

        # Parse JSON lines
        videos = []
        for line in result.stdout.strip().split('\n'):
            if line:
                videos.append(json.loads(line))

        if not videos:
            print("No videos found in playlist")
            return None

        first_video = videos[0]

        playlist_info = {
            'playlist_title': first_video.get('playlist_title', 'Unknown'),
            'playlist_id': first_video.get('playlist_id', 'Unknown'),
            'playlist_url': playlist_url,
            'channel_name': first_video.get('channel', 'Unknown'),
            'channel_id': first_video.get('channel_id', 'Unknown'),
            'total_videos': len(videos),
            'video_ids': [v.get('id') for v in videos],
            'extraction_date': datetime.now().isoformat()
        }

        return playlist_info

    except subprocess.CalledProcessError as e:
        print(f"Error fetching playlist info: {e}")
        print(f"stderr: {e.stderr}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def save_to_json(data: Dict, filename: str):
    """Save data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Data saved to: {filename}")


def print_channel_summary(info: Dict):
    """Print a formatted summary of channel information"""
    print("\n" + "="*80)
    print(f"CHANNEL: {info['channel_name']}")
    print("="*80)
    print(f"Channel ID: {info['channel_id']}")
    print(f"Channel URL: {info['channel_url']}")
    print(f"Subscribers: {info['subscriber_count']}")
    print(f"Videos Checked: {info['total_videos_checked']}")
    print(f"\nSample Videos:")
    print("-"*80)

    for i, video in enumerate(info['sample_videos'], 1):
        print(f"\n{i}. {video['title']}")
        print(f"   URL: {video['url']}")
        print(f"   Duration: {video['duration']}s | Views: {video['view_count']}")
        print(f"   Upload Date: {video['upload_date']}")
        print(f"   Subtitles: {'Yes' if video['has_subtitles'] else 'No'} | "
              f"Auto-captions: {'Yes' if video['has_auto_captions'] else 'No'}")
    print("="*80 + "\n")


def print_playlist_summary(info: Dict):
    """Print a formatted summary of playlist information"""
    print("\n" + "="*80)
    print(f"PLAYLIST: {info['playlist_title']}")
    print("="*80)
    print(f"Playlist ID: {info['playlist_id']}")
    print(f"Playlist URL: {info['playlist_url']}")
    print(f"Channel: {info['channel_name']}")
    print(f"Total Videos: {info['total_videos']}")
    print("="*80 + "\n")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python channel_research.py <channel_or_playlist_url>")
        print("\nExamples:")
        print("  python channel_research.py https://www.youtube.com/@MaharOfficialMovies")
        print("  python channel_research.py https://www.youtube.com/playlist?list=PLu0kCrj2np4scIVu-gXRY3xKZzMOTgpaW")
        sys.exit(1)

    url = sys.argv[1]

    # Determine if it's a playlist or channel
    if 'playlist' in url or 'list=' in url:
        print("Detected playlist URL")
        info = get_playlist_info(url)
        if info:
            print_playlist_summary(info)
            save_to_json(info, f"playlist_{info['playlist_id']}.json")
    else:
        print("Detected channel URL")
        info = get_channel_info(url)
        if info:
            print_channel_summary(info)
            save_to_json(info, f"channel_{info['channel_id']}.json")


if __name__ == '__main__':
    main()
