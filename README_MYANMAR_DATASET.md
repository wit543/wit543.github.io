# Myanmar YouTube Video Dataset Tools

A collection of Python scripts to research, document, and download Myanmar movies and series from YouTube for dataset creation.

## Overview

This toolkit helps you:
1. **Research** YouTube channels with Myanmar content
2. **Check** subtitle availability (manual vs auto-generated)
3. **Download** videos and their subtitles
4. **Document** channels for dataset tracking

## Prerequisites

### Install Dependencies

```bash
# Install yt-dlp (required)
pip install yt-dlp

# Install ffmpeg (required for video processing)
# On Ubuntu/Debian:
sudo apt-get install ffmpeg

# On macOS:
brew install ffmpeg

# On Windows:
# Download from https://ffmpeg.org/download.html

# Install Python requirements
pip install -r requirements.txt
```

## Scripts

### 1. Channel Research Script (`channel_research.py`)

Extract information about YouTube channels and playlists.

**Usage:**
```bash
# Research a channel
python channel_research.py https://www.youtube.com/@MaharOfficialMovies

# Research a playlist
python channel_research.py "https://www.youtube.com/playlist?list=PLu0kCrj2np4scIVu-gXRY3xKZzMOTgpaW"
```

**Output:**
- Prints channel/playlist information
- Saves JSON file with detailed metadata
- Shows sample videos with subtitle availability

**Generated Files:**
- `channel_<CHANNEL_ID>.json` - Channel metadata
- `playlist_<PLAYLIST_ID>.json` - Playlist metadata

---

### 2. Subtitle Checker Script (`check_subtitles.py`)

Check subtitle availability and determine if they're auto-generated or manually added.

**Usage:**
```bash
# Check single video
python check_subtitles.py "https://www.youtube.com/watch?v=qiLc6I3gOeE"

# Check entire playlist
python check_subtitles.py "https://www.youtube.com/playlist?list=PLu0kCrj2np4scIVu-gXRY3xKZzMOTgpaW"

# Check first 10 videos in playlist
python check_subtitles.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" --limit 10
```

**Output:**
- Shows whether video has manual subtitles (✓ Manual)
- Shows auto-generated captions availability (⚠ Auto-only)
- Lists available subtitle languages
- Generates statistics for playlists

**Subtitle Types:**
- **Manual Subtitles**: Uploaded by channel owner (higher quality)
- **Auto-generated**: Created by YouTube's speech recognition (may have errors)

**Generated Files:**
- `subtitles_<VIDEO_ID>.json` - Single video subtitle info
- `subtitles_playlist_<PLAYLIST_ID>.json` - Playlist subtitle info

---

### 3. Video Downloader Script (`download_videos.py`)

Download videos and their subtitles from YouTube.

**Basic Usage:**
```bash
# Download single video with subtitles
python download_videos.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Download playlist (first 10 videos)
python download_videos.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" --end 10

# Download entire channel (limit to 20 videos)
python download_videos.py "https://www.youtube.com/@MaharOfficialMovies" --limit 20
```

**Advanced Options:**

```bash
# Download only subtitles (no video)
python download_videos.py VIDEO_URL --subs-only

# Download specific subtitle languages
python download_videos.py VIDEO_URL --subtitle-langs "my,en"

# Download only Myanmar subtitles
python download_videos.py VIDEO_URL --subtitle-langs "my"

# Download without auto-generated captions (manual only)
python download_videos.py VIDEO_URL --no-auto-subs

# Download video only (no subtitles)
python download_videos.py VIDEO_URL --video-only

# Specify video quality
python download_videos.py VIDEO_URL --quality best

# Custom output directory
python download_videos.py VIDEO_URL -o /path/to/downloads

# Download playlist range (videos 5-15)
python download_videos.py PLAYLIST_URL --start 5 --end 15

# Download to different subtitle format
python download_videos.py VIDEO_URL --subtitle-format vtt
```

**Output Structure:**
```
downloads/
├── ChannelName/
│   ├── Video Title 1.mp4
│   ├── Video Title 1.en.srt
│   ├── Video Title 1.my.srt
│   ├── Video Title 1.info.json
│   ├── Video Title 1.jpg
│   ├── Video Title 2.mp4
│   └── ...
└── download_log.json
```

**Generated Files:**
- `*.mp4` - Video file
- `*.srt` - Subtitle files (one per language)
- `*.info.json` - Video metadata
- `*.jpg` - Thumbnail
- `download_log.json` - Download history and status

---

## Workflow Example

### Complete Research and Download Process

```bash
# Step 1: Research the channel
python channel_research.py "https://www.youtube.com/@MaharOfficialMovies"

# Step 2: Check subtitle availability for playlist
python check_subtitles.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" --limit 5

# Step 3: Download videos with subtitles
python download_videos.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" \
    --end 10 \
    --subtitle-langs "my,en" \
    --no-auto-subs \
    -o myanmar_dataset

# Step 4: Update documentation
# Edit myanmar_youtube_channels.md with findings
```

## Finding More Channels

### Search Keywords for Myanmar Content

Use these keywords to find similar channels on YouTube:
- "Myanmar movies full"
- "Myanmar series"
- "Myanmar drama"
- "Burmese movies"
- "Myanmar subtitle"
- "မြန်မာ ရုပ်ရှင်"
- "မြန်မာ ဇာတ်လမ်း"

### Channel Research Checklist

For each channel you find, document:
- [ ] Channel URL and name
- [ ] Subscriber count
- [ ] Content type (movies/series/both)
- [ ] Video quality
- [ ] Subtitle availability
- [ ] Upload frequency
- [ ] Total video count

Update `myanmar_youtube_channels.md` with your findings.

## Tips and Best Practices

### For Dataset Creation

1. **Check Subtitles First**: Use `check_subtitles.py` before downloading to ensure videos have the subtitles you need

2. **Prefer Manual Subtitles**: Manual subtitles are more accurate than auto-generated captions

3. **Download in Batches**: Start with `--limit` or `--end` to test before downloading entire channels

4. **Organize by Channel**: The downloader automatically organizes videos by channel name

5. **Keep Metadata**: The `.info.json` files contain valuable metadata for dataset analysis

### For Storage Management

```bash
# Download only subtitles first (minimal storage)
python download_videos.py CHANNEL_URL --subs-only --limit 100

# Then download videos only for selected content
python download_videos.py VIDEO_URL --video-only
```

### For Quality Control

```bash
# After downloading, check what you have
find downloads/ -name "*.mp4" | wc -l  # Count videos
find downloads/ -name "*.my.srt" | wc -l  # Count Myanmar subtitles
find downloads/ -name "*.en.srt" | wc -l  # Count English subtitles
```

## Troubleshooting

### yt-dlp not found
```bash
pip install --upgrade yt-dlp
```

### ffmpeg not found
Install ffmpeg using your system package manager (see Prerequisites section)

### Download fails
- Check internet connection
- Verify video is not private/deleted
- Try updating yt-dlp: `pip install --upgrade yt-dlp`
- Check video URL is correct

### Subtitles not downloading
- Use `check_subtitles.py` to verify subtitles exist
- Try `--all-subs` to download all available languages
- Some videos may not have subtitles available

### Rate limiting
If YouTube rate limits your downloads:
- Add delays between downloads
- Download during off-peak hours
- Use `--limit` to download in smaller batches

## Example Channels

Based on your examples:

1. **Mahar Official Movies**
   - URL: https://www.youtube.com/@MaharOfficialMovies
   - Content: Myanmar movies and series

2. **Playlist Example**
   - URL: https://www.youtube.com/playlist?list=PLu0kCrj2np4scIVu-gXRY3xKZzMOTgpaW
   - Content: Myanmar series playlist

*Add more channels to `myanmar_youtube_channels.md` as you find them*

## Documentation

All findings should be documented in:
- `myanmar_youtube_channels.md` - Main channel tracking document
- JSON files generated by scripts - Detailed metadata

## License & Ethics

**Important Notes:**
- Respect copyright and terms of service
- Only download content you have permission to use
- This tool is for research and educational purposes
- Always credit original content creators
- Check YouTube's Terms of Service before downloading

## Support

For issues with:
- **yt-dlp**: https://github.com/yt-dlp/yt-dlp/issues
- **These scripts**: Check script output and logs in `downloads/download_log.json`

## Next Steps

1. ✅ Install dependencies
2. ✅ Test with single video
3. ✅ Research channels
4. ✅ Check subtitles
5. ✅ Download dataset
6. ✅ Document findings
7. 🔄 Repeat and expand dataset
