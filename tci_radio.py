#!/usr/bin/python3

from dialogs import StationDialog, ScheduleEntryDialog, OnlineStationSearchDialog, InfoDialog
from player import RadioPlayer
import builtins
import tkinter as tk
from tkinter import ttk  # messagebox wird durch ttkbootstrap.dialogs ersetzt
import json
import os
import time
import schedule
import threading
from datetime import datetime
import sys  # Import for sys.modules added
import locale  # For determining system locale
import gettext  # For internationalization
import webbrowser  # For opening URLs

# Import constants and shared texts from config.py
# This will import APP_NAME_DOMAIN, DEFAULT_LANGUAGE, initialize_translated_texts etc.
from config import *
import config  # Import the module itself to access its namespace

# --- Internationalization Setup (before UI class) ---
LOCALE_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'locale')
_active_lang_code = DEFAULT_LANGUAGE  # Initialize with default from config


def get_initial_translator_object_and_language_code():
    global _active_lang_code
    selected_lang_from_config = None
    if os.path.exists(CONFIG_FILE_NAME):
        try:
            with open(CONFIG_FILE_NAME, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                selected_lang_from_config = config_data.get(
                    "selected_language")
        except (json.JSONDecodeError, IOError):
            print(
                f"Warning: Could not read or parse {CONFIG_FILE_NAME} for language setting.")
            pass

    if selected_lang_from_config:
        _active_lang_code = selected_lang_from_config
    else:
        # Replace locale.getdefaultlocale()
        try:
            # Attempt to set the locale to the user's default.
            # This is necessary for getlocale() to accurately reflect the user's environment.
            try:
                locale.setlocale(locale.LC_ALL, '') # Use '' for the default user locale
            except locale.Error:
                print("Warning: Could not set locale to user's default. Using application default language.")
                _active_lang_code = DEFAULT_LANGUAGE
            else:
                # Try to get the language code from LC_MESSAGES first
                # locale.getlocale() returns a tuple like ('en_US', 'UTF-8') or (None, None)
                lang_code_tuple = locale.getlocale(locale.LC_MESSAGES)
                if lang_code_tuple and lang_code_tuple[0]:
                    # lang_code_tuple[0] is the language code, e.g., 'en_US', 'de_DE', 'fr'
                    _active_lang_code = lang_code_tuple[0].split('_')[0].lower()
                else:
                    # Fallback to LC_CTYPE if LC_MESSAGES didn't yield a language code
                    lang_code_tuple_ctype = locale.getlocale(locale.LC_CTYPE)
                    if lang_code_tuple_ctype and lang_code_tuple_ctype[0]:
                        _active_lang_code = lang_code_tuple_ctype[0].split('_')[0].lower()
                    else:
                        print("Warning: Could not determine system language from locale. Using application default language.")
                        _active_lang_code = DEFAULT_LANGUAGE
        except Exception as e: # Catch-all for any other unexpected issues during locale detection
            print(f"Warning: An unexpected error occurred while detecting system locale: {e}. Using application default language.")
            _active_lang_code = DEFAULT_LANGUAGE

    if not _active_lang_code:  # Final fallback
        _active_lang_code = DEFAULT_LANGUAGE

    try:
        translator_object = gettext.translation(APP_NAME_DOMAIN, localedir=LOCALE_DIR, languages=[
                                         _active_lang_code], fallback=True)
    except FileNotFoundError:
        print(
            f"WARNING: Translation for '{_active_lang_code}' not found. Trying 'en'.")
        translator_object = gettext.translation(
            APP_NAME_DOMAIN, localedir=LOCALE_DIR, languages=['en'], fallback=True)
        _active_lang_code = 'en'  # Update if fallback occurred

    return translator_object, _active_lang_code


# Get the initial translator object and language code
initial_translator, initial_active_lang_code = get_initial_translator_object_and_language_code()
builtins.__dict__['_'] = initial_translator.gettext # Set global _ function

# --- End Internationalization Setup ---

try:
    import ttkbootstrap as ttkbs
    from ttkbootstrap.dialogs import Messagebox
except ImportError:
    tk.messagebox.showerror(_("Error"), _(
        "ttkbootstrap not found. Please install: pip install ttkbootstrap"))
    exit(1)

try:
    import mpv
except ImportError:
    Messagebox.show_error(_("Error"), _(
        "python-mpv not found. Please install: pip install python-mpv"), title=_("Dependency Error"))
    exit(1)

try:
    import requests
except ImportError:
    # Not a hard error, as online search is optional, but a warning is good.
    print(_("WARNING: 'requests' module not found. Online station search is not available. Install with: pip install requests"))

# Importiere eigene Module


class RadioApp:
    def __init__(self, root):
        self.root = root
        # Initialize ttkbootstrap Style AFTER root tk.Tk() is created but before widgets
        # The theme is applied by creating a Style instance.
        # The actual theme name will be loaded from config.
        self.style = ttkbs.Style()
        self.translator = initial_translator # Store the translator object
        self.current_theme = self.style.theme.name  # Get initial theme name
        # Store the language used for this session
        self.selected_language = initial_active_lang_code

        self.root.title(_(APP_NAME))  # APP_NAME from config is translated here
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # --- Set window icon ---
        try:
            # Expects an icon file (e.g., radio_icon.png) in the same directory as the script.
            # __file__ gives the path to the current script.
            script_dir = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(script_dir, ICON_FILE_NAME)

            if os.path.exists(icon_path):
                app_icon = tk.PhotoImage(file=icon_path)
                # True ensures it's the default icon
                self.root.iconphoto(True, app_icon)
            else:
                print(_("Note: Icon file not found at {path}. Default icon will be used.").format(
                    path=icon_path))
        except tk.TclError as e:
            print(
                _("Error loading icon: {error}. Default icon will be used.").format(error=e))
        # --- End set window icon ---

        self.radio_player = RadioPlayer(
            status_callback=self.update_status_bar,
            recent_songs_callback=self.handle_recent_songs_update
        )
        self.radio_stations = {}  # Will be populated by load_config
        self.timeschema = []
        # New: Controls whether the schedule actively switches/starts stations
        self.scheduled_playback_active = False
        self.current_playback_source = None  # "schedule", "manual", or None
        self.load_config()

        self.scheduler_thread = None
        # Must be before setup_ui in case on_closing is called early
        self.stop_scheduler_event = threading.Event()

        self.setup_ui()
        # Theme is applied after UI setup
        self.style.theme_use(self.current_theme)

        self.populate_station_list()
        self.populate_schedule_list()

        # Delay the call to ensure the main window is fully initialized
        # before potentially displaying message boxes or updating the status bar.
        self.root.after(
            config.APP_INITIAL_SETUP_DELAY_MS, 
            self.apply_schedule_and_start_initial_station_safely)
        self.start_scheduler_thread()

    def update_status_bar(self, message=None): # Optionalen Parameter 'message' hinzugefügt
        try:
            # Prüfe, ob das Fenster noch existiert, bevor versucht wird, es zu aktualisieren.
            # Check if the window still exists before trying to update it.
            if not hasattr(self, 'status_var') or not self.root.winfo_exists():
                return

            if message: # Wenn eine spezifische Nachricht übergeben wurde, diese verwenden
                self.status_var.set(message)
                return

            # Ansonsten, die Nachricht basierend auf dem aktuellen Zustand ableiten

            final_status = ""
            # Direkter Zugriff auf Player-Eigenschaften für den aktuellen Zustand
            station_name = self.radio_player.current_station_name
            media_title = None
            if station_name and hasattr(self.radio_player.player, 'media_title'):
                media_title = self.radio_player.player.media_title

            if station_name:  # Etwas spielt
                prefix = ""
                if self.current_playback_source == "schedule":
                    prefix = _("Schedule") + ": "
                elif self.current_playback_source == "manual":
                    prefix = _("Manual") + ": "
                
                current_info = f"{_('Playing')}: {station_name}"
                if media_title and media_title.strip():
                    current_info += f" - {_('Title')}: {media_title.strip()}"
                final_status = prefix + current_info
            else:  # Nichts spielt
                if self.scheduled_playback_active:
                    final_status = _("Schedule active. Waiting for next station.")
                else:
                    final_status = _("Radio stopped. Schedule inactive.")
            
            self.status_var.set(final_status)
        except tk.TclError as e:
            if "application has been destroyed" in str(e).lower():
                # This can happen if the app is closing and a callback
                # still tries to update the GUI. In this case, it's safe to ignore the error.
                # print(f"DEBUG: update_status_bar called on destroyed app: {message}") # Optional for debugging
                pass
            else:
                raise  # Other TclError errors should still be raised

    def setup_ui(self):
        # Main Panes
        main_pane = ttkbs.Panedwindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, 
                       padx=config.MAIN_WINDOW_PANE_PACK_PADDING, pady=config.MAIN_WINDOW_PANE_PACK_PADDING)

        # --- Menu Bar ---
        self.setup_menu()

        # Left Pane: Stations and Schedule
        left_pane = ttk.Frame(main_pane)
        main_pane.add(left_pane, weight=1)  # Allow left pane to expand and be resized by user

        # Station Management
        station_frame = ttkbs.Labelframe(
            left_pane, text=_("Radio Stations"), padding=config.UI_LABELFRAME_PADDING)
        station_frame.pack(fill=tk.BOTH, expand=True, 
                           padx=config.UI_FRAME_PACK_PADDING, pady=config.UI_FRAME_PACK_PADDING)

        self.station_listbox = tk.Listbox(station_frame, exportselection=False)
        self.station_listbox.pack(fill=tk.BOTH, expand=True, 
                                  padx=config.UI_LISTBOX_PACK_PADDING, pady=config.UI_LISTBOX_PACK_PADDING)
        self.station_listbox.bind(
            "<Button-3>", self.show_station_context_menu)  # Right-click

        station_buttons_frame = ttkbs.Frame(station_frame)
        station_buttons_frame.pack(fill=tk.X, 
                                   padx=config.UI_BUTTON_FRAME_PACK_PADDING, pady=config.UI_BUTTON_FRAME_PACK_PADDING)
        ttkbs.Button(station_buttons_frame, text=_("Add"), command=self.add_station,
                     bootstyle="primary-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)
        ttkbs.Button(station_buttons_frame, text=_(
            "Edit"), command=self.edit_station, bootstyle="info-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)
        ttkbs.Button(station_buttons_frame, text=_("Delete"), command=self.delete_station,
                     bootstyle="danger-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)

        # Schedule Management
        schedule_frame = ttkbs.Labelframe(
            left_pane, text=_("Schedule"), padding=config.UI_LABELFRAME_PADDING)
        schedule_frame.pack(fill=tk.BOTH, expand=True, 
                            padx=config.UI_FRAME_PACK_PADDING, pady=config.UI_FRAME_PACK_PADDING)

        self.schedule_listbox = tk.Listbox(
            schedule_frame, exportselection=False)
        self.schedule_listbox.pack(fill=tk.BOTH, expand=True, 
                                   padx=config.UI_LISTBOX_PACK_PADDING, pady=config.UI_LISTBOX_PACK_PADDING)

        schedule_buttons_frame = ttkbs.Frame(schedule_frame)
        schedule_buttons_frame.pack(fill=tk.X, 
                                    padx=config.UI_BUTTON_FRAME_PACK_PADDING, pady=config.UI_BUTTON_FRAME_PACK_PADDING)
        ttkbs.Button(schedule_buttons_frame, text=_("Add"), command=self.add_schedule_entry,
                     bootstyle="primary-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)
        ttkbs.Button(schedule_buttons_frame, text=_(
            "Edit"), command=self.edit_schedule_entry, bootstyle="info-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)
        ttkbs.Button(schedule_buttons_frame, text=_(
            "Delete"), command=self.delete_schedule_entry, bootstyle="danger-outline").pack(side=tk.LEFT, padx=config.UI_BUTTON_IN_FRAME_PACK_PADX)

        # Right Pane: Controls
        controls_frame = ttkbs.Labelframe(
            main_pane, text=_("Controls"), padding=config.UI_LABELFRAME_PADDING)
        main_pane.add(controls_frame, weight=1)  # Allow right pane to expand and be resized by user
        ttkbs.Button(controls_frame, text=_("Start/Resume Schedule"),
                     command=self.start_scheduled_playback, bootstyle="primary").pack(pady=config.UI_CONTROL_BUTTON_PACK_PADY, 
                                                                                      padx=config.UI_CONTROL_BUTTON_PACK_PADX, fill=tk.X)
        ttkbs.Button(controls_frame, text=_("Play Selected Station Manually"),
                     command=self.manual_play_selected_station, bootstyle="success").pack(pady=config.UI_CONTROL_BUTTON_PACK_PADY, 
                                                                                           padx=config.UI_CONTROL_BUTTON_PACK_PADX, fill=tk.X)
        ttkbs.Button(controls_frame, text=_("Stop Radio"), command=self.stop_radio_and_deactivate_schedule,
                     bootstyle="warning").pack(pady=config.UI_CONTROL_BUTTON_PACK_PADY, 
                                               padx=config.UI_CONTROL_BUTTON_PACK_PADX, fill=tk.X)
        ttkbs.Button(controls_frame, text=_("Exit"), command=self.on_closing,
                     bootstyle="danger").pack(pady=config.UI_CONTROL_BUTTON_PACK_PADY, 
                                              padx=config.UI_CONTROL_BUTTON_PACK_PADX, fill=tk.X)

        volume_frame = ttkbs.Frame(controls_frame)
        volume_frame.pack(pady=config.UI_VOLUME_FRAME_PACK_PADY, padx=config.UI_VOLUME_FRAME_PACK_PADX, fill=tk.X)
        ttkbs.Label(volume_frame, text=_("Volume:")).pack(side=tk.LEFT)
        self.volume_scale = ttkbs.Scale(
            volume_frame, from_=config.VOLUME_SCALE_MIN, to=config.VOLUME_SCALE_MAX, orient=tk.HORIZONTAL, command=self.set_volume, bootstyle="info")
        current_volume = self.radio_player.get_volume()
        if current_volume is not None:
            # mpv volume can be > 100
            self.volume_scale.set(
                current_volume if current_volume <= 100 else 100)
        else:  # Shouldn't happen if mpv was initialized correctly
            self.volume_scale.set(DEFAULT_VOLUME)  # DEFAULT_VOLUME from config
        self.volume_scale.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Recently Played Songs
        recent_songs_frame = ttkbs.Labelframe(
            controls_frame, text=_("Recently Played"), padding=config.UI_LABELFRAME_PADDING)
        recent_songs_frame.pack(pady=config.UI_RECENT_SONGS_FRAME_PACK_PADY, 
                                padx=config.UI_RECENT_SONGS_FRAME_PACK_PADX, fill=tk.BOTH, expand=True)

        # Frame to hold listbox and scrollbars
        listbox_container = ttkbs.Frame(recent_songs_frame)
        listbox_container.pack(fill=tk.BOTH, expand=True, 
                               padx=config.UI_RECENT_SONGS_LISTBOX_CONTAINER_PACK_PADDING, pady=config.UI_RECENT_SONGS_LISTBOX_CONTAINER_PACK_PADDING)

        self.recent_songs_listbox = tk.Listbox(
            listbox_container, height=self.radio_player.max_recent_songs, exportselection=False, activestyle='none')

        # Vertical Scrollbar
        vsb = ttkbs.Scrollbar(
            listbox_container, orient=tk.VERTICAL, command=self.recent_songs_listbox.yview)
        self.recent_songs_listbox.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Horizontal Scrollbar
        hsb = ttkbs.Scrollbar(
            listbox_container, orient=tk.HORIZONTAL, command=self.recent_songs_listbox.xview)
        self.recent_songs_listbox.configure(xscrollcommand=hsb.set)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        self.recent_songs_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Status Bar
        self.status_var = tk.StringVar()
        self.status_var.set(_("Ready."))
        status_bar = ttkbs.Label(self.root, textvariable=self.status_var,
                                 relief=tk.SUNKEN, anchor=tk.W, bootstyle="secondary")  # Example bootstyle
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=config.UI_STATUS_BAR_PACK_PADX, pady=config.UI_STATUS_BAR_PACK_PADY)

    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File Menu
        file_menu = ttkbs.Menu(menubar, tearoff=0)
        menubar.add_cascade(label=_("File"), menu=file_menu)
        file_menu.add_command(
            label=_("Search Online Stations..."), command=self.show_online_search_dialog)
        file_menu.add_separator()
        file_menu.add_command(label=_("Exit"), command=self.on_closing)

        # View Menu
        view_menu = ttkbs.Menu(menubar, tearoff=0)
        menubar.add_cascade(label=_("View"), menu=view_menu)
        theme_menu = ttkbs.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label=_("Theme"), menu=theme_menu)

        for theme_name in self.style.theme_names():
            theme_menu.add_command(label=theme_name.capitalize(
            ), command=lambda t=theme_name: self.change_theme(t))

        view_menu.add_separator()

        # Language Submenu
        lang_menu = ttkbs.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label=_("Language"), menu=lang_menu)

        available_langs = self.get_available_languages()
        for lang_name, lang_code_val in available_langs.items():
            lang_menu.add_command(label=lang_name,
                                  command=lambda lc=lang_code_val: self.change_language(lc))

        # Help Menu
        help_menu = ttkbs.Menu(menubar, tearoff=0)
        menubar.add_cascade(label=_("Help"), menu=help_menu)
        help_menu.add_command(label=_("Instructions"),
                              command=self.show_help_dialog)
        help_menu.add_command(label=_("About {0}").format(
            APP_NAME), command=self.show_about_dialog)

    def show_station_context_menu(self, event):
        """Shows a context menu for the selected station."""
        selection_indices = self.station_listbox.curselection()
        if not selection_indices:
            return

        selected_index = selection_indices[0]
        station_name = self.station_listbox.get(selected_index)
        station_data = self.radio_stations.get(station_name)

        if not station_data:
            return

        context_menu = tk.Menu(self.root, tearoff=0)

        stream_url = station_data.get("url")
        homepage_url = station_data.get("homepage", "")

        # Geänderte Reihenfolge und Separator:
        # Zuerst Optionen zum Kopieren anbieten.
        if stream_url:
            context_menu.add_command(label=_("Copy Stream URL"),
                                     command=lambda url=stream_url: self.copy_to_clipboard(url, _("Stream URL copied.")))

        if homepage_url:
            context_menu.add_command(label=_("Copy Homepage URL"),
                                     command=lambda url=homepage_url: self.copy_to_clipboard(url, _("Homepage URL copied.")))
            # Separator vor der Aktion, die eine externe Anwendung öffnet.
            if stream_url:  # Nur Separator hinzufügen, wenn schon ein Eintrag darüber ist
                context_menu.add_separator()
            context_menu.add_command(label=_("Open Website"),
                                     command=lambda url=homepage_url: webbrowser.open_new_tab(url))

        if context_menu.index(tk.END) is not None:  # Check if any items were added
            context_menu.tk_popup(event.x_root, event.y_root)

    def show_about_dialog(self):
        message = self._load_and_format_doc_text(config.ABOUT_FILE_NAME)
        title = _("About {0}").format(_(config.APP_NAME))
        if message:
            # Use the custom InfoDialog for resizable, scrollable text
            InfoDialog(self.root, title=title, text_content=message)
        else:
             Messagebox.show_error(
                _("Could not load About text for language '{lang_code}'.").format(lang_code=self.selected_language),
                title=_("Error Loading Text"), parent=self.root)
        
    def show_help_dialog(self):
        message = self._load_and_format_doc_text(config.HELP_FILE_NAME)
        title = _("Help / Instructions")
        if message:
            # Use the custom InfoDialog for resizable, scrollable text
            InfoDialog(self.root, title=title, text_content=message)
        else:
             Messagebox.show_error(
                _("Could not load Help text for language '{lang_code}'.").format(lang_code=self.selected_language),
                title=_("Error Loading Text"), parent=self.root)

    def _load_and_format_doc_text(self, filename):
        """Loads text from a language-specific markdown file and formats it."""
        _ = self.translator.gettext # Use the instance translator
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Try the currently selected language first
        file_path = os.path.join(script_dir, config.DOCS_DIR, self.selected_language, filename)
        
        # If file not found for selected language, try fallback (e.g., 'en')
        if not os.path.exists(file_path) and self.selected_language != DEFAULT_LANGUAGE:
             file_path = os.path.join(script_dir, config.DOCS_DIR, DEFAULT_LANGUAGE, filename)
             print(f"WARNING: Doc file not found for {self.selected_language}, falling back to {DEFAULT_LANGUAGE}: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            print(f"ERROR: Doc file not found: {file_path}")
            return None # Indicate failure
        except Exception as e:
            print(f"ERROR reading doc file {file_path}: {e}")
            return None # Indicate failure

        # Prepare arguments for formatting
        format_args = {
            'app_name': _(config.APP_NAME),
            'config_file_name': config.CONFIG_FILE_NAME
        }
        if filename == config.ABOUT_FILE_NAME:
            format_args['app_version'] = config.APP_VERSION

        formatted_content = content.format(**format_args)
        return formatted_content


    def get_available_languages(self):
        """Scans the locale directory for available languages and returns a dict."""
        languages = {}  # Use a dict to map display name to lang code
        # Ensure English is always an option, assuming 'en' is the base or always available
        languages[_("English")] = "en"

        if os.path.isdir(LOCALE_DIR):
            for lang_code_dir in os.listdir(LOCALE_DIR):
                mo_file_path = os.path.join(
                    LOCALE_DIR, lang_code_dir, "LC_MESSAGES", f"{APP_NAME_DOMAIN}.mo")
                if os.path.isfile(mo_file_path):
                    if lang_code_dir == "de":
                        # Or "Deutsch" if you have a translation for "German"
                        languages[_("Deutsch")] = "de"
                    elif lang_code_dir == "en":
                        # Already added, but confirms
                        languages[_("English")] = "en"
                    elif lang_code_dir == "fr":
                        # Already added, but confirms
                        languages[_("Francais")] = "fr"
                    elif lang_code_dir == "it":
                        # Already added, but confirms
                        languages[_("Italiano")] = "it"
                    # Add more known languages here with their translated names
                    # else:
                    #    languages[lang_code_dir.capitalize()] = lang_code_dir # Fallback display name
        return languages

    def change_language(self, lang_code):
        if lang_code == self.selected_language:
            return  # Already selected
        self.selected_language = lang_code
        
        try:
            new_translator = gettext.translation(APP_NAME_DOMAIN, localedir=LOCALE_DIR, languages=[lang_code], fallback=True)
        except FileNotFoundError:
            print(f"WARNING: Translation for '{lang_code}' not found. Falling back to 'en'.")
            new_translator = gettext.translation(APP_NAME_DOMAIN, localedir=LOCALE_DIR, languages=['en'], fallback=True)
            self.selected_language = 'en' # Update if fallback occurred

        builtins.__dict__['_'] = new_translator.gettext
        self.translator = new_translator # Update the instance translator
        self.save_config()  # Save the new language choice (now selected_language might be 'en' if fallback)
        
        # Show message after updating translator so the message itself is translated if possible
        # (though a restart is needed for full UI, this message might use the new lang)
        _ = self.translator.gettext # Get the new translation function
        Messagebox.show_info(
            _("Language changed. Please restart the application for changes to take full effect."),
            title=_("Language Change"), # This title will use the new language if available
            parent=self.root
        )

    def change_theme(self, theme_name):
        print(f"Switching theme to: {theme_name}")
        self.style.theme_use(theme_name)
        self.current_theme = theme_name
        self.save_config()  # Save new theme preference to config

    def handle_recent_songs_update(self, songs_list):
        """Callback from RadioPlayer to update the recent songs listbox."""
        if not self.root.winfo_exists():  # Check if window still exists
            return

        def update_ui():
            if not self.recent_songs_listbox.winfo_exists():
                return
            self.recent_songs_listbox.delete(0, tk.END)
            for song_title in songs_list:
                self.recent_songs_listbox.insert(tk.END, song_title)
        self.root.after(0, update_ui)  # Schedule update in main Tk thread

    def set_volume(self, val):
        self.radio_player.set_volume(float(val))

    def load_config(self):
        if os.path.exists(CONFIG_FILE_NAME):
            try:
                with open(CONFIG_FILE_NAME, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    loaded_stations = loaded_config.get("radio_stations", {})

                    # Convert old station format to new if necessary
                    self.radio_stations = {}
                    for name, data in loaded_stations.items():
                        if isinstance(data, str):  # Old format: "Station Name": "stream_url"
                            self.radio_stations[name] = {
                                "url": data, "homepage": ""}
                        # New format: "Station Name": {"url": ..., "homepage": ...}
                        elif isinstance(data, dict):
                            self.radio_stations[name] = data
                        # Else: unknown format, skip or log

                    self.timeschema = loaded_config.get("timeschema", [])
                    self.current_theme = loaded_config.get(
                        "current_theme", DEFAULT_THEME)
                    # self.selected_language is already initialized globally.
                    # No need to load it here again for the current session's translations,
                    # but it's good that it's part of the config for next startup.
            except json.JSONDecodeError:
                Messagebox.show_error(
                    _("Error reading {file}. Default values will be used.").format(
                        file=CONFIG_FILE_NAME),
                    title=_("Configuration Error")
                )
                self.set_default_config()
        else:
            self.set_default_config()
            # Save config only if it's a fresh setup, otherwise load_config might
            # be called multiple times. Let initial setup handle saving if needed.
            # self.save_config() # Save defaults if no config file - this is okay here.

    def set_default_config(self):
        self.radio_stations = {
            "SRF 1 GR": {"url": "https://stream.srg-ssr.ch/regi_gr/mp3_128.m3u", "homepage": "https://www.srf.ch/radio-srf-1/regionaljournal-graubuenden"},
            "Swiss Pop": {"url": "https://stream.srg-ssr.ch/rsp/mp3_128.m3u", "homepage": "https://www.srf.ch/radio-srf-pop"},
            "American Roots": {"url": "https://cast1.torontocast.com:2305/stream", "homepage": "https://www.americanrootsradio.com/"}
        }
        self.timeschema = [
            ("00:00", "Swiss Pop"),  # End time is implicit (start of next)
            ("12:30", "SRF 1 GR"),
            ("13:00", "Swiss Pop"),
            ("16:00", "SRF 1 GR"),
            ("19:00", "Swiss Pop")
        ]
        self.current_theme = DEFAULT_THEME

    def save_config(self):
        config = {
            "radio_stations": self.radio_stations,
            "timeschema": self.timeschema,
            "current_theme": self.current_theme,
            "selected_language": self.selected_language  # Save current language
        }
        try:
            with open(CONFIG_FILE_NAME, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4)
        except IOError as e:
            Messagebox.show_error(
                _("Could not save configuration to {file}.\n{error}").format(
                    file=CONFIG_FILE_NAME, error=e),
                title=_("Save Error")
            )

    def populate_station_list(self):
        self.station_listbox.delete(0, tk.END)
        for name in self.radio_stations.keys():
            self.station_listbox.insert(tk.END, name)

    def add_station(self):
        dialog = StationDialog(self.root, title=_("Add New Station"))
        if dialog.result:
            name = dialog.result["name"]
            url = dialog.result["url"]
            homepage = dialog.result.get("homepage", "")
            if name in self.radio_stations:
                Messagebox.show_warning(
                    _("A station named '{name}' already exists.").format(
                        name=name),
                    title=_("Already Exists"), parent=self.root
                )
                return
            self.radio_stations[name] = {"url": url, "homepage": homepage}
            self.populate_station_list()
            self.save_config()

    def show_online_search_dialog(self):
        if 'requests' not in sys.modules:
            Messagebox.show_error(
                _("The 'requests' module is required for online search.\nPlease install: pip install requests"),
                title=_("Module Missing"), parent=self.root
            )
            return

        dialog = OnlineStationSearchDialog(self.root)
        if dialog.result_station:
            name = dialog.result_station["name"]
            url = dialog.result_station["url"]
            homepage = dialog.result_station.get(
                "homepage", "")  # Get homepage from search result
            if name in self.radio_stations:
                Messagebox.show_warning(
                    _("A station named '{name}' already exists.").format(
                        name=name),
                    title=_("Already Exists"), parent=self.root
                )
                return
            self.radio_stations[name] = {"url": url, "homepage": homepage}
            self.populate_station_list()
            self.save_config()

    def edit_station(self):
        selected_idx = self.station_listbox.curselection()
        if not selected_idx:
            return
        old_name = self.station_listbox.get(selected_idx[0])
        old_station_data = self.radio_stations.get(old_name, {})
        old_url = old_station_data.get("url", "")
        old_homepage = old_station_data.get("homepage", "")

        dialog = StationDialog(self.root, title=_(
            "Edit Station"), station_name=old_name, station_url=old_url, station_homepage=old_homepage)
        if dialog.result:
            new_name = dialog.result["name"]
            new_url = dialog.result["url"]
            new_homepage = dialog.result.get("homepage", "")

            if new_name != old_name and new_name in self.radio_stations:
                Messagebox.show_warning(
                    _("A station named '{name}' already exists.").format(
                        name=new_name),
                    title=_("Already Exists"), parent=self.root)
                return

            # Update station, potentially renaming
            if old_name != new_name:
                # Update schedule entries if station name changed
                for i, entry in enumerate(self.timeschema):
                    if entry[1] == old_name:
                        self.timeschema[i] = (entry[0], new_name)
                del self.radio_stations[old_name]  # remove old entry

            self.radio_stations[new_name] = {
                "url": new_url, "homepage": new_homepage}
            self.populate_station_list()
            self.populate_schedule_list()  # In case station name changed
            # Corrected indentation (Note: This comment might refer to a past state of the code)
            self.save_config()
            # Reapply schedule (without autostart if not active)
            self.apply_schedule_and_start_initial_station()

    def delete_station(self):
        selected_idx = self.station_listbox.curselection()
        if not selected_idx:
            return
        name = self.station_listbox.get(selected_idx[0])
        confirm_msg = _(
            "Really delete station '{name}'?\nThis will also remove all schedule entries for this station.").format(name=name)

        if Messagebox.yesno(confirm_msg, title=_("Confirm Delete")) == "Yes":
            del self.radio_stations[name]
            # Remove from schedule
            self.timeschema = [
                entry for entry in self.timeschema if entry[1] != name]

            self.populate_station_list()
            self.populate_schedule_list()
            self.save_config()
            self.apply_schedule_and_start_initial_station()  # Reapply schedule

    def populate_schedule_list(self):
        self.schedule_listbox.delete(0, tk.END)
        # Sort timeschema by time for display
        sorted_schedule = sorted(
            self.timeschema, key=lambda x: datetime.strptime(x[0], "%H:%M").time())
        self.timeschema = sorted_schedule  # Keep internal list sorted too
        for time_str, station_name in self.timeschema:
            self.schedule_listbox.insert(
                tk.END, f"{time_str} - {station_name}")

    def add_schedule_entry(self):
        if not self.radio_stations:
            Messagebox.show_info(
                _("Please add radio stations first."), title=_("No Stations"))
            return

        station_names = list(self.radio_stations.keys())

        if not station_names:  # Shouldn't happen due to the check above, but just in case
            Messagebox.show_info(_("No stations available for the schedule."), title=_(
                "No Stations"), parent=self.root)
            return

        dialog = ScheduleEntryDialog(self.root, title=_(
            "Add New Schedule Entry"), station_names=station_names)
        if dialog.result:
            time_str = dialog.result["time"]
            station_name = dialog.result["station"]
            self.timeschema.append((time_str, station_name))
            self.populate_schedule_list()  # This also sorts
            self.save_config()
            self.apply_schedule_and_start_initial_station()  # Reapply schedule

    def edit_schedule_entry(self):
        selected_idx_tuple = self.schedule_listbox.curselection()
        if not selected_idx_tuple:
            return

        actual_index = selected_idx_tuple[0]

        # Hole das ursprüngliche Tupel direkt aus self.timeschema über den Index.
        # Get the original tuple directly from self.timeschema via the index.
        # This is more robust than reconstructing from the Listbox string for comparison.
        if actual_index < 0 or actual_index >= len(self.timeschema):
            # Shouldn't happen if Listbox and timeschema are in sync.
            Messagebox.show_error(
                _("Error: Selection is not in sync with schedule data."),
                title=_("Synchronization Error"), parent=self.root
            )
            return

        original_entry_from_schema = self.timeschema[actual_index]
        old_time_str, old_station_name = original_entry_from_schema

        station_names = list(self.radio_stations.keys())
        dialog = ScheduleEntryDialog(self.root,
                                     title=_("Edit Schedule Entry"),
                                     station_names=station_names,
                                     current_time_str=old_time_str,
                                     current_station_name=old_station_name)
        if dialog.result:
            new_time_str = dialog.result["time"]
            new_station_name = dialog.result["station"]
            # Ersetze den Eintrag direkt am Index
            # Replace the entry directly at the index
            self.timeschema[actual_index] = (new_time_str, new_station_name)
            self.populate_schedule_list()  # Sorts
            self.save_config()
            self.apply_schedule_and_start_initial_station()  # Reapply schedule

    def delete_schedule_entry(self):
        selected_idx = self.schedule_listbox.curselection()
        if not selected_idx:  # selected_idx ist ein Tupel, z.B. (0,)
            return

        actual_index = selected_idx[0]
        entry_str = self.schedule_listbox.get(actual_index)
        # Reconstructing time_str and station_name is no longer necessary for .remove
        # time_str, station_name = entry_str.split(" - ", 1)
        confirm_msg = _("Really delete schedule entry '{entry}'?").format(
            entry=entry_str)

        if Messagebox.yesno(confirm_msg, title=_("Confirm Delete")) == "Yes":
            del self.timeschema[actual_index]  # Delete entry by index
            self.populate_schedule_list()
            self.save_config()
            self.apply_schedule_and_start_initial_station()  # Reapply schedule

    def start_scheduled_playback(self):
        if not self.radio_stations:
            Messagebox.show_info(_("No stations configured. Please add stations first."), title=_(
                "No Stations"), parent=self.root)
            return
        if not self.timeschema:
            Messagebox.show_info(_("No schedule configured. No station can be started automatically."), title=_(
                "No Schedule"), parent=self.root)
            return

        self.scheduled_playback_active = True
        current_station_key = self._determine_current_station_key()
        if current_station_key and current_station_key in self.radio_stations:
            station_url = self.radio_stations[current_station_key]["url"]
            self.current_playback_source = "schedule" # Vor play_station setzen
            self.radio_player.play_station(current_station_key, station_url)
            # update_status_bar wird durch Player-Callback getriggert
        else:
            self.current_playback_source = None # Nichts spielt aktiv vom Schedule
            self.update_status_bar() # Explizit aufrufen, da kein Player-Callback kommt

    def manual_play_selected_station(self):
        # Manual playback does not directly affect self.scheduled_playback_active.
        # If the schedule was active, it remains active and may take over later.
        selected_idx = self.station_listbox.curselection()
        if not selected_idx:
            Messagebox.show_info(
                _("Please select a station from the list first."), title=_("No Selection"))
            return
        station_name = self.station_listbox.get(selected_idx[0])
        station_data = self.radio_stations.get(station_name)
        if not station_data:
            Messagebox.show_error(_("Station data for '{name}' not found.").format(
                name=station_name), title=_("Error"))
        station_url = station_data.get("url")
        if station_url:
            self.current_playback_source = "manual" # Vor play_station setzen
            self.radio_player.play_station(station_name, station_url)
            # update_status_bar wird durch Player-Callback getriggert
        else:
            Messagebox.show_error(_("URL for station '{name}' not found.").format(
                name=station_name), title=_("Error"))

    def _determine_current_station_key(self):
        if not self.timeschema:
            return None
        now_time_obj = datetime.now().time()

        # Ensure timeschema is sorted by time for this logic
        sorted_schedule = sorted(self.timeschema, key=lambda x: datetime.strptime(x[0], "%H:%M").time())

        current_station_key = None
        # Find the latest schedule whose start time has passed
        for start_str, station_key_in_loop in reversed(sorted_schedule):
            slot_start_time = datetime.strptime(start_str, "%H:%M").time()
            if now_time_obj >= slot_start_time:
                current_station_key = station_key_in_loop
                break

        # If no schedule time is passed yet (e.g. current time is before the first schedule of the day),
        # then pick the station from the last schedule entry of the day (implies it runs overnight).
        if current_station_key is None and sorted_schedule:
            # Station from the last entry of the day
            current_station_key = sorted_schedule[-1][1]

        return current_station_key

    def stop_radio_and_deactivate_schedule(self):
        self.scheduled_playback_active = False
        self.current_playback_source = None
        self.radio_player.stop() # Löst Player-Callback aus, der update_status_bar aufruft
        self.update_status_bar() # Sicherstellen, dass der Status korrekt ist, falls Player schon gestoppt war
        
    def set_initial_sash_position(self, paned_window):
        """Sets the initial sash position to the middle after the window is drawn."""
        try:
            # Force geometry calculation
            self.root.update_idletasks()
            # Get the total width of the paned window
            total_width = paned_window.winfo_width()
            if total_width > 0:
                # Set the sash position to the middle (index 0 refers to the first sash)
                paned_window.sashpos(0, int(total_width * 0.5))
                # print(f"DEBUG: Set sash position to {int(total_width * 0.5)}") # Optional debug print
            else:
                 # If width is still 0, try again later (less common but safe)
                 # print("DEBUG: Panedwindow width is 0, retrying sashpos later.") # Optional debug print
                 self.root.after(100, self.set_initial_sash_position, paned_window)

        except Exception as e:
             print(_("WARNING: Could not set initial sash position: {}").format(e))


    def scheduled_station_change(self, station_name, station_url):
        if not self.scheduled_playback_active:
            # current_playback_source bleibt unverändert, da der Benutzer möglicherweise manuell etwas abspielt.
            # Die Statusleiste soll anzeigen, dass der Zeitplan etwas tun würde.
            self.root.after(0, lambda: self.update_status_bar(
                _("Time for '{station}'. Press 'Start/Resume Schedule'.").format(station=station_name)))
            return

        print(_("Scheduler: Switching to {station}").format(
            station=station_name))
        self.current_playback_source = "schedule" # Vor play_station setzen
        self.radio_player.play_station(station_name, station_url)
        # update_status_bar wird durch Player-Callback getriggert

    def apply_schedule_and_start_initial_station_safely(self):
        """Wrapper to ensure the method is not called if the window has already been destroyed."""
        try:
            if self.root.winfo_exists():
                self.apply_schedule_and_start_initial_station()
        except tk.TclError as e:
            if "application has been destroyed" in str(e).lower():
                print(
                    _("INFO: apply_schedule_and_start_initial_station_safely: Application was already closed."))
            else:
                raise

    def apply_schedule_and_start_initial_station(self):
        schedule.clear()
        has_valid_schedule_entries = False
        # Collect entries with issues for a summary message
        problematic_entries_for_messagebox = []

        for time_str, station_key in self.timeschema:
            if station_key not in self.radio_stations:
                print(_("WARNING: Station '{station}' in schedule not found in station list. Entry '{time} - {station}' will be skipped.").format(
                    station=station_key, time=time_str
                ))
                # Optional: Dies auch in problematic_entries_for_messagebox aufnehmen, wenn gewünscht
                continue  # Skip this entry entirely

            # Get the stream URL
            station_url = self.radio_stations[station_key]["url"]
            try:
                # Validate time format before passing it to schedule.at().
                # datetime.strptime ensures HH is 00-23 and MM is 00-59.
                datetime.strptime(time_str, "%H:%M")

                # Wenn strptime erfolgreich war, sollte schedule.at() auch funktionieren.
                schedule.every().day.at(time_str).do(
                    self.scheduled_station_change,
                    station_name=station_key,
                    station_url=station_url
                )
                has_valid_schedule_entries = True
            # Catches errors from strptime (e.g., "25:00", "12:345", "abc")
            except ValueError:
                msg = _("Invalid time format '{time}' for station '{station}'. Entry will be skipped.").format(
                    time=time_str, station=station_key)
                print(f"{_('WARNING')}: {msg}")
                problematic_entries_for_messagebox.append(
                    f"'{time_str} - {station_key}' ({_('Format error')})")
            except schedule.ScheduleValueError as e:  # Should be rare if strptime passed, but as a safeguard
                msg = _("Error scheduling '{time}' for station '{station}': {error}. Entry will be skipped.").format(
                    time=time_str, station=station_key, error=e)
                print(f"{_('WARNING')}: {msg}")
                problematic_entries_for_messagebox.append(
                    f"'{time_str} - {station_key}' ({_('Scheduling error')})")
            except Exception as e:  # Catches all other unexpected errors for this entry
                msg = _("Unexpected error processing schedule entry '{time} - {station}': {error}. Entry will be skipped.").format(
                    time=time_str, station=station_key, error=e)
                print(f"{_('WARNING')}: {msg}")
                problematic_entries_for_messagebox.append(
                    f"'{time_str} - {station_key}' ({_('Unexpected error')})")

        if problematic_entries_for_messagebox:
            error_list_str = "\n".join(
                [f"- {item}" for item in problematic_entries_for_messagebox])
            Messagebox.show_warning(
                _("Some schedule entries could not be loaded due to errors:\n\n") +
                error_list_str +
                _("\n\nPlease correct these entries in the schedule editor."),
                title=_("Errors in Schedule"),
                parent=self.root
            )

        # Update status bar based on valid entries
        if not self.radio_stations:
            self.update_status_bar(_("No stations configured."))
        elif not self.timeschema:  # No entries at all
            self.update_status_bar(
                _("No schedule. Manual playback or schedule creation required."))
        elif not has_valid_schedule_entries and self.timeschema:  # Entries exist, but none were valid
            self.update_status_bar(
                _("Schedule contains no valid entries. Please correct."))
        elif not has_valid_schedule_entries:  # Fallback if timeschema is empty or all are invalid
            self.update_status_bar(
                _("No valid schedule entries. Manual playback or schedule creation required."))
        else:
            initial_station_key = self._determine_current_station_key()
            if initial_station_key and initial_station_key in self.radio_stations:
                self.update_status_bar(
                    _("Ready. '{station}' would play. Press 'Start/Resume Schedule'.").format(station=initial_station_key))
            else:  # Shouldn't happen if timeschema exists and _determine_current_station_key works
                self.update_status_bar(
                    _("Schedule loaded. Press 'Start/Resume Schedule'."))
        # self.scheduled_playback_active remains untouched, only changed by user action

    def scheduler_loop(self):
        while not self.stop_scheduler_event.is_set():
            schedule.run_pending()
            time.sleep(1)
        print(_("Scheduler thread terminated."))

    def start_scheduler_thread(self):
        if self.scheduler_thread is None or not self.scheduler_thread.is_alive():
            self.stop_scheduler_event.clear()
            self.scheduler_thread = threading.Thread(
                target=self.scheduler_loop, daemon=True)
            self.scheduler_thread.start()
            print(_("Scheduler thread started."))

    def on_closing(self):
        if Messagebox.okcancel(_("Do you really want to exit the radio?"), title=_("Exit")) == "OK":
            self.stop_scheduler_event.set()
            if self.scheduler_thread and self.scheduler_thread.is_alive():
                # Wait for scheduler to finish
                self.scheduler_thread.join(timeout=config.APP_SCHEDULER_JOIN_TIMEOUT_SECONDS)
            self.radio_player.stop()
            # Explicitly tell mpv to quit to free resources, especially on Windows
            if hasattr(self.radio_player.player, 'quit') and callable(self.radio_player.player.quit):
                self.radio_player.player.quit()
            elif hasattr(self.radio_player.player, 'terminate') and callable(self.radio_player.player.terminate):
                self.radio_player.player.terminate()  # terminate might be more forceful
            self.root.destroy()


if __name__ == "__main__":
    # root = tk.Tk() # Standard Tkinter root
    # For ttkbootstrap, it's often better to let Style() handle the root or use ttkbs.Window
    # However, creating Style() inside RadioApp and passing tk.Tk() root works.
    # If you want the window itself to be a ttkbs.Window, you'd do:
    # root = ttkbs.Window(themename="litera") # or load from config before creating window
    root = tk.Tk()  # Standard Tk root, ttkbootstrap.Style will theme it.
    app = RadioApp(root)
    root.mainloop()
