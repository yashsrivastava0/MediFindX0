import whisper  # This is correct if you have openai-whisper installed
import os

def transcribe_audio(audio_path):
    """
    Agent E: Voice transcription with better error handling and user guidance.
    """
    if not audio_path or not os.path.exists(audio_path):
        return """🎤 **Voice Input Status**

**Error:** No audio file provided or file not found.

**How to use voice input:**
1. **Record audio** using the microphone button
2. **Upload an audio file** (MP3, WAV, M4A formats supported)
3. **Click 'Transcribe'** to convert speech to text

**Tips for best results:**
• Speak clearly and at a normal pace
• Minimize background noise
• Keep the microphone close to your mouth
• Use short, clear phrases for medicine names"""
    
    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        
        if not result["text"] or result["text"].strip() == "":
            return """🎤 **Voice Transcription Complete**

**Result:** No speech detected in the audio.

**Possible reasons:**
• Audio file contains only background noise
• Speech was too quiet or unclear
• Audio file is corrupted or empty
• Microphone was not properly activated

**Suggestions:**
• Try recording again with clearer speech
• Speak louder and more clearly
• Ensure microphone is working properly
• Check audio file quality before uploading"""
        
        transcribed_text = result["text"].strip()
        
        return f"""🎤 **Voice Transcription Complete**

**Transcribed Text:** "{transcribed_text}"

**Next Steps:**
• Copy this text to the medicine name field
• Click 'Search by Name' to get detailed information
• Or use the transcribed text in other features

**Note:** Verify the transcribed text is correct before proceeding with medicine searches."""
        
    except RuntimeError as e:
        if "ffmpeg" in str(e).lower():
            return """🎤 **Voice Transcription Error**

**Error:** ffmpeg is not installed on your system.

**What this means:**
• The voice transcription feature requires ffmpeg
• This is a system dependency for audio processing

**Solutions:**
1. **For Windows:** Download ffmpeg from https://ffmpeg.org/download.html
2. **For Mac:** Install via Homebrew: `brew install ffmpeg`
3. **For Linux:** Install via package manager: `sudo apt-get install ffmpeg`

**Alternative Methods:**
• Type medicine names directly in the text field
• Upload images for OCR processing
• Use the app's other features normally

**Current Workaround:**
• Text input works normally
• Image upload works normally
• All other features are available"""
        
        else:
            return f"""🎤 **Voice Transcription Error**

**Error:** {str(e)}

**Troubleshooting:**
• Check if the audio file is valid and not corrupted
• Try recording a new audio file
• Ensure audio format is supported (MP3, WAV, M4A)
• Try using text input instead

**Alternative Methods:**
• Use the text input field for direct entry
• Upload images for OCR processing
• Use the app's other features normally"""
    
    except Exception as e:
        return f"""🎤 **Voice Transcription Error**

**Unexpected Error:** {str(e)}

**Troubleshooting:**
• Try recording a new audio file
• Check audio file format and quality
• Ensure microphone permissions are granted
• Try using text input instead

**Alternative Methods:**
• Type medicine names directly
• Upload images for OCR
• Use all other app features normally

**Technical Support:**
• Check system audio settings
• Verify microphone is working
• Try a different browser if applicable"""