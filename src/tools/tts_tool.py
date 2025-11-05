from typing import Optional, Dict
import wave
from pathlib import Path
from loguru import logger
from TTS.api import TTS
import numpy as np
from config.settings import settings


class TTSTool:
    """Tool for converting text to speech."""
    
    def __init__(self):
        self.model_name = settings.TTS_MODEL
        self.sample_rate = settings.TTS_SAMPLE_RATE
        self.tts = None
        self._initialize_tts()
    
    def _initialize_tts(self):
        """Initialize the TTS model."""
        
        try:
            logger.info(f"Loading TTS model: {self.model_name}")
            self.tts = TTS(model_name=self.model_name)
            logger.info("TTS model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load TTS model: {e}")
            raise
    
    def generate_audio(
        self,
        text: str,
        output_path: str,
        speaker: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate audio from text.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            speaker: Speaker name (if multi-speaker model)
            
        Returns:
            Dictionary with status and file information
        """
        
        try:
            output_path = Path(output_path)
            
            if not output_path.suffix:
                output_path = output_path.with_suffix('.wav')
            
            # Ensure parent directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"Generating audio for text length: {len(text)}")
            
            # Generate audio
            if speaker and self.tts.is_multi_speaker:
                self.tts.tts_to_file(
                    text=text,
                    file_path=str(output_path),
                    speaker=speaker
                )
            else:
                self.tts.tts_to_file(
                    text=text,
                    file_path=str(output_path)
                )
            
            # Get file size
            file_size = output_path.stat().st_size
            
            logger.info(f"Audio generated successfully: {output_path}")
            
            return {
                "status": "success",
                "message": f"Successfully generated audio at {output_path}",
                "file_path": str(output_path.resolve()),
                "file_size": file_size
            }
            
        except Exception as e:
            error_msg = str(e)[:200]
            logger.error(f"Audio generation failed: {error_msg}")
            return {
                "status": "error",
                "message": f"Audio generation failed: {error_msg}"
            }
    
    def generate_podcast_audio(
        self,
        podcast_script: str,
        output_filename: str = "podcast"
    ) -> Dict[str, str]:
        """
        Generate podcast audio with multiple speakers.
        
        Args:
            podcast_script: Script with speaker labels
            output_filename: Base filename for output
            
        Returns:
            Dictionary with status and file information
        """
        
        try:
            output_path = settings.PODCASTS_DIR / f"{output_filename}.wav"
            
            logger.info("Generating podcast audio")
            
            # Parse script to identify speakers
            segments = self._parse_podcast_script(podcast_script)
            
            # Generate audio for each segment
            audio_segments = []
            
            for segment in segments:
                speaker = segment['speaker']
                text = segment['text']
                
                # Generate audio for this segment
                temp_file = settings.CACHE_DIR / f"temp_{speaker}_{len(audio_segments)}.wav"
                
                result = self.generate_audio(
                    text=text,
                    output_path=str(temp_file),
                    speaker=speaker
                )
                
                if result['status'] == 'success':
                    audio_segments.append(temp_file)
            
            # Combine all segments
            self._combine_audio_files(audio_segments, output_path)
            
            # Clean up temp files
            for temp_file in audio_segments:
                temp_file.unlink(missing_ok=True)
            
            file_size = output_path.stat().st_size
            
            logger.info(f"Podcast audio generated: {output_path}")
            
            return {
                "status": "success",
                "message": f"Successfully generated podcast audio at {output_path}",
                "file_path": str(output_path.resolve()),
                "file_size": file_size
            }
            
        except Exception as e:
            error_msg = str(e)[:200]
            logger.error(f"Podcast audio generation failed: {error_msg}")
            return {
                "status": "error",
                "message": f"Podcast audio generation failed: {error_msg}"
            }
    
    def _parse_podcast_script(self, script: str) -> list:
        """
        Parse podcast script to extract speaker segments.
        
        Args:
            script: Script with format "Speaker: text"
            
        Returns:
            List of dictionaries with speaker and text
        """
        
        segments = []
        lines = script.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if ':' in line:
                parts = line.split(':', 1)
                speaker = parts[0].strip()
                text = parts[1].strip()
                
                segments.append({
                    'speaker': speaker,
                    'text': text
                })
        
        return segments
    
    def _combine_audio_files(
        self,
        audio_files: list,
        output_path: Path
    ):
        """
        Combine multiple audio files into one.
        
        Args:
            audio_files: List of audio file paths
            output_path: Output file path
        """
        
        try:
            combined_audio = []
            
            for audio_file in audio_files:
                with wave.open(str(audio_file), 'rb') as wf:
                    audio_data = wf.readframes(wf.getnframes())
                    combined_audio.append(audio_data)
            
            # Write combined audio
            with wave.open(str(output_path), 'wb') as wf:
                # Use parameters from first file
                with wave.open(str(audio_files[0]), 'rb') as first_wf:
                    wf.setnchannels(first_wf.getnchannels())
                    wf.setsampwidth(first_wf.getsampwidth())
                    wf.setframerate(first_wf.getframerate())
                
                for audio in combined_audio:
                    wf.writeframes(audio)
            
            logger.debug(f"Combined {len(audio_files)} audio files")
            
        except Exception as e:
            logger.error(f"Failed to combine audio files: {e}")
            raise
    
    def list_speakers(self) -> list:
        """List available speakers for multi-speaker models."""
        
        if self.tts and self.tts.is_multi_speaker:
            return self.tts.speakers
        return []