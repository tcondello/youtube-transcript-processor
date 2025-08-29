#!/usr/bin/env python3
"""
YouTube Transcript Processor

This script orchestrates the complete workflow:
1. Downloads YouTube transcripts using the transcript downloader
2. Saves transcripts as text files with proper naming
3. Calls the tokenization script to process the text
4. Generates metadata JSON file
"""

import os
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from youtube_transcript_downloader import download_youtube_transcript, clean_video_id
from dotenv import load_dotenv

# Import yt-dlp for video metadata
try:
    import yt_dlp
    YT_DLP_AVAILABLE = True
except ImportError:
    YT_DLP_AVAILABLE = False
    print("Warning: yt-dlp not available. Video titles will not be fetched.")

# Load environment variables from .env file
load_dotenv()


class TranscriptProcessor:
    """Main class to handle transcript processing workflow."""
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the processor.
        
        Args:
            output_dir (str, optional): Directory to store all output files. If None, uses OUTPUT_DIRECTORY from .env
        """
        # Use environment variable for default output directory if not specified
        if output_dir is None:
            output_dir = os.getenv('OUTPUT_DIRECTORY', 'transcripts')
        
        self.output_dir = Path(output_dir)
        self.text_dir = self.output_dir / "text"
        self.pickle_dir = self.output_dir / "pickles"
        self.metadata_file = self.output_dir / "metadata.json"
        
        # Create directories if they don't exist
        self._create_directories()
        
        # Load existing metadata or create new
        self.metadata = self._load_metadata()
    
    def _get_video_metadata(self, youtube_url: str) -> Dict[str, Any]:
        """
        Fetch video metadata from YouTube.
        
        Args:
            youtube_url (str): YouTube video URL
            
        Returns:
            Dict[str, Any]: Video metadata including title, author, length, etc.
        """
        if not YT_DLP_AVAILABLE:
            return {"title": "Unknown", "author": "Unknown", "length": 0, "views": 0}
        
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(youtube_url, download=False)
                
                return {
                    "title": info.get('title', 'Unknown'),
                    "author": info.get('uploader', 'Unknown'),
                    "length": info.get('duration', 0),
                    "views": info.get('view_count', 0),
                    "publish_date": info.get('upload_date', None),
                    "description": info.get('description', '')[:500] + "..." if info.get('description') and len(info.get('description', '')) > 500 else info.get('description', ''),
                    "channel_url": info.get('channel_url', None),
                    "tags": info.get('tags', [])[:10] if info.get('tags') else []
                }
        except Exception as e:
            print(f"Warning: Could not fetch video metadata: {e}")
            return {"title": "Unknown", "author": "Unknown", "length": 0, "views": 0}
    
    def _create_directories(self):
        """Create necessary directories."""
        self.text_dir.mkdir(parents=True, exist_ok=True)
        self.pickle_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load existing metadata or create new metadata structure."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    loaded_metadata = json.load(f)
                    
                    # Validate metadata structure
                    if self._validate_metadata_structure(loaded_metadata):
                        return loaded_metadata
                    else:
                        print("⚠️  Existing metadata has invalid structure, creating new metadata...")
                        
            except (json.JSONDecodeError, FileNotFoundError) as e:
                print(f"⚠️  Error loading metadata: {e}, creating new metadata...")
        
        # Create new metadata structure
        return {
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "total_videos": 0,
            "videos": {}
        }
    
    def _validate_metadata_structure(self, metadata: Dict[str, Any]) -> bool:
        """Validate that metadata has the required structure."""
        required_keys = ["videos", "total_videos", "created_at", "last_updated"]
        
        for key in required_keys:
            if key not in metadata:
                print(f"❌ Missing required key: {key}")
                return False
        
        # Ensure videos is a dictionary
        if not isinstance(metadata["videos"], dict):
            print(f"❌ 'videos' key is not a dictionary: {type(metadata['videos'])}")
            return False
        
        return True
    
    def repair_metadata(self):
        """Repair corrupted metadata by recreating the structure."""
        print("🔧 Repairing metadata structure...")
        
        # Backup existing metadata if it exists
        if self.metadata_file.exists():
            backup_file = self.metadata_file.with_suffix('.json.backup')
            try:
                import shutil
                shutil.copy2(self.metadata_file, backup_file)
                print(f"💾 Backed up existing metadata to: {backup_file}")
            except Exception as e:
                print(f"⚠️  Could not backup metadata: {e}")
        
        # Create new metadata structure
        self.metadata = {
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "total_videos": 0,
            "videos": {}
        }
        
        # Save the repaired metadata
        self._save_metadata()
        print("✅ Metadata structure repaired!")
    
    def _save_metadata(self):
        """Save metadata to JSON file."""
        self.metadata["last_updated"] = datetime.now().isoformat()
        
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
    
    def process_video(self, youtube_url: str, language_code: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a single YouTube video.
        
        Args:
            youtube_url (str): YouTube video URL
            language_code (str, optional): Language code for transcript. If None, uses DEFAULT_LANGUAGE from .env
            
        Returns:
            Dict[str, Any]: Processing results and metadata
        """
        # Use environment variable for default language if not specified
        if language_code is None:
            language_code = os.getenv('DEFAULT_LANGUAGE', 'en')
        try:
            # Extract video ID
            video_id = clean_video_id(youtube_url)
            
            print(f"Processing video: {video_id}")
            print(f"URL: {youtube_url}")
            
            # Check if already processed
            if "videos" in self.metadata and video_id in self.metadata["videos"]:
                print(f"Video {video_id} already processed. Skipping...")
                return self.metadata["videos"][video_id]
            
            # Fetch video metadata
            print("Fetching video metadata...")
            video_metadata = self._get_video_metadata(youtube_url)
            print(f"Title: {video_metadata['title']}")
            print(f"Author: {video_metadata['author']}")
            
            # Download transcript
            print("Downloading transcript...")
            transcript = download_youtube_transcript(youtube_url, language_code, 'text')
            
            # Save transcript as text file
            text_filename = f"{video_id}.txt"
            text_filepath = self.text_dir / text_filename
            
            with open(text_filepath, 'w', encoding='utf-8') as f:
                f.write(transcript)
            
            print(f"Transcript saved to: {text_filepath}")
            
            # Call tokenization script
            print("Tokenizing text...")
            tokenization_result = self._call_tokenization(text_filepath, video_id)
            
            # Update metadata
            video_metadata = {
                "youtube_url": youtube_url,
                "video_id": video_id,
                "video_info": video_metadata,  # This contains title, author, length, etc.
                "language_code": language_code,
                "processed_at": datetime.now().isoformat(),
                "text_file": text_filename,
                "pickle_file": f"{video_id}.pkl",
                "transcript_length": len(transcript),
                "tokenization": tokenization_result
            }
            
            # Ensure videos key exists
            if "videos" not in self.metadata:
                self.metadata["videos"] = {}
            
            self.metadata["videos"][video_id] = video_metadata
            self.metadata["total_videos"] = len(self.metadata["videos"])
            
            # Save updated metadata
            self._save_metadata()
            
            print(f"Video {video_id} processed successfully!")
            return video_metadata
            
        except Exception as e:
            error_msg = f"Error processing video {youtube_url}: {str(e)}"
            print(error_msg)
            raise Exception(error_msg)
    
    def _call_tokenization(self, text_filepath: Path, video_id: str) -> Dict[str, Any]:
        """
        Call the tokenization script to process the text file.
        
        Args:
            text_filepath (Path): Path to the text file
            video_id (str): YouTube video ID
            
        Returns:
            Dict[str, Any]: Tokenization results
        """
        try:
            # Import and call the tokenization script
            from tokenize_text import Tokenizer
            
            tokenizer = Tokenizer()
            result = tokenizer.process_file(str(text_filepath), str(self.pickle_dir / f"{video_id}.pkl"))
            
            return result
            
        except ImportError:
            raise Exception("tokenize_text.py not found. Please ensure it's in the same directory.")
        except Exception as e:
            raise Exception(f"Tokenization failed: {str(e)}")
    
    def get_metadata_summary(self) -> Dict[str, Any]:
        """Get a summary of all processed videos."""
        summary = {
            "total_videos": self.metadata["total_videos"],
            "created_at": self.metadata["created_at"],
            "last_updated": self.metadata["last_updated"],
            "output_directory": str(self.output_dir),
            "videos": {}
        }
        
        for video_id, video_data in self.metadata["videos"].items():
            summary["videos"][video_id] = {
                "title": video_data.get("video_info", {}).get("title", "Unknown"),
                "author": video_data.get("video_info", {}).get("author", "Unknown"),
                "text_file": video_data["text_file"],
                "pickle_file": video_data["pickle_file"],
                "transcript_length": video_data["transcript_length"],
                "token_count": video_data["tokenization"]["total_tokens"],
                "embedding_dimension": video_data["tokenization"]["embedding_dimension"],
                "processed_at": video_data["processed_at"]
            }
        
        return summary
    
    def list_processed_videos(self):
        """List all processed videos."""
        if not self.metadata["videos"]:
            print("No videos processed yet.")
            return
        
        print(f"\nProcessed Videos ({self.metadata['total_videos']} total):")
        print("-" * 80)
        
        for video_id, video_data in self.metadata["videos"].items():
            print(f"Video ID: {video_id}")
            if 'video_info' in video_data and video_data['video_info']['title'] != 'Unknown':
                print(f"  Title: {video_data['video_info']['title']}")
                print(f"  Author: {video_data['video_info']['author']}")
                print(f"  Duration: {video_data['video_info']['length']} seconds")
            print(f"  Text file: {video_data['text_file']}")
            print(f"  Pickle file: {video_data['pickle_file']}")
            print(f"  Transcript length: {video_data['transcript_length']} characters")
            print(f"  Tokens: {video_data['tokenization']['total_tokens']}")
            print(f"  Embedding dimension: {video_data['tokenization']['embedding_dimension']}")
            print(f"  Processed: {video_data['processed_at']}")
            print("-" * 80)


def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 2:
        print("Usage: python transcript_processor.py <youtube_url> [language_code] [output_directory]")
        print("Example: python transcript_processor.py https://www.youtube.com/watch?v=VIDEO_ID en transcripts")
        print("\nNote: You can also set defaults in your .env file:")
        print("  OPENAI_API_KEY=your_key")
        print("  OUTPUT_DIRECTORY=my_transcripts")
        print("  DEFAULT_LANGUAGE=en")
        print("  MAX_TOKENS_PER_CHUNK=8000")
        sys.exit(1)
    
    youtube_url = sys.argv[1]
    language_code = sys.argv[2] if len(sys.argv) > 2 else None
    output_directory = sys.argv[3] if len(sys.argv) > 3 else None
    
    try:
        # Initialize processor (will use .env defaults if not specified)
        processor = TranscriptProcessor(output_directory)
        
        # Process the video (will use .env defaults if not specified)
        result = processor.process_video(youtube_url, language_code)
        
        # Display results
        print("\n" + "="*60)
        print("PROCESSING COMPLETE")
        print("="*60)
        print(f"Video ID: {result['video_id']}")
        if 'video_info' in result and result['video_info']['title'] != 'Unknown':
            print(f"Title: {result['video_info']['title']}")
            print(f"Author: {result['video_info']['author']}")
            print(f"Duration: {result['video_info']['length']} seconds")
        print(f"Text file: {result['text_file']}")
        print(f"Pickle file: {result['pickle_file']}")
        print(f"Transcript length: {result['transcript_length']} characters")
        print(f"Total tokens: {result['tokenization']['total_tokens']}")
        print(f"Embedding dimension: {result['tokenization']['embedding_dimension']}")
        print(f"Output directory: {output_directory}")
        
        # Show metadata summary
        print("\n" + "="*60)
        processor.list_processed_videos()
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
