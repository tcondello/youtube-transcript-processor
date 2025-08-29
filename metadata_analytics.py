#!/usr/bin/env python3
"""
Metadata Analytics Script

This script analyzes the metadata.json file and provides analytics on:
- Average tokens per video
- Average video length in seconds and minutes
- Total statistics across all videos
- Individual video breakdowns
"""

import json
import statistics
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd


class MetadataAnalyzer:
    """Class to analyze YouTube transcript metadata."""
    
    def __init__(self, metadata_file: str = "transcripts/metadata.json"):
        """
        Initialize the analyzer.
        
        Args:
            metadata_file (str): Path to the metadata.json file
        """
        self.metadata_file = Path(metadata_file)
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load metadata from JSON file."""
        if not self.metadata_file.exists():
            raise FileNotFoundError(f"Metadata file not found: {self.metadata_file}")
        
        try:
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in metadata file: {e}")
    
    def get_video_stats(self) -> List[Dict[str, Any]]:
        """Extract statistics for each video."""
        video_stats = []
        
        for video_id, video_data in self.metadata["videos"].items():
            stats = {
                "video_id": video_id,
                "title": video_data.get("video_info", {}).get("title", "Unknown"),
                "author": video_data.get("video_info", {}).get("author", "Unknown"),
                "duration_seconds": video_data.get("video_info", {}).get("length", 0),
                "duration_minutes": round(video_data.get("video_info", {}).get("length", 0) / 60, 2),
                "transcript_length_chars": video_data.get("transcript_length", 0),
                "transcript_length_words": self._count_words(video_data.get("transcript_length", 0)),
                "total_tokens": video_data.get("tokenization", {}).get("total_tokens", 0),
                "embedding_dimension": video_data.get("tokenization", {}).get("embedding_dimension", 0),
                "chunk_count": video_data.get("tokenization", {}).get("chunk_count", 0),
                "processed_at": video_data.get("processed_at", "Unknown")
            }
            video_stats.append(stats)
        
        return video_stats
    
    def _count_words(self, char_count: int) -> int:
        """Estimate word count from character count (rough approximation)."""
        # Average English word is about 5 characters
        return round(char_count / 5)
    
    def calculate_averages(self) -> Dict[str, float]:
        """Calculate average statistics across all videos."""
        video_stats = self.get_video_stats()
        
        if not video_stats:
            return {}
        
        # Filter out videos with missing data
        valid_videos = [v for v in video_stats if v["duration_seconds"] > 0 and v["total_tokens"] > 0]
        
        if not valid_videos:
            return {}
        
        averages = {
            "total_videos": len(video_stats),
            "valid_videos": len(valid_videos),
            "avg_tokens": statistics.mean([v["total_tokens"] for v in valid_videos]),
            "avg_duration_seconds": statistics.mean([v["duration_seconds"] for v in valid_videos]),
            "avg_duration_minutes": statistics.mean([v["duration_minutes"] for v in valid_videos]),
            "avg_transcript_chars": statistics.mean([v["transcript_length_chars"] for v in valid_videos]),
            "avg_transcript_words": statistics.mean([v["transcript_length_words"] for v in valid_videos]),
            "avg_chunk_count": statistics.mean([v["chunk_count"] for v in valid_videos]),
            "total_tokens_all": sum([v["total_tokens"] for v in valid_videos]),
            "total_duration_all_minutes": sum([v["duration_minutes"] for v in valid_videos])
        }
        
        return averages
    
    def generate_summary_table(self) -> str:
        """Generate a formatted summary table."""
        averages = self.calculate_averages()
        
        if not averages:
            return "No valid data found for analysis."
        
        summary = f"""
{'='*80}
YOUTUBE TRANSCRIPT METADATA ANALYTICS
{'='*80}

OVERVIEW:
• Total videos processed: {averages['total_videos']}
• Valid videos (with complete data): {averages['valid_videos']}

AVERAGE STATISTICS PER VIDEO:
• Average tokens: {averages['avg_tokens']:.1f}
• Average duration: {averages['avg_duration_minutes']:.2f} minutes ({averages['avg_duration_seconds']:.1f} seconds)
• Average transcript length: {averages['avg_transcript_words']:.0f} words ({averages['avg_transcript_chars']:.0f} characters)
• Average chunks: {averages['avg_chunk_count']:.1f}

TOTAL ACROSS ALL VIDEOS:
• Total tokens: {averages['total_tokens_all']:,}
• Total duration: {averages['total_duration_all_minutes']:.2f} minutes

{'='*80}
"""
        return summary
    
    def generate_detailed_table(self) -> str:
        """Generate a detailed table of all videos."""
        video_stats = self.get_video_stats()
        
        if not video_stats:
            return "No video data found."
        
        # Create a formatted table
        table = f"""
{'='*120}
DETAILED VIDEO BREAKDOWN
{'='*120}
"""
        
        # Header
        header = f"{'Video ID':<12} {'Title':<40} {'Duration':<10} {'Tokens':<8} {'Words':<6} {'Chunks':<7}"
        table += header + "\n"
        table += "-" * 120 + "\n"
        
        # Video rows
        for video in video_stats:
            title = video["title"][:37] + "..." if len(video["title"]) > 40 else video["title"]
            duration = f"{video['duration_minutes']:.1f}m"
            
            row = f"{video['video_id']:<12} {title:<40} {duration:<10} {video['total_tokens']:<8} {video['transcript_length_words']:<6} {video['chunk_count']:<7}"
            table += row + "\n"
        
        table += "=" * 120
        return table
    
    def export_to_csv(self, output_file: str = "video_analytics.csv"):
        """Export video statistics to CSV file."""
        video_stats = self.get_video_stats()
        
        if not video_stats:
            print("No data to export.")
            return
        
        df = pd.DataFrame(video_stats)
        df.to_csv(output_file, index=False)
        print(f"Analytics exported to: {output_file}")
    
    def print_full_analytics(self):
        """Print complete analytics report."""
        print(self.generate_summary_table())
        print(self.generate_detailed_table())
        
        # Additional insights
        self._print_insights()
    
    def _print_insights(self):
        """Print additional insights about the data."""
        video_stats = self.get_video_stats()
        
        if not video_stats:
            return
        
        print(f"\n{'='*80}")
        print("ADDITIONAL INSIGHTS")
        print(f"{'='*80}")
        
        # Find videos with most tokens
        sorted_by_tokens = sorted(video_stats, key=lambda x: x["total_tokens"], reverse=True)
        print(f"📊 Most token-heavy video: {sorted_by_tokens[0]['title']} ({sorted_by_tokens[0]['total_tokens']} tokens)")
        print(f"📊 Least token-heavy video: {sorted_by_tokens[-1]['title']} ({sorted_by_tokens[-1]['total_tokens']} tokens)")
        
        # Find longest videos
        sorted_by_duration = sorted(video_stats, key=lambda x: x["duration_seconds"], reverse=True)
        print(f"⏱️  Longest video: {sorted_by_duration[0]['title']} ({sorted_by_duration[0]['duration_minutes']:.1f} minutes)")
        print(f"⏱️  Shortest video: {sorted_by_duration[-1]['title']} ({sorted_by_duration[-1]['duration_minutes']:.1f} minutes)")
        
        # Token density (tokens per minute)
        valid_videos = [v for v in video_stats if v["duration_seconds"] > 0]
        if valid_videos:
            token_densities = [v["total_tokens"] / (v["duration_seconds"] / 60) for v in valid_videos]
            avg_density = statistics.mean(token_densities)
            print(f"📈 Average tokens per minute: {avg_density:.1f}")
            
            # Find most/least dense videos
            max_density_idx = token_densities.index(max(token_densities))
            min_density_idx = token_densities.index(min(token_densities))
            print(f"📈 Highest token density: {valid_videos[max_density_idx]['title']} ({token_densities[max_density_idx]:.1f} tokens/min)")
            print(f"📈 Lowest token density: {valid_videos[min_density_idx]['title']} ({token_densities[min_density_idx]:.1f} tokens/min)")


def main():
    """Main function for command-line usage."""
    import sys
    
    metadata_file = "transcripts/metadata.json"
    export_csv = False
    
    # Parse command line arguments
    for arg in sys.argv[1:]:
        if arg == "--export":
            export_csv = True
        elif not arg.startswith("--"):
            metadata_file = arg
    
    try:
        analyzer = MetadataAnalyzer(metadata_file)
        analyzer.print_full_analytics()
        
        # Optionally export to CSV
        if export_csv:
            analyzer.export_to_csv()
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
