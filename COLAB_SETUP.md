# Google Colab Setup Guide

## 🚨 **Important: Colab IP Blocking Issues**

Google Colab instances often get blocked by YouTube due to:
- **Shared IP addresses** (multiple users on same IP)
- **Cloud provider detection** (YouTube blocks many cloud IPs)
- **High request volume** from Colab users

## 🔧 **Colab-Specific Solutions**

### **1. Install Dependencies**
```python
!pip install youtube-transcript-api openai tiktoken numpy python-dotenv yt-dlp pandas
```

### **2. Clone/Upload Your Code**
```python
# Option A: Clone from GitHub
!git clone https://github.com/yourusername/audio_rag_pc.git
%cd audio_rag_pc

# Option B: Upload files manually
# Upload youtube_processor.py, transcript_processor.py, etc.
```

### **3. Set Environment Variables**
```python
import os
os.environ['DELAY_BETWEEN_REQUESTS'] = '20.0'  # Much longer delays for Colab
os.environ['RANDOM_JITTER'] = '10.0'           # More random variation
os.environ['MAX_RETRIES'] = '5'                # More retries
os.environ['BACKOFF_MULTIPLIER'] = '3.0'       # Steeper backoff
```

### **4. Use Conservative Settings**
The script automatically detects Colab and adjusts settings, but you can override:

```python
# In your Colab notebook
import os
os.environ['DELAY_BETWEEN_REQUESTS'] = '30.0'  # 30 seconds between requests
os.environ['RANDOM_JITTER'] = '15.0'           # ±15 seconds variation
```

## 🛡️ **Anti-Ban Strategies for Colab**

### **Strategy 1: Ultra-Conservative (Recommended)**
```python
# 30-45 second delays between requests
os.environ['DELAY_BETWEEN_REQUESTS'] = '30.0'
os.environ['RANDOM_JITTER'] = '15.0'
```

### **Strategy 2: Process Fewer Videos**
```python
# Process only 5-10 videos per session
# Wait 1-2 hours between sessions
```

### **Strategy 3: Use Different Colab Instances**
- **New instance** = New IP address
- **Different time zones** = Different IP pools
- **Premium Colab** = Better IP reputation

## 📱 **Colab Usage Example**

```python
# 1. Set conservative environment variables
import os
os.environ['DELAY_BETWEEN_REQUESTS'] = '30.0'
os.environ['RANDOM_JITTER'] = '15.0'
os.environ['MAX_RETRIES'] = '5'

# 2. Run with minimal videos first
!python youtube_processor.py batch videos_to_process.txt

# 3. Check results
!python youtube_processor.py analytics
```

## 🚫 **Common Colab Errors & Solutions**

### **Error: 'videos'**
- **Cause**: yt-dlp metadata fetching fails in Colab
- **Solution**: Use longer delays, fewer videos per session

### **Error: IP Blocked**
- **Cause**: Colab IP is blocked by YouTube
- **Solution**: Wait 2-4 hours, use new Colab instance

### **Error: Transcript not available**
- **Cause**: Video has no automated transcript
- **Solution**: Check video manually, skip if no transcript

## 💡 **Pro Tips for Colab**

1. **Start Small**: Process 2-3 videos first to test
2. **Use Premium**: Colab Pro has better IP reputation
3. **Time Your Sessions**: Avoid peak YouTube usage times
4. **Monitor Progress**: Check analytics between batches
5. **Have Backup**: Keep local copy of your code

## 🔄 **Alternative Approaches**

If Colab continues to fail:

1. **Local Machine**: Use your personal computer (better IP reputation)
2. **VPN Rotation**: Use VPN services to rotate IPs
3. **Cloud VPS**: Use services like DigitalOcean, AWS (better IP reputation)
4. **Staggered Processing**: Process videos over several days

## 📊 **Monitoring in Colab**

```python
# Check your progress
!python youtube_processor.py analytics

# Export results
!python youtube_processor.py export

# Check failed URLs
!cat failed_urls.txt
```

## 🆘 **Getting Help**

If you continue to have issues:

1. **Check the full error traceback** (now enabled)
2. **Try with just 1-2 videos first**
3. **Use ultra-conservative delays (30+ seconds)**
4. **Consider processing locally instead of Colab**

Remember: **Colab is great for development, but local processing is more reliable for YouTube transcripts!**
