#!/usr/bin/env python3
"""
YouTube Transcript Processor - Complete Workflow

A single script that handles the complete YouTube transcript processing workflow:
- Download transcripts from YouTube videos
- Process and tokenize text using OpenAI
- Generate comprehensive analytics
- Easy batch processing from text files
- Automatic retry for failed URLs

Usage:
    python youtube_processor.py <command> [options]

Commands:
    process <url>              - Process a single video
    batch <file>               - Process videos from text file
    quick                      - Interactive video adding
    retry                      - Retry failed URLs
    analytics                  - Show collection analytics
    export                     - Export analytics to CSV
    help                       - Show this help message
"""

import os
import sys
import json
import argparse
import time
import random
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Environment variables loaded from .env file")
except ImportError:
    print("⚠️  python-dotenv not installed, using system environment variables")

# Import our core modules
from transcript_processor import TranscriptProcessor
from metadata_analytics import MetadataAnalyzer


class YouTubeProcessor:
    """Main processor class that handles all operations."""
    
    def __init__(self, output_dir: Optional[str] = None):
        """Initialize the processor."""
        self.processor = TranscriptProcessor(output_dir)
        self.analyzer = MetadataAnalyzer(self.processor.metadata_file)
        
        # Anti-ban configuration
        self.delay_between_requests = float(os.getenv('DELAY_BETWEEN_REQUESTS', '6.0'))
        self.random_jitter = float(os.getenv('RANDOM_JITTER', '2.0'))
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.backoff_multiplier = float(os.getenv('BACKOFF_MULTIPLIER', '2.0'))
        
        # Ensure minimum values
        self.max_retries = max(1, self.max_retries)  # At least 1 retry
        
        # Check if running in Google Colab
        self.is_colab = self._detect_colab()
        if self.is_colab:
            print("🌐 Google Colab detected - Using Colab-optimized settings")
            # Increase delays for Colab (IPs are often blocked)
            self.delay_between_requests = max(self.delay_between_requests, 10.0)
            self.random_jitter = max(self.random_jitter, 5.0)
            print(f"   • Adjusted delay: {self.delay_between_requests}s")
            print(f"   • Adjusted jitter: ±{self.random_jitter}s")
        
        print(f"🛡️  Anti-ban protection enabled:")
        print(f"   • Base delay: {self.delay_between_requests}s")
        print(f"   • Random jitter: ±{self.random_jitter}s")
        print(f"   • Max retries: {self.max_retries}")
        print(f"   • Backoff multiplier: {self.backoff_multiplier}x")
    
    def _smart_delay(self, attempt: int = 1, failed: bool = False):
        """Implement smart delay with anti-ban protection."""
        if failed and attempt > 1:
            # Exponential backoff for failed requests
            base_delay = self.delay_between_requests * (self.backoff_multiplier ** (attempt - 1))
            delay = min(base_delay, 60)  # Cap at 60 seconds
        else:
            # Normal delay with random jitter
            delay = self.delay_between_requests + random.uniform(-self.random_jitter, self.random_jitter)
            delay = max(delay, 1.0)  # Minimum 1 second
        
        print(f"⏳ Waiting {delay:.1f}s before next request...")
        time.sleep(delay)
    
    def _process_with_retry(self, url: str, language_code: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Process a video with retry logic and anti-ban protection."""
        for attempt in range(1, self.max_retries + 1):
            try:
                if attempt > 1:
                    print(f"🔄 Retry attempt {attempt}/{self.max_retries}")
                
                result = self.processor.process_video(url, language_code)
                return result
                
            except Exception as e:
                # Show full error details for debugging
                import traceback
                print(f"❌ Attempt {attempt} failed: {e}")
                print(f"🔍 Full error details:")
                print(f"   {traceback.format_exc()}")
                
                if attempt < self.max_retries:
                    if "blocked" in str(e).lower() or "rate limit" in str(e).lower():
                        print("🚫 Rate limit detected, using longer delay...")
                        # Force longer delay for rate limit errors
                        time.sleep(self.delay_between_requests * 3)
                    else:
                        self._smart_delay(attempt, failed=True)
                else:
                    print(f"💥 All {self.max_retries} attempts failed for: {url}")
                    raise e
        
        return None
    
    def _detect_colab(self) -> bool:
        """Detect if running in Google Colab environment."""
        try:
            import google.colab
            return True
        except ImportError:
            # Check for other Colab indicators
            colab_indicators = [
                'COLAB_GPU' in os.environ,
                'COLAB_TPU' in os.environ,
                'COLAB_GPU_COUNT' in os.environ,
                'COLAB_TPU_COUNT' in os.environ
            ]
            return any(colab_indicators)
    
    def process_single_video(self, url: str, language_code: Optional[str] = None) -> bool:
        """Process a single YouTube video."""
        try:
            print(f"🎬 Processing video: {url}")
            print("-" * 50)
            
            result = self._process_with_retry(url, language_code)
            
            if result:
                print(f"✅ Successfully processed: {result['video_id']}")
                if 'video_info' in result and result['video_info']['title'] != 'Unknown':
                    print(f"   Title: {result['video_info']['title']}")
                    print(f"   Duration: {result['video_info']['length']} seconds")
                print(f"   Tokens: {result['tokenization']['total_tokens']}")
                return True
            else:
                print("⏭️  Video was already processed, skipping...")
                return True
                
        except Exception as e:
            print(f"❌ Failed to process video: {e}")
            return False
    
    def process_batch(self, file_path: str, language_code: Optional[str] = None) -> Dict[str, int]:
        """Process videos from a text file."""
        urls = self._read_urls_from_file(file_path)
        
        if not urls:
            print("❌ No valid URLs found in file.")
            return {"successful": 0, "failed": 0, "skipped": 0}
        
        print(f"🚀 Processing {len(urls)} videos from {file_path}...")
        print("=" * 60)
        
        successful = 0
        failed = 0
        skipped = 0
        failed_urls = []
        
        for i, url in enumerate(urls, 1):
            print(f"\n📹 Processing video {i}/{len(urls)}")
            print(f"URL: {url}")
            print("-" * 40)
            
            try:
                result = self._process_with_retry(url, language_code)
                
                if result:
                    successful += 1
                    print(f"✅ Successfully processed: {result['video_id']}")
                    if 'video_info' in result and result['video_info']['title'] != 'Unknown':
                        print(f"   Title: {result['video_info']['title']}")
                    print(f"   Tokens: {result['tokenization']['total_tokens']}")
                else:
                    skipped += 1
                    print("⏭️  Video was already processed, skipping...")
                    
            except Exception as e:
                failed += 1
                failed_urls.append(url)
                print(f"❌ Failed to process video: {e}")
            
            # Add delay between requests (except for the last one)
            if i < len(urls):
                self._smart_delay()
        
        # Summary
        print("\n" + "=" * 60)
        print("BATCH PROCESSING COMPLETE")
        print("=" * 60)
        print(f"✅ Successful: {successful}")
        print(f"⏭️  Skipped: {skipped}")
        print(f"❌ Failed: {failed}")
        
        # Save failed URLs for retry
        if failed_urls:
            self._save_failed_urls(failed_urls)
            print(f"\n💾 Saved {len(failed_urls)} failed URLs to 'failed_urls.txt' for retry")
        
        return {"successful": successful, "failed": failed, "skipped": skipped}
    
    def quick_add_interactive(self) -> bool:
        """Interactive video adding."""
        print("🎬 Quick Add Videos - Interactive Mode")
        print("Enter YouTube URLs one by one. Type 'done' when finished.")
        print("=" * 50)
        
        urls = []
        while True:
            url = input(f"Enter YouTube URL #{len(urls) + 1} (or 'done' to finish): ").strip()
            
            if url.lower() == 'done':
                break
            
            if not url:
                continue
                
            if 'youtube.com' in url or 'youtu.be' in url:
                urls.append(url)
                print(f"✅ Added: {url}")
            else:
                print("⚠️  Invalid YouTube URL. Please try again.")
        
        if urls:
            print(f"\n🚀 Processing {len(urls)} videos...")
            successful = 0
            failed = 0
            
            for url in urls:
                if self.process_single_video(url):
                    successful += 1
                else:
                    failed += 1
            
            print(f"\n🎉 Added {successful} videos successfully!")
            return True
        else:
            print("❌ No URLs entered.")
            return False
    
    def retry_failed(self) -> bool:
        """Retry failed URLs."""
        failed_file = "failed_urls.txt"
        
        if not os.path.exists(failed_file):
            print("✅ No failed URLs found to retry!")
            return True
        
        # Read failed URLs
        with open(failed_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Extract URLs (skip comments and empty lines)
        urls = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(line)
        
        if not urls:
            print("✅ No failed URLs found to retry!")
            return True
        
        print(f"🔄 Retrying {len(urls)} previously failed URLs...")
        print("=" * 60)
        
        successful = 0
        failed = 0
        still_failed = []
        
        for i, url in enumerate(urls, 1):
            print(f"\n📹 Retrying video {i}/{len(urls)}")
            print(f"URL: {url}")
            print("-" * 40)
            
            try:
                result = self._process_with_retry(url)
                
                if result:
                    successful += 1
                    print(f"✅ Successfully processed: {result['video_id']}")
                    if 'video_info' in result and result['video_info']['title'] != 'Unknown':
                        print(f"   Title: {result['video_info']['title']}")
                    print(f"   Tokens: {result['tokenization']['total_tokens']}")
                else:
                    print("⏭️  Video was already processed, skipping...")
                    
            except Exception as e:
                failed += 1
                still_failed.append(url)
                print(f"❌ Still failed: {e}")
            
            # Add delay between retry requests (except for the last one)
            if i < len(urls):
                self._smart_delay()
        
        # Summary
        print("\n" + "=" * 60)
        print("RETRY COMPLETE")
        print("=" * 60)
        print(f"✅ Successfully retried: {successful}")
        print(f"❌ Still failed: {failed}")
        
        # Update failed URLs file
        if still_failed:
            self._save_failed_urls(still_failed)
            print(f"\n💾 Updated failed_urls.txt with {len(still_failed)} still-failed URLs")
        else:
            os.remove(failed_file)
            print(f"\n🎉 All failed URLs processed! Removed failed_urls.txt")
        
        return successful > 0
    
    def show_analytics(self) -> None:
        """Show collection analytics."""
        self.analyzer.print_full_analytics()
    
    def export_analytics(self, output_file: str = "video_analytics.csv") -> None:
        """Export analytics to CSV."""
        self.analyzer.export_to_csv(output_file)
    
    def _read_urls_from_file(self, file_path: str) -> List[str]:
        """Read URLs from a text file."""
        urls = []
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return urls
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Skip empty lines and comments
                    if not line or line.startswith('#'):
                        continue
                    
                    # Basic URL validation
                    if 'youtube.com' in line or 'youtu.be' in line:
                        urls.append(line)
                    else:
                        print(f"⚠️  Line {line_num}: Skipping invalid URL: {line}")
            
            return urls
            
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return urls
    
    def _save_failed_urls(self, failed_urls: List[str], output_file: str = "failed_urls.txt"):
        """Save failed URLs to a file for later retry."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("# Failed URLs - Retry these later\n")
                f.write(f"# Updated on: {datetime.now().isoformat()}\n")
                f.write("# These URLs still failed to process\n\n")
                
                for url in failed_urls:
                    f.write(f"{url}\n")
            
            print(f"💾 Failed URLs saved to: {output_file}")
            
        except Exception as e:
            print(f"⚠️  Could not save failed URLs: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="YouTube Transcript Processor - Complete Workflow",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single video
  python youtube_processor.py process "https://youtube.com/watch?v=VIDEO_ID"
  
  # Process videos from a text file
  python youtube_processor.py batch videos_to_process.txt
  
  # Interactive video adding
  python youtube_processor.py quick
  
  # Retry failed URLs
  python youtube_processor.py retry
  
  # Show analytics
  python youtube_processor.py analytics
  
  # Export analytics to CSV
  python youtube_processor.py export
  
  # Repair corrupted metadata
  python youtube_processor.py repair
        """
    )
    
    parser.add_argument('command', choices=['process', 'batch', 'quick', 'retry', 'analytics', 'export', 'repair', 'help'],
                       help='Command to execute')
    parser.add_argument('--url', '-u', help='YouTube URL (for process command)')
    parser.add_argument('--file', '-f', default='videos_to_process.txt', 
                       help='Text file containing URLs (for batch command)')
    parser.add_argument('--language', '-l', help='Language code for transcripts')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--csv', default='video_analytics.csv', help='CSV file for export command')
    
    # Add positional arguments for specific commands
    parser.add_argument('positional_arg', nargs='?', help='URL for process command or file for batch command')
    
    args = parser.parse_args()
    
    if args.command == 'help':
        parser.print_help()
        return
    
    try:
        processor = YouTubeProcessor(args.output)
        
        if args.command == 'process':
            url = args.url or args.positional_arg
            if not url:
                print("❌ Error: URL required for process command")
                print("Usage: python youtube_processor.py process <youtube_url>")
                return
            processor.process_single_video(url, args.language)
            
        elif args.command == 'batch':
            file_path = args.positional_arg or args.file
            processor.process_batch(file_path, args.language)
            
        elif args.command == 'quick':
            processor.quick_add_interactive()
            
        elif args.command == 'retry':
            processor.retry_failed()
            
        elif args.command == 'analytics':
            processor.show_analytics()
            
        elif args.command == 'export':
            processor.export_analytics(args.csv)
            
        elif args.command == 'repair':
            processor.processor.repair_metadata()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
