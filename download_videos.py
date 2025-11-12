#!/usr/bin/env python3
"""
YouTube Video Downloader with Subtitle Support
Download videos and subtitles from YouTube channels and playlists using yt-dlp
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class YouTubeDownloader:
    """YouTube video and subtitle downloader"""

    def __init__(self, output_dir: str = "downloads"):
        """
        Initialize downloader

        Args:
            output_dir: Directory to save downloaded files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.log_file = self.output_dir / "download_log.json"
        self.logs = []

    def download_video(
        self,
        url: str,
        download_subs: bool = True,
        auto_subs: bool = True,
        video_quality: str = "best",
        subtitle_langs: str = "all",
        subtitle_format: str = "srt",
        video_only: bool = False,
        subs_only: bool = False
    ) -> bool:
        """
        Download a single video with options

        Args:
            url: YouTube video URL or ID
            download_subs: Download manual subtitles
            auto_subs: Download auto-generated captions
            video_quality: Video quality (best, worst, or format code)
            subtitle_langs: Subtitle languages to download (comma-separated or 'all')
            subtitle_format: Subtitle format (srt, vtt, ass, etc.)
            video_only: Download only video (no subtitles)
            subs_only: Download only subtitles (no video)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Base command
            cmd = ['yt-dlp']

            # Output template
            output_template = str(self.output_dir / "%(channel)s/%(title)s.%(ext)s")
            cmd.extend(['-o', output_template])

            # Video quality
            if not subs_only:
                if video_quality == "best":
                    cmd.extend(['-f', 'bestvideo+bestaudio/best'])
                elif video_quality == "worst":
                    cmd.extend(['-f', 'worst'])
                else:
                    cmd.extend(['-f', video_quality])

                # Merge video and audio
                cmd.append('--merge-output-format')
                cmd.append('mp4')
            else:
                cmd.append('--skip-download')

            # Subtitle options
            if download_subs and not video_only:
                cmd.append('--write-subs')

            if auto_subs and not video_only:
                cmd.append('--write-auto-subs')

            if (download_subs or auto_subs) and not video_only:
                # Subtitle languages
                if subtitle_langs.lower() != 'all':
                    cmd.extend(['--sub-langs', subtitle_langs])
                else:
                    cmd.append('--all-subs')

                # Subtitle format
                cmd.extend(['--sub-format', subtitle_format])

                # Convert subtitles to SRT if needed
                cmd.append('--convert-subs')
                cmd.append(subtitle_format)

            # Metadata
            cmd.append('--write-info-json')
            cmd.append('--write-thumbnail')

            # Add URL
            cmd.append(url)

            print(f"\nDownloading: {url}")
            print(f"Command: {' '.join(cmd)}\n")

            # Execute download
            result = subprocess.run(cmd, capture_output=True, text=True)

            # Log result
            log_entry = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'success': result.returncode == 0,
                'command': ' '.join(cmd),
                'stdout': result.stdout[-500:] if len(result.stdout) > 500 else result.stdout,
                'stderr': result.stderr[-500:] if len(result.stderr) > 500 else result.stderr
            }
            self.logs.append(log_entry)

            if result.returncode == 0:
                print(f"✓ Successfully downloaded: {url}")
                return True
            else:
                print(f"✗ Failed to download: {url}")
                print(f"Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"Error downloading {url}: {e}")
            self.logs.append({
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'error': str(e)
            })
            return False

    def download_playlist(
        self,
        url: str,
        start: int = 1,
        end: Optional[int] = None,
        **kwargs
    ) -> dict:
        """
        Download videos from a playlist

        Args:
            url: YouTube playlist URL
            start: Start index (1-based)
            end: End index (None for all)
            **kwargs: Additional arguments passed to download_video

        Returns:
            Dictionary with download statistics
        """
        try:
            # Get playlist info first
            info_cmd = [
                'yt-dlp',
                '--dump-json',
                '--flat-playlist',
                '--skip-download',
                url
            ]

            print(f"Fetching playlist info...")
            result = subprocess.run(info_cmd, capture_output=True, text=True, check=True)

            # Parse video IDs
            video_ids = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    data = json.loads(line)
                    video_ids.append(data.get('id'))

            total_videos = len(video_ids)
            print(f"Found {total_videos} videos in playlist")

            # Apply start/end filtering
            if end is None:
                end = total_videos
            video_ids = video_ids[start-1:end]

            print(f"Downloading videos {start} to {min(end, total_videos)} ({len(video_ids)} videos)\n")

            # Download each video
            stats = {
                'total': len(video_ids),
                'successful': 0,
                'failed': 0,
                'video_ids': video_ids
            }

            for i, video_id in enumerate(video_ids, 1):
                print(f"\n{'='*80}")
                print(f"Video {i}/{len(video_ids)}: {video_id}")
                print(f"{'='*80}")

                success = self.download_video(
                    f"https://www.youtube.com/watch?v={video_id}",
                    **kwargs
                )

                if success:
                    stats['successful'] += 1
                else:
                    stats['failed'] += 1

            return stats

        except Exception as e:
            print(f"Error downloading playlist: {e}")
            return {'total': 0, 'successful': 0, 'failed': 0}

    def download_channel(
        self,
        url: str,
        limit: Optional[int] = None,
        **kwargs
    ) -> dict:
        """
        Download videos from a channel

        Args:
            url: YouTube channel URL
            limit: Maximum number of videos to download (None for all)
            **kwargs: Additional arguments passed to download_video

        Returns:
            Dictionary with download statistics
        """
        # Channels are similar to playlists
        return self.download_playlist(url, end=limit, **kwargs)

    def save_log(self):
        """Save download log to file"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, indent=2, ensure_ascii=False)
        print(f"\nLog saved to: {self.log_file}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Download YouTube videos and subtitles',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download single video with subtitles
  python download_videos.py https://www.youtube.com/watch?v=VIDEO_ID

  # Download playlist (first 10 videos)
  python download_videos.py https://www.youtube.com/playlist?list=PLAYLIST_ID --end 10

  # Download only Myanmar subtitles
  python download_videos.py VIDEO_URL --subtitle-langs "my,en"

  # Download only subtitles (no video)
  python download_videos.py VIDEO_URL --subs-only

  # Download channel videos
  python download_videos.py https://www.youtube.com/@ChannelName --limit 20

  # Download without auto-generated captions
  python download_videos.py VIDEO_URL --no-auto-subs
        """
    )

    parser.add_argument('url', help='YouTube video, playlist, or channel URL')
    parser.add_argument('-o', '--output-dir', default='downloads',
                        help='Output directory (default: downloads)')

    # Video options
    video_group = parser.add_argument_group('Video Options')
    video_group.add_argument('-q', '--quality', default='best',
                             help='Video quality: best, worst, or format code (default: best)')
    video_group.add_argument('--video-only', action='store_true',
                             help='Download only video (no subtitles)')

    # Subtitle options
    sub_group = parser.add_argument_group('Subtitle Options')
    sub_group.add_argument('--no-subs', action='store_true',
                           help='Do not download manual subtitles')
    sub_group.add_argument('--no-auto-subs', action='store_true',
                           help='Do not download auto-generated captions')
    sub_group.add_argument('--subtitle-langs', default='all',
                           help='Subtitle languages (comma-separated or "all", default: all)')
    sub_group.add_argument('--subtitle-format', default='srt',
                           help='Subtitle format: srt, vtt, ass, etc. (default: srt)')
    sub_group.add_argument('--subs-only', action='store_true',
                           help='Download only subtitles (no video)')

    # Playlist/Channel options
    playlist_group = parser.add_argument_group('Playlist/Channel Options')
    playlist_group.add_argument('--start', type=int, default=1,
                                help='Playlist start index (default: 1)')
    playlist_group.add_argument('--end', type=int,
                                help='Playlist end index (default: all)')
    playlist_group.add_argument('--limit', type=int,
                                help='Maximum number of videos to download')

    args = parser.parse_args()

    # Create downloader
    downloader = YouTubeDownloader(args.output_dir)

    # Prepare download options
    download_opts = {
        'download_subs': not args.no_subs,
        'auto_subs': not args.no_auto_subs,
        'video_quality': args.quality,
        'subtitle_langs': args.subtitle_langs,
        'subtitle_format': args.subtitle_format,
        'video_only': args.video_only,
        'subs_only': args.subs_only
    }

    # Determine URL type and download
    url = args.url

    print("="*80)
    print("YouTube Downloader")
    print("="*80)
    print(f"URL: {url}")
    print(f"Output Directory: {args.output_dir}")
    print(f"Download Subtitles: {download_opts['download_subs']}")
    print(f"Download Auto-captions: {download_opts['auto_subs']}")
    print(f"Video Quality: {args.quality}")
    print("="*80 + "\n")

    try:
        if 'playlist' in url or 'list=' in url:
            print("Detected playlist URL\n")
            stats = downloader.download_playlist(
                url,
                start=args.start,
                end=args.end,
                **download_opts
            )
            print("\n" + "="*80)
            print("DOWNLOAD SUMMARY")
            print("="*80)
            print(f"Total Videos: {stats['total']}")
            print(f"Successful: {stats['successful']}")
            print(f"Failed: {stats['failed']}")
            print("="*80)

        elif '@' in url or '/c/' in url or '/channel/' in url or '/user/' in url:
            print("Detected channel URL\n")
            stats = downloader.download_channel(
                url,
                limit=args.limit if args.limit else args.end,
                **download_opts
            )
            print("\n" + "="*80)
            print("DOWNLOAD SUMMARY")
            print("="*80)
            print(f"Total Videos: {stats['total']}")
            print(f"Successful: {stats['successful']}")
            print(f"Failed: {stats['failed']}")
            print("="*80)

        else:
            print("Detected single video URL\n")
            success = downloader.download_video(url, **download_opts)
            if success:
                print("\n✓ Download completed successfully")
            else:
                print("\n✗ Download failed")
                sys.exit(1)

    finally:
        # Always save log
        downloader.save_log()


if __name__ == '__main__':
    main()
