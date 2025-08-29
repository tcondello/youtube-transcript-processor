#!/usr/bin/env python3
"""
YouTube Transcript Downloader

This script downloads automated transcripts from YouTube videos.
It can be used as a standalone script or imported as a module.
"""

import sys
from typing import Optional, List, Dict, Any
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
import re


def clean_video_id(url: str) -> str:
    """
    Extract the video ID from a YouTube URL.
    
    Args:
        url (str): YouTube URL (supports various formats)
        
    Returns:
        str: Video ID
        
    Raises:
        ValueError: If no valid video ID is found
    """
    # Common YouTube URL patterns
    patterns = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com/v/([a-zA-Z0-9_-]{11})',
        r'youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    raise ValueError("Could not extract video ID from URL")


def get_available_languages(video_id: str) -> List[Dict[str, Any]]:
    """
    Get available transcript languages for a video.
    
    Args:
        video_id (str): YouTube video ID
        
    Returns:
        List[Dict[str, Any]]: List of available languages with their codes
        
    Raises:
        Exception: If transcripts are not available
    """
    try:
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)
        languages = []
        
        for transcript in transcript_list:
            # Get translation languages as a list of language names
            translation_langs = []
            if transcript.translation_languages:
                for trans_lang in transcript.translation_languages:
                    translation_langs.append(trans_lang.language)
            
            languages.append({
                'language_code': transcript.language_code,
                'language': transcript.language,
                'is_generated': transcript.is_generated,
                'translation_languages': translation_langs
            })
        
        return languages
    except Exception as e:
        raise Exception(f"Could not retrieve transcript languages: {str(e)}")


def download_transcript(
    video_id: str, 
    language_code: str = 'en',
    output_format: str = 'text'
) -> str:
    """
    Download transcript for a specific video and language.
    
    Args:
        video_id (str): YouTube video ID
        language_code (str): Language code (default: 'en')
        output_format (str): Output format - 'text', 'json', or 'srt' (default: 'text')
        
    Returns:
        str: Transcript in the specified format
        
    Raises:
        Exception: If transcript cannot be downloaded
    """
    try:
        # Get transcript using the new API
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)
        
        # Try to find transcript in the specified language
        try:
            transcript = transcript_list.find_transcript([language_code])
        except:
            # If not found, try to find any available transcript
            transcript = transcript_list[0]
        
        # Fetch the actual transcript data
        transcript_data = transcript.fetch()
        
        if output_format == 'json':
            # Convert to serializable format
            json_data = []
            for entry in transcript_data:
                json_data.append({
                    'start': entry.start,
                    'duration': entry.duration,
                    'text': entry.text
                })
            return json_data
        elif output_format == 'srt':
            return _format_as_srt(transcript_data)
        else:  # text format
            formatter = TextFormatter()
            return formatter.format_transcript(transcript_data)
            
    except Exception as e:
        raise Exception(f"Could not download transcript: {str(e)}")


def _format_as_srt(transcript) -> str:
    """
    Format transcript as SRT subtitle format.
    
    Args:
        transcript: Raw transcript data from the API
        
    Returns:
        str: SRT formatted transcript
    """
    srt_lines = []
    
    for i, entry in enumerate(transcript, 1):
        start_time = int(entry.start)
        duration = int(entry.duration)
        end_time = start_time + duration
        
        # Convert seconds to SRT time format (HH:MM:SS,mmm)
        start_formatted = _seconds_to_srt_time(start_time)
        end_formatted = _seconds_to_srt_time(end_time)
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_formatted} --> {end_formatted}")
        srt_lines.append(f"{entry.text}")
        srt_lines.append("")
    
    return "\n".join(srt_lines)


def _seconds_to_srt_time(seconds: int) -> str:
    """
    Convert seconds to SRT time format (HH:MM:SS,mmm).
    
    Args:
        seconds (int): Time in seconds
        
    Returns:
        str: Formatted time string
    """
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    milliseconds = 0
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def download_youtube_transcript(
    url: str, 
    language_code: str = 'en',
    output_format: str = 'text'
) -> str:
    """
    Main function to download transcript from a YouTube URL.
    
    Args:
        url (str): YouTube video URL
        language_code (str): Language code (default: 'en')
        output_format (str): Output format - 'text', 'json', or 'srt' (default: 'text')
        
    Returns:
        str: Transcript in the specified format
        
    Raises:
        ValueError: If URL is invalid
        Exception: If transcript cannot be downloaded
    """
    try:
        # Extract video ID from URL
        video_id = clean_video_id(url)
        
        # Download transcript
        transcript = download_transcript(video_id, language_code, output_format)
        
        return transcript
        
    except Exception as e:
        raise Exception(f"Failed to download transcript: {str(e)}")


def main():
    """
    Main function for command-line usage.
    """
    if len(sys.argv) < 2:
        print("Usage: python youtube_transcript_downloader.py <youtube_url> [language_code] [output_format]")
        print("Example: python youtube_transcript_downloader.py https://www.youtube.com/watch?v=dQw4w9WgXcQ en text")
        sys.exit(1)
    
    url = sys.argv[1]
    language_code = sys.argv[2] if len(sys.argv) > 2 else 'en'
    output_format = sys.argv[3] if len(sys.argv) > 3 else 'text'
    
    try:
        # Get available languages first
        video_id = clean_video_id(url)
        languages = get_available_languages(video_id)
        
        print(f"Available languages for video {video_id}:")
        for lang in languages:
            status = "Auto-generated" if lang['is_generated'] else "Manual"
            print(f"  {lang['language_code']}: {lang['language']} ({status})")
            if lang.get('translation_languages'):
                print(f"    Can translate to: {', '.join(lang['translation_languages'][:5])}")
        print()
        
        # Download transcript
        transcript = download_youtube_transcript(url, language_code, output_format)
        
        if output_format == 'json':
            import json
            print(json.dumps(transcript, indent=2))
        else:
            print(transcript)
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
