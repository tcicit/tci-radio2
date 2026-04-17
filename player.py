import mpv
try:
    from ttkbootstrap.dialogs import Messagebox
except ImportError:
    # Fallback if ttkbootstrap is not available or for tests without GUI
    import tkinter
    Messagebox = tkinter.messagebox
import re # For regular expression matching
import config # Import the config module

class RadioPlayer:
    def __init__(self, status_callback=None, recent_songs_callback=None):
        try:
            self.player = mpv.MPV(ytdl=True, input_default_bindings=False) # input_default_bindings=False to prevent mpv's own keybindings
        except Exception as e:
            Messagebox.showerror(f"Could not initialize MPV: {e}\nEnsure libmpv is installed.", title="MPV Error")
            exit(1)
        self.current_station_name = None
        self.current_station_url = None # Store the current station URL
        self.status_callback = status_callback
        self.recent_songs_callback = recent_songs_callback
        self.recent_songs = []
        self.max_recent_songs = config.PLAYER_MAX_RECENT_SONGS # Maximum number of recent songs to keep

        # Define and decorate the observer *inside* __init__ after self.player is created
        @self.player.property_observer('media-title')
        def media_title_observer(_name, _value): # _value wird nicht mehr direkt weitergegeben
            if self.status_callback:
                self.status_callback() # Einfach signalisieren, dass sich was geändert hat

            # Update recent songs list if the title is valid (using _value directly)
            if _value and _value.strip():
                cleaned_title = _value.strip()
                # 1. Avoid adding if it's the same as the most recent song
                if self.recent_songs and self.recent_songs[0] == cleaned_title:
                    return
                if self._is_valid_song_title(cleaned_title):
                    if cleaned_title not in self.recent_songs:
                        self.recent_songs.insert(0, cleaned_title)
                        self.recent_songs = self.recent_songs[:self.max_recent_songs]
                        if self.recent_songs_callback:
                            # Pass a copy to prevent external modification
                            self.recent_songs_callback(self.recent_songs)

    # The rest of the methods are defined outside __init__ as usual instance methods

    def _is_valid_song_title(self, cleaned_title):
        """
        Checks if a cleaned title string is likely a valid song title or just stream metadata.
        Returns True if it's likely a song title, False otherwise.
        """
        if not cleaned_title or not cleaned_title.strip():
            return False # Empty or whitespace-only titles are not valid

        lower_cleaned_title = cleaned_title.lower()

        # 1. Avoid if it's the same as the current station name
        if self.current_station_name and lower_cleaned_title == self.current_station_name.lower():
            #print(f"DEBUG: Skipping title as it matches station name: {cleaned_title}")
            return False

        # 2. Filter out common stream/playlist identifiers or parts of URLs
        if lower_cleaned_title.endswith(config.PLAYER_TITLE_FILTER_ENDSWITH_PATTERNS):
            #print(f"DEBUG: Skipping playlist-like title: {cleaned_title}")
            return False
        
        # Check for patterns like "mp3_128", "aac_64", "mp2_128" etc.
        stream_quality_patterns = config.PLAYER_TITLE_FILTER_STREAM_QUALITY_PATTERNS
        is_quality_string = False
        for pattern in stream_quality_patterns: # Already uses config
            if pattern in lower_cleaned_title and len(cleaned_title) < config.PLAYER_TITLE_FILTER_SHORT_LENGTH and any(char.isdigit() for char in cleaned_title):
                is_quality_string = True
                break
        if is_quality_string:
            #print(f"DEBUG: Skipping stream quality-like title: {cleaned_title}")
            return False

        # 3. Filter out complex URL-like strings, identifiers, or direct IP addresses
        if lower_cleaned_title.startswith(config.PLAYER_TITLE_FILTER_STARTSWITH_URL_PREFIXES):
            # print(f"DEBUG: Skipping title as it starts with http(s)://: {cleaned_title}")
            return False

        if ('?' in cleaned_title or '#' in cleaned_title or '&' in cleaned_title):
            common_param_indicators = config.PLAYER_TITLE_FILTER_URL_PARAM_INDICATORS # Already uses config
            if any(param in lower_cleaned_title for param in common_param_indicators):
                # print(f"DEBUG: Skipping title due to URL parameters/fragments: {cleaned_title}")
                return False

        # 4. Filter for strings with very low alphanumeric content (potential garbage)
        #    Only apply to longer strings to avoid affecting short, possibly symbolic, titles.
        #    Note: The IP address check from the original code was removed here as it was redundant with the alnum check or startsWith check.
        title_no_space_or_hyphen = cleaned_title.replace(" ", "").replace("-", "") # Consider other chars like _ / : .
        if len(title_no_space_or_hyphen) > config.PLAYER_TITLE_FILTER_ALNUM_MIN_LENGTH: 
            alnum_count = sum(1 for char in title_no_space_or_hyphen if char.isalnum())
            if len(title_no_space_or_hyphen) > 0 and (alnum_count / len(title_no_space_or_hyphen)) < config.PLAYER_TITLE_FILTER_ALNUM_RATIO_THRESHOLD:
                # print(f"DEBUG: Skipping title due to very low alphanumeric ratio: {cleaned_title}")
                return False

        # If all checks pass, it's likely a valid song title
        return True


    def play_station(self, station_name, station_url):
        self.current_station_name = station_name
        self.current_station_url = station_url # Store for potential filtering
        try:
            self.player.play(station_url)
            if self.status_callback:
                self.status_callback() # Signal an RadioApp
        except Exception as e:
            if self.status_callback:
                self.status_callback() # Status trotzdem aktualisieren
            Messagebox.showerror(f"Could not start station {station_name}:\n{station_url}\nError: {e}", title="Playback Error")

    def stop(self):
        if self.player: # Check if player object exists
            self.player.stop()
        self.current_station_name = None
        self.current_station_url = None
        if self.status_callback:
            self.status_callback() # Signal an RadioApp

    def set_volume(self, volume_level):
        self.player.volume = volume_level

    def get_volume(self): # Added check for player existence
        return self.player.volume if self.player else config.DEFAULT_VOLUME # Return default if player not initialized