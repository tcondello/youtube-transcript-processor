#!/usr/bin/env python3
"""
YouTube Transcript Processor - Complete Example

This example demonstrates all the functionality of the streamlined workflow.
Run this to see how everything works together.
"""

from youtube_processor import YouTubeProcessor


def main():
    """Demonstrate all functionality."""
    print("🎬 YouTube Transcript Processor - Complete Example")
    print("=" * 60)
    
    # Initialize the processor
    processor = YouTubeProcessor()
    
    print("\n1. 📊 SHOWING CURRENT COLLECTION ANALYTICS")
    print("-" * 50)
    processor.show_analytics()
    
    print("\n2. 🎯 DEMONSTRATING SINGLE VIDEO PROCESSING")
    print("-" * 50)
    print("Example: Processing a single video")
    print("python youtube_processor.py process 'https://youtube.com/watch?v=VIDEO_ID'")
    
    print("\n3. 📝 DEMONSTRATING BATCH PROCESSING")
    print("-" * 50)
    print("Example: Process videos from a text file")
    print("python youtube_processor.py batch videos_to_process.txt")
    
    print("\n4. 🚀 DEMONSTRATING INTERACTIVE MODE")
    print("-" * 50)
    print("Example: Interactive video adding")
    print("python youtube_processor.py quick")
    
    print("\n5. 🔄 DEMONSTRATING RETRY FUNCTIONALITY")
    print("-" * 50)
    print("Example: Retry failed URLs")
    print("python youtube_processor.py retry")
    
    print("\n6. 📊 DEMONSTRATING ANALYTICS")
    print("-" * 50)
    print("Example: Show collection analytics")
    print("python youtube_processor.py analytics")
    
    print("\n7. 💾 DEMONSTRATING EXPORT")
    print("-" * 50)
    print("Example: Export analytics to CSV")
    print("python youtube_processor.py export")
    
    print("\n8. 📋 CREATING SAMPLE URL FILE")
    print("-" * 50)
    create_sample_url_file()
    
    print("\n" + "=" * 60)
    print("🎉 EXAMPLE COMPLETE!")
    print("=" * 60)
    print("Now you can use any of these commands:")
    print("• python youtube_processor.py help          - Show all commands")
    print("• python youtube_processor.py process <url> - Process single video")
    print("• python youtube_processor.py batch <file>  - Process from file")
    print("• python youtube_processor.py quick         - Interactive mode")
    print("• python youtube_processor.py retry         - Retry failed URLs")
    print("• python youtube_processor.py analytics     - Show analytics")
    print("• python youtube_processor.py export        - Export to CSV")


def create_sample_url_file():
    """Create a sample videos_to_process.txt file."""
    sample_content = """# YouTube Videos to Process
# Just paste YouTube URLs here, one per line
# Lines starting with # are ignored (comments)
# Empty lines are also ignored

# Example videos (replace with your own)
# https://www.youtube.com/watch?v=YOUR_VIDEO_ID_1
# https://www.youtube.com/watch?v=YOUR_VIDEO_ID_2
# https://www.youtube.com/watch?v=YOUR_VIDEO_ID_3

# Add your YouTube URLs below:
"""
    
    try:
        with open("videos_to_process.txt", "w", encoding="utf-8") as f:
            f.write(sample_content)
        print("✅ Created sample 'videos_to_process.txt' file")
        print("   Edit this file with your YouTube URLs, then run:")
        print("   python youtube_processor.py batch videos_to_process.txt")
    except Exception as e:
        print(f"❌ Could not create sample file: {e}")


if __name__ == "__main__":
    main()
