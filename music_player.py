# complex_audio_player.py

import sounddevice as sd
import soundfile as sf
from abc import ABC, abstractmethod

class AudioSource(ABC):
    """Abstract base for all audio sources."""

    @abstractmethod
    def get_data(self):
        """Return (data, sample_rate) tuple."""
        pass


class FileAudioSource(AudioSource):
    """Audio source that reads from a file."""

    def __init__(self, filename: str):
        self.filename = filename
        self._data = None
        self._rate = None

    def get_data(self):
        if self._data is None:
            self._data, self._rate = sf.read(self.filename, dtype='float32')
        return self._data, self._rate


class AudioEffect(ABC):
    """Abstract base for audio effects."""

    @abstractmethod
    def apply(self, data, rate):
        """Modify audio data."""
        pass


class NoEffect(AudioEffect):
    """A do-nothing effect (placeholder)."""

    def apply(self, data, rate):
        return data, rate


class AudioPipeline:
    """Handles applying effects to an audio source."""

    def __init__(self, source: AudioSource):
        self.source = source
        self.effects = []

    def add_effect(self, effect: AudioEffect):
        self.effects.append(effect)

    def process(self):
        data, rate = self.source.get_data()
        for effect in self.effects:
            data, rate = effect.apply(data, rate)
        return data, rate


class AudioOutputDevice:
    """Abstracts the output device."""

    def __init__(self, name: str = "Default"):
        self.name = name

    def play(self, data, rate):
        print(f"[AudioOutputDevice] Playing on device: {self.name}")
        sd.play(data, rate)
        sd.wait()


class AudioPlayer:
    """Facade for playing audio through a pipeline."""

    def __init__(self, source: AudioSource, output: AudioOutputDevice):
        self.pipeline = AudioPipeline(source)
        self.output = output

    def add_effect(self, effect: AudioEffect):
        self.pipeline.add_effect(effect)

    def play(self):
        data, rate = self.pipeline.process()
        self.output.play(data, rate)


# Example usage
if __name__ == "__main__":
    # Choose a file
    source = FileAudioSource("stego.wav")

    # Create an output device
    output = AudioOutputDevice(name="Default Device")

    # Set up player
    player = AudioPlayer(source, output)

    # Add optional effects (currently does nothing)
    player.add_effect(NoEffect())

    # Play audio
    player.play()
