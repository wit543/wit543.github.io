#!/usr/bin/env python3
"""
Subtitle Checker Script
Check subtitle availability and type (auto-generated vs manual) for YouTube videos
"""

import json
import subprocess
import sys
from typing import Dict, List, Optional


def check_video_subtitles(video_url: str) -> Optional[Dict]:
    """
    Check subtitle availability for a YouTube video

    Args:
        video_url: YouTube video URL or video ID

    Returns:
        Dictionary containing subtitle information
    """
    try:
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--skip-download',
            '--write-auto-sub',
            '--list-subs',
            video_url
        ]

        print(f"Checking subtitles for: {video_url}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)

        # Parse video metadata
        video_data = json.loads(result.stdout)

        subtitle_info = {
            'video_id': video_data.get('id', 'Unknown'),
            'title': video_data.get('title', 'Unknown'),
            'url': video_data.get('webpage_url', video_url),
            'channel': video_data.get('channel', 'Unknown'),
            'duration': video_data.get('duration', 0),
            'manual_subtitles': {},
            'auto_captions': {},
            'has_manual_subtitles': False,
            'has_auto_captions': False,
            'subtitle_languages': []
        }

        # Check for manual subtitles
        if video_data.get('subtitles'):
            subtitle_info['has_manual_subtitles'] = True
            subtitle_info['manual_subtitles'] = video_data['subtitles']
            subtitle_info['subtitle_languages'].extend(video_data['subtitles'].keys())

        # Check for auto-generated captions
        if video_data.get('automatic_captions'):
            subtitle_info['has_auto_captions'] = True
            subtitle_info['auto_captions'] = video_data['automatic_captions']
            # Don't add auto captions to subtitle_languages if manual subs exist

        # Deduplicate languages
        subtitle_info['subtitle_languages'] = list(set(subtitle_info['subtitle_languages']))

        return subtitle_info

    except subprocess.CalledProcessError as e:
        print(f"Error checking subtitles: {e}")
        print(f"stderr: {e.stderr}")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def check_playlist_subtitles(playlist_url: str, limit: int = None) -> List[Dict]:
    """
    Check subtitles for all videos in a playlist

    Args:
        playlist_url: YouTube playlist URL
        limit: Maximum number of videos to check (None for all)

    Returns:
        List of dictionaries containing subtitle information
    """
    try:
        # First get playlist video IDs
        cmd = [
            'yt-dlp',
            '--dump-json',
            '--flat-playlist',
            '--skip-download',
            playlist_url
        ]

        if limit:
            cmd.extend(['--playlist-end', str(limit)])

        print(f"Fetching playlist videos from: {playlist_url}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)

        # Parse video IDs
        video_ids = []
        for line in result.stdout.strip().split('\n'):
            if line:
                data = json.loads(line)
                video_ids.append(data.get('id'))

        print(f"Found {len(video_ids)} videos in playlist")

        # Check subtitles for each video
        subtitle_results = []
        for i, video_id in enumerate(video_ids, 1):
            print(f"\nChecking video {i}/{len(video_ids)}: {video_id}")
            info = check_video_subtitles(video_id)
            if info:
                subtitle_results.append(info)

        return subtitle_results

    except subprocess.CalledProcessError as e:
        print(f"Error checking playlist: {e}")
        print(f"stderr: {e.stderr}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []


def print_subtitle_summary(info: Dict):
    """Print a formatted summary of subtitle information"""
    print("\n" + "="*80)
    print(f"VIDEO: {info['title']}")
    print("="*80)
    print(f"Video ID: {info['video_id']}")
    print(f"URL: {info['url']}")
    print(f"Channel: {info['channel']}")
    print(f"Duration: {info['duration']}s")
    print("-"*80)

    print(f"\nManual Subtitles: {'✓ YES' if info['has_manual_subtitles'] else '✗ NO'}")
    if info['has_manual_subtitles']:
        print(f"Languages: {', '.join(info['manual_subtitles'].keys())}")
        for lang, formats in info['manual_subtitles'].items():
            print(f"  - {lang}: {len(formats)} format(s)")

    print(f"\nAuto-Generated Captions: {'✓ YES' if info['has_auto_captions'] else '✗ NO'}")
    if info['has_auto_captions']:
        print(f"Languages: {', '.join(info['auto_captions'].keys())}")
        for lang, formats in info['auto_captions'].items():
            print(f"  - {lang}: {len(formats)} format(s)")

    print("\n" + "="*80 + "\n")


def print_playlist_subtitle_summary(results: List[Dict]):
    """Print a summary of subtitles across playlist"""
    print("\n" + "="*80)
    print(f"PLAYLIST SUBTITLE SUMMARY")
    print("="*80)
    print(f"Total Videos: {len(results)}")

    manual_count = sum(1 for r in results if r['has_manual_subtitles'])
    auto_count = sum(1 for r in results if r['has_auto_captions'])
    no_subs_count = len(results) - manual_count - auto_count

    print(f"Videos with Manual Subtitles: {manual_count} ({manual_count/len(results)*100:.1f}%)")
    print(f"Videos with Auto Captions Only: {auto_count} ({auto_count/len(results)*100:.1f}%)")
    print(f"Videos without Subtitles: {no_subs_count} ({no_subs_count/len(results)*100:.1f}%)")

    print("\n" + "-"*80)
    print("Individual Videos:")
    print("-"*80)

    for i, info in enumerate(results, 1):
        status = "✓ Manual" if info['has_manual_subtitles'] else \
                 "⚠ Auto-only" if info['has_auto_captions'] else \
                 "✗ None"
        print(f"{i}. [{status}] {info['title'][:60]}")
        if info['subtitle_languages']:
            print(f"   Languages: {', '.join(info['subtitle_languages'])}")

    print("="*80 + "\n")


def save_to_json(data, filename: str):
    """Save data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Data saved to: {filename}")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python check_subtitles.py <video_or_playlist_url> [--limit N]")
        print("\nExamples:")
        print("  python check_subtitles.py https://www.youtube.com/watch?v=VIDEO_ID")
        print("  python check_subtitles.py https://www.youtube.com/playlist?list=PLAYLIST_ID")
        print("  python check_subtitles.py https://www.youtube.com/playlist?list=PLAYLIST_ID --limit 10")
        sys.exit(1)

    url = sys.argv[1]
    limit = None

    # Check for limit argument
    if '--limit' in sys.argv:
        try:
            limit_idx = sys.argv.index('--limit')
            limit = int(sys.argv[limit_idx + 1])
        except (IndexError, ValueError):
            print("Error: --limit requires a numeric value")
            sys.exit(1)

    # Determine if it's a playlist or single video
    if 'playlist' in url or 'list=' in url:
        print(f"Detected playlist URL (limit: {limit if limit else 'all'})")
        results = check_playlist_subtitles(url, limit)
        if results:
            print_playlist_subtitle_summary(results)
            # Extract playlist ID for filename
            playlist_id = url.split('list=')[1].split('&')[0] if 'list=' in url else 'unknown'
            save_to_json(results, f"subtitles_playlist_{playlist_id}.json")
    else:
        print("Detected video URL")
        info = check_video_subtitles(url)
        if info:
            print_subtitle_summary(info)
            save_to_json(info, f"subtitles_{info['video_id']}.json")


if __name__ == '__main__':
    main()
