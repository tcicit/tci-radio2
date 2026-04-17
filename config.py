# --- Application Constants ---
APP_NAME = "TCI Radio Scheduler"
APP_VERSION = "1.3" # Version from tci_radio.py

CONFIG_FILE_NAME = "radio_config.json"
DEFAULT_THEME = "litera"
DEFAULT_VOLUME = 70
APP_NAME_DOMAIN = "tciradio"  # Domain for gettext
DEFAULT_LANGUAGE = "en"     # Default language code (e.g., 'en', 'de')

# Radio Browser API
RADIO_BROWSER_API_BASE_URL = "https://de1.api.radio-browser.info/json"
RADIO_BROWSER_COUNTRIES_URL = f"{RADIO_BROWSER_API_BASE_URL}/countries?order=name&hidebroken=true"
RADIO_BROWSER_TAGS_URL = f"{RADIO_BROWSER_API_BASE_URL}/tags?order=stationcount&reverse=true&hidebroken=true&limit=150"
RADIO_BROWSER_STATIONS_SEARCH_URL = f"{RADIO_BROWSER_API_BASE_URL}/stations/search"
API_TIMEOUT = 10 # Seconds
API_STATION_LIMIT = 100 # Maximum number of stations per search query

ICON_FILE_NAME = "radio_icon.png"

# --- UI Settings (tci_radio.py) ---
APP_INITIAL_SETUP_DELAY_MS = 100
APP_SCHEDULER_JOIN_TIMEOUT_SECONDS = 2

# Padding for main layout elements
MAIN_WINDOW_PANE_PACK_PADDING = 10  # For main_pane.pack(padx=10, pady=10)
UI_LABELFRAME_PADDING = 5           # For ttkbs.Labelframe(..., padding=5)
UI_LISTBOX_PACK_PADDING = 5         # For listbox.pack(padx=5, pady=5)
UI_BUTTON_FRAME_PACK_PADDING = 5    # For buttons_frame.pack(padx=5, pady=5)
UI_FRAME_PACK_PADDING = 5           # For general frame packing (e.g., Labelframe.pack(padx=UI_FRAME_PACK_PADDING))

# Padding for specific buttons or groups
UI_BUTTON_IN_FRAME_PACK_PADX = 2    # For button.pack(side=tk.LEFT, padx=2) in station/schedule frames
UI_CONTROL_BUTTON_PACK_PADX = 5
UI_CONTROL_BUTTON_PACK_PADY = 5

# Volume control UI
UI_VOLUME_FRAME_PACK_PADX = 5
UI_VOLUME_FRAME_PACK_PADY = 10
VOLUME_SCALE_MIN = 0
VOLUME_SCALE_MAX = 100

# Recent songs UI
UI_RECENT_SONGS_FRAME_PACK_PADX = 5
UI_RECENT_SONGS_FRAME_PACK_PADY = 10
UI_RECENT_SONGS_LISTBOX_CONTAINER_PACK_PADDING = 2

# Status bar UI
UI_STATUS_BAR_PACK_PADX = 5
UI_STATUS_BAR_PACK_PADY = 2

# --- Dialog Settings (dialogs.py) ---
DIALOG_GENERAL_BODY_PADDING = 15      # For ttkbs.Frame(self, padding=(15,15)) in dialog bodies
DIALOG_STANDARD_OFFSET_X = 50         # Default X offset for dialogs from parent
DIALOG_STANDARD_OFFSET_Y = 50         # Default Y offset for dialogs from parent
DIALOG_ENTRY_WIDTH_STANDARD = 40      # Default width for tk.Entry in dialogs
DIALOG_WIDGET_GRID_PADX = 5           # padx for .grid() in dialogs
DIALOG_WIDGET_GRID_PADY = 5           # pady for .grid() in dialogs
DIALOG_BUTTON_FRAME_GRID_PADY_TOP = 10 # pady for button frame in .grid()
DIALOG_BUTTON_PACK_PADX = 5           # padx for buttons packed in a dialog's button frame

SCHEDULE_DIALOG_TIME_ENTRY_WIDTH = 10
SCHEDULE_DIALOG_STATION_COMBO_WIDTH = 38

ONLINE_SEARCH_DIALOG_OFFSET_X = 30
ONLINE_SEARCH_DIALOG_OFFSET_Y = 30
ONLINE_SEARCH_DIALOG_INITIAL_DELAY_MS = 200
ONLINE_SEARCH_DIALOG_COUNTRY_COMBO_WIDTH = 20
ONLINE_SEARCH_DIALOG_TAG_COMBO_WIDTH = 20
ONLINE_SEARCH_DIALOG_NAME_ENTRY_WIDTH = 30
ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_WIDTH = 60
ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_HEIGHT = 15
ONLINE_SEARCH_RESULTS_LISTBOX_PACK_PADDING = 5

INFO_DIALOG_INITIAL_WIDTH = 600
INFO_DIALOG_INITIAL_HEIGHT = 400
INFO_DIALOG_TEXT_FRAME_PADY_BOTTOM = 10
INFO_DIALOG_OK_BUTTON_PADY_TOP = 5

# --- Documentation File Paths ---
DOCS_DIR = "docs" # Directory relative to the script
ABOUT_FILE_NAME = "about.md"
HELP_FILE_NAME = "help.md"

# --- Player Settings (player.py) ---
PLAYER_MAX_RECENT_SONGS = 12
PLAYER_TITLE_FILTER_SHORT_LENGTH = 20
PLAYER_TITLE_FILTER_ALNUM_MIN_LENGTH = 15
PLAYER_TITLE_FILTER_ALNUM_RATIO_THRESHOLD = 0.4 # Float
PLAYER_TITLE_FILTER_STREAM_QUALITY_PATTERNS = ["mp3_", "aac_", "ogg_", "flac_", "mp2_"] # List of strings
PLAYER_TITLE_FILTER_URL_PARAM_INDICATORS = [ # List of strings
    "playerid=", "skey=", "token=", "session=", "aw_0_1st", 
    "amsparams=", "icy=", "listenerid=", "streamid="
]
PLAYER_TITLE_FILTER_ENDSWITH_PATTERNS = ( # Tuple of strings
    ".m3u", ".pls", ".m3u8", ".xspf", ".asx", ".xml", "stream", 
    ".mp3", ".aac", ".ogg", ".flac", ".mp2"
)
PLAYER_TITLE_FILTER_STARTSWITH_URL_PREFIXES = ( # Tuple of strings
    "http://", 
    "https://"
)
