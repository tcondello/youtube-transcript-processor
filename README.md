# YouTube Transcript Processor

A streamlined Python workflow for downloading, processing, and analyzing YouTube video transcripts using OpenAI's embedding technology.

## 🚀 **Single Entry Point**

Everything is now accessible through one script: `youtube_processor.py`

```bash
python youtube_processor.py <command> [options]
```

## 📋 **Available Commands**

| Command | Description | Example |
|---------|-------------|---------|
| `process <url>` | Process a single video | `python youtube_processor.py process "https://youtube.com/watch?v=VIDEO_ID"` |
| `batch <file>` | Process videos from text file | `python youtube_processor.py batch videos_to_process.txt` |
| `quick` | Interactive video adding | `python youtube_processor.py quick` |
| `retry` | Retry failed URLs | `python youtube_processor.py retry` |
| `analytics` | Show collection analytics | `python youtube_processor.py analytics` |
| `export` | Export analytics to CSV | `python youtube_processor.py export` |
| `repair` | Repair corrupted metadata | `python youtube_processor.py repair` |
| `help` | Show help message | `python youtube_processor.py help` |

## ✨ **Features**

- **🎬 Single Script**: One entry point for all functionality
- **📥 Transcript Download**: Automated YouTube transcript extraction
- **🤖 OpenAI Integration**: Text tokenization and embedding
- **📊 Rich Analytics**: Comprehensive metadata and statistics
- **🔄 Batch Processing**: Process many videos from text files
- **💾 Smart Retry**: Automatic saving and retry of failed URLs
- **📈 Progress Tracking**: Real-time processing status
- **🌍 Multi-language**: Support for various transcript languages

## 🚀 **Quick Start**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up your configuration:**
   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key
   ```

3. **Process your first video:**
   ```bash
   python youtube_processor.py process "https://youtube.com/watch?v=VIDEO_ID"
   ```

4. **See what you can do:**
   ```bash
   python youtube_processor.py help
   ```

## 📁 **File Structure**

```
audio_rag_pc/
├── youtube_processor.py          # 🎯 MAIN ENTRY POINT
├── example.py                    # 📚 COMPREHENSIVE EXAMPLE
├── requirements.txt              # 📦 DEPENDENCIES
├── env.example                   # ⚙️  CONFIGURATION TEMPLATE
├── README.md                     # 📖 THIS FILE
├── videos_to_process.txt         # 📝 URL COLLECTION FILE
├── failed_urls.txt              # 🔄 FAILED URL RETRY FILE
├── transcripts/                  # 📁 OUTPUT DIRECTORY
│   ├── text/                     # 📄 TRANSCRIPT FILES
│   ├── pickles/                  # 🥒 EMBEDDING FILES
│   └── metadata.json            # 📊 COLLECTION METADATA
├── transcript_processor.py       # 🔧 CORE PROCESSING LOGIC
├── tokenize_text.py             # 🤖 OPENAI INTEGRATION
├── metadata_analytics.py        # 📈 ANALYTICS ENGINE
└── youtube_transcript_downloader.py # 📥 YOUTUBE API
```

## 🎯 **Usage Examples**

### **Single Video Processing**
```bash
python youtube_processor.py process "https://youtube.com/watch?v=VIDEO_ID"
```

### **Batch Processing**
```bash
# Edit videos_to_process.txt with your URLs
python youtube_processor.py batch videos_to_process.txt
```

### **Interactive Mode**
```bash
python youtube_processor.py quick
```

### **Retry Failed URLs**
```bash
python youtube_processor.py retry
```

### **View Analytics**
```bash
python youtube_processor.py analytics
```

### **Export to CSV**
```bash
python youtube_processor.py export
```

## ⚙️ **Configuration**

Copy `env.example` to `.env` and configure:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key (required) | - |
| `OPENAI_EMBEDDING_MODEL` | OpenAI embedding model | `text-embedding-ada-002` |
| `OUTPUT_DIRECTORY` | Directory for output files | `transcripts` |
| `MAX_TOKENS_PER_CHUNK` | Max tokens per text chunk | `7500` |
| `DEFAULT_LANGUAGE` | Default transcript language | `en` |
| `DELAY_BETWEEN_REQUESTS` | Base delay between requests (seconds) | `6.0` |
| `RANDOM_JITTER` | Random delay variation (seconds) | `2.0` |
| `MAX_RETRIES` | Maximum retry attempts | `3` |
| `BACKOFF_MULTIPLIER` | Exponential backoff multiplier | `2.0` |

## 📊 **Output Structure**

The system creates organized outputs:

- **Text Files**: `transcripts/text/VIDEO_ID.txt`
- **Embedding Files**: `transcripts/pickles/VIDEO_ID.pkl`
- **Metadata**: `transcripts/metadata.json` with comprehensive video info
- **Analytics**: CSV export with detailed statistics

## 🛡️ **Anti-Ban Protection**

The system includes intelligent rate limiting to prevent IP blocking:

- **⏳ Smart Delays**: Configurable delays between requests (default: 6 seconds)
- **🎲 Random Jitter**: Adds unpredictability to request timing (±2 seconds)
- **🔄 Automatic Retries**: Failed requests are retried with exponential backoff
- **🚫 Rate Limit Detection**: Automatically detects and responds to blocking
- **📊 Progress Tracking**: Shows delays and retry attempts in real-time

**Configuration:**
```bash
# In your .env file
DELAY_BETWEEN_REQUESTS=6.0      # Base delay in seconds
RANDOM_JITTER=2.0              # Random variation
MAX_RETRIES=3                  # Retry attempts
BACKOFF_MULTIPLIER=2.0         # Exponential backoff
```

## 🔄 **Workflow**

1. **Add URLs** to `videos_to_process.txt` or use interactive mode
2. **Process videos** with `python youtube_processor.py batch`
3. **Check results** with `python youtube_processor.py analytics`
4. **Retry failures** with `python youtube_processor.py retry`
5. **Export data** with `python youtube_processor.py export`

## 🛠️ **Requirements**

- Python 3.6+
- OpenAI API key
- Internet connection for YouTube access

## 📚 **Example**

Run the comprehensive example to see everything in action:

```bash
python example.py
```

## 🆘 **Help**

Get detailed help for any command:

```bash
python youtube_processor.py help
python youtube_processor.py <command> --help
```

## 📄 **License**

This project is provided as-is for educational and personal use.
