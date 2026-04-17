import tkinter as tk
from datetime import datetime
import threading
import sys # Für sys.modules Check

try:
    import ttkbootstrap as ttkbs
    from ttkbootstrap.dialogs import Messagebox
except ImportError:
    # This case should be caught by the main app,
    # but as a safeguard if this module is imported in isolation.
    print("ERROR: ttkbootstrap not found. Please install: pip install ttkbootstrap")
    # Create dummy classes so imports don't fail immediately,
    # but the app will not function correctly.
    class ttkbs: Frame = tk.Frame; Label = tk.Label; Entry = tk.Entry; Button = tk.Button; Combobox = tk.Frame; Scale = tk.Scale; Panedwindow = tk.PanedWindow; Labelframe = tk.LabelFrame; Scrollbar = tk.Scrollbar
    class Messagebox:
        @staticmethod
        def show_error(title, message, parent=None): print(f"ERROR [{title}]: {message}")
        @staticmethod
        def show_warning(title, message, parent=None): print(f"WARNING [{title}]: {message}")
        @staticmethod
        def show_info(title, message, parent=None): print(f"INFO [{title}]: {message}")
        @staticmethod
        def ok(message, title, parent=None): print(f"OK_DIALOG [{title}]: {message}") # Dummy implementation
        @staticmethod
        def yesno(message, title, parent=None): print(f"YESNO_DIALOG [{title}]: {message}"); return "No" # Dummy implementation

try:
    import requests
except ImportError:
    requests = None # Checked in OnlineStationSearchDialog

# --- Optional imports for Markdown rendering ---
try:
    import markdown
except ImportError:
    markdown = None
    print("INFO: 'markdown' module not found. Markdown text will be displayed raw. Install with: pip install markdown")

try:
    from tkinterhtml import HtmlFrame
except ImportError:
    HtmlFrame = None
    print("INFO: 'tkinterhtml' module not found. Markdown text will be displayed raw. Install with: pip install tkinterhtml")
# Importiere Konstanten, die von den Dialogen benötigt werden
from config import (
    APP_NAME, 
    RADIO_BROWSER_COUNTRIES_URL, 
    RADIO_BROWSER_TAGS_URL,
    RADIO_BROWSER_STATIONS_SEARCH_URL, 
    API_TIMEOUT, 
    API_STATION_LIMIT,
    DIALOG_GENERAL_BODY_PADDING,
    DIALOG_STANDARD_OFFSET_X,
    DIALOG_STANDARD_OFFSET_Y,
    DIALOG_ENTRY_WIDTH_STANDARD,
    DIALOG_WIDGET_GRID_PADX,
    DIALOG_WIDGET_GRID_PADY,
    DIALOG_BUTTON_FRAME_GRID_PADY_TOP,
    DIALOG_BUTTON_PACK_PADX,
    SCHEDULE_DIALOG_TIME_ENTRY_WIDTH,
    SCHEDULE_DIALOG_STATION_COMBO_WIDTH,
    ONLINE_SEARCH_DIALOG_OFFSET_X,
    ONLINE_SEARCH_DIALOG_OFFSET_Y,
    ONLINE_SEARCH_DIALOG_INITIAL_DELAY_MS,
    ONLINE_SEARCH_DIALOG_COUNTRY_COMBO_WIDTH,
    ONLINE_SEARCH_DIALOG_TAG_COMBO_WIDTH,
    ONLINE_SEARCH_DIALOG_NAME_ENTRY_WIDTH,
    ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_WIDTH,
    ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_HEIGHT,
    ONLINE_SEARCH_RESULTS_LISTBOX_PACK_PADDING,
    INFO_DIALOG_INITIAL_WIDTH,
    INFO_DIALOG_INITIAL_HEIGHT,
    INFO_DIALOG_TEXT_FRAME_PADY_BOTTOM,
    INFO_DIALOG_OK_BUTTON_PADY_TOP
)

class StationDialog(tk.Toplevel):
    """Dialog for adding or editing a radio station."""
    def __init__(self, parent, title="Station", station_name="", station_url="", station_homepage=""):
        # The 'title' parameter is usually set by the caller with an already translated string.
        super().__init__(parent) # ttkbs.ToplevelWindow could also be used for more theme consistency
        self.transient(parent) # Dialog stays on top of the main window
        self.title(title)
        self.parent = parent
        self.result = None
        self.name_var = tk.StringVar(value=station_name)
        self.url_var = tk.StringVar(value=station_url)
        self.homepage_var = tk.StringVar(value=station_homepage)

        body = ttkbs.Frame(self, padding=DIALOG_GENERAL_BODY_PADDING) # Use ttkbs.Frame for padding
        self.initial_focus = self.create_widgets(body)
        body.pack(fill=tk.BOTH, expand=True)

        self.create_buttons(body) # Pass 'body' to pack buttons into it

        self.grab_set() # Modal machen
        if not self.initial_focus:
            self.initial_focus = self

        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.geometry(f"+{parent.winfo_rootx()+DIALOG_STANDARD_OFFSET_X}+{parent.winfo_rooty()+DIALOG_STANDARD_OFFSET_Y}")
        self.initial_focus.focus_set()
        self.wait_window(self)

    def create_widgets(self, master):
        ttkbs.Label(master, text=_("Name:")).grid(row=0, column=0, sticky="w", 
                                               padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)
        name_entry = ttkbs.Entry(master, textvariable=self.name_var, width=DIALOG_ENTRY_WIDTH_STANDARD)
        name_entry.grid(row=0, column=1, sticky="ew", 
                        padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)

        ttkbs.Label(master, text=_("URL:")).grid(row=1, column=0, sticky="w", 
                                              padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)
        url_entry = ttkbs.Entry(master, textvariable=self.url_var, width=DIALOG_ENTRY_WIDTH_STANDARD)
        url_entry.grid(row=1, column=1, sticky="ew", 
                       padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)

        ttkbs.Label(master, text=_("Homepage URL (optional):")).grid(row=2, column=0, sticky="w", 
                                                                  padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)
        homepage_entry = ttkbs.Entry(master, textvariable=self.homepage_var, width=DIALOG_ENTRY_WIDTH_STANDARD)
        homepage_entry.grid(row=2, column=1, sticky="ew", 
                            padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)

        master.columnconfigure(1, weight=1)
        return name_entry

    def create_buttons(self, master):
        button_frame = ttkbs.Frame(master)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(DIALOG_BUTTON_FRAME_GRID_PADY_TOP,0)) # Adjusted row index
        ttkbs.Button(button_frame, text=_("OK"), command=self.ok, bootstyle="success").pack(side=tk.LEFT, padx=DIALOG_BUTTON_PACK_PADX)
        ttkbs.Button(button_frame, text=_("Cancel"), command=self.cancel, bootstyle="secondary").pack(side=tk.LEFT, padx=DIALOG_BUTTON_PACK_PADX)

    def ok(self, event=None):
        name = self.name_var.get().strip()
        url = self.url_var.get().strip()
        homepage = self.homepage_var.get().strip()
        if not name or not url:
            Messagebox.show_warning(_("Name and URL cannot be empty."), title=_("Input Missing"), parent=self)
            return
        self.result = {"name": name, "url": url, "homepage": homepage}
        self.destroy()

    def cancel(self, event=None):
        self.result = None
        self.destroy()

class ScheduleEntryDialog(tk.Toplevel):
    """Dialog for adding or editing a schedule entry."""
    def __init__(self, parent, title="Schedule Entry", station_names=None, current_time_str="", current_station_name=""):
        super().__init__(parent) # ttkbs.ToplevelWindow could also be used
        self.transient(parent)
        self.title(title)
        self.parent = parent
        self.result = None
        self.station_names = station_names if station_names else []

        self.time_var = tk.StringVar(value=current_time_str)
        self.station_var = tk.StringVar(value=current_station_name)

        body = ttkbs.Frame(self, padding=DIALOG_GENERAL_BODY_PADDING)
        self.initial_focus = self.create_widgets(body)
        body.pack(fill=tk.BOTH, expand=True)
        self.create_buttons(body)
        self.grab_set() # Make modal

        if not self.initial_focus:
            self.initial_focus = self

        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.geometry(f"+{parent.winfo_rootx()+DIALOG_STANDARD_OFFSET_X}+{parent.winfo_rooty()+DIALOG_STANDARD_OFFSET_Y}")
        self.initial_focus.focus_set()
        self.wait_window(self)

    def create_widgets(self, master):
        ttkbs.Label(master, text=_("Start Time (HH:MM):")).grid(row=0, column=0, sticky="w", 
                                                              padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)
        time_entry = ttkbs.Entry(master, textvariable=self.time_var, width=SCHEDULE_DIALOG_TIME_ENTRY_WIDTH)
        time_entry.grid(row=0, column=1, sticky="w", 
                        padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)

        ttkbs.Label(master, text=_("Station:")).grid(row=1, column=0, sticky="w", 
                                                  padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)
        station_combo = ttkbs.Combobox(master, textvariable=self.station_var, 
                                       values=self.station_names, state="readonly", 
                                       width=SCHEDULE_DIALOG_STATION_COMBO_WIDTH)
        if self.station_names and self.station_var.get() in self.station_names:
            station_combo.set(self.station_var.get())
        elif self.station_names:
            station_combo.current(0)
        station_combo.grid(row=1, column=1, sticky="ew", 
                           padx=DIALOG_WIDGET_GRID_PADX, pady=DIALOG_WIDGET_GRID_PADY)

        master.columnconfigure(1, weight=1)
        return time_entry

    def create_buttons(self, master):
        button_frame = ttkbs.Frame(master)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(DIALOG_BUTTON_FRAME_GRID_PADY_TOP,0))
        ttkbs.Button(button_frame, text=_("OK"), command=self.ok, bootstyle="success").pack(side=tk.LEFT, padx=DIALOG_BUTTON_PACK_PADX)
        ttkbs.Button(button_frame, text=_("Cancel"), command=self.cancel, bootstyle="secondary").pack(side=tk.LEFT, padx=DIALOG_BUTTON_PACK_PADX)

    def ok(self, event=None):
        time_str = self.time_var.get().strip()
        station_name = self.station_var.get()

        if not time_str or not station_name:
            Messagebox.show_warning(_("Time and station must be selected."), title=_("Input Missing"), parent=self)
            return
        try:
            # Parse the time to validate it
            dt_obj = datetime.strptime(time_str, "%H:%M")
            # Reformat the time to ensure it has the HH:MM format (with leading zeros)
            formatted_time_str = dt_obj.strftime("%H:%M")
        except ValueError:
            Messagebox.show_error(_("Invalid time format. Please use HH:MM (e.g., 09:30 or 14:15)."), title=_("Format Error"), parent=self)
            return
        
        self.result = {"time": formatted_time_str, "station": station_name} # Use the formatted string
        self.destroy()

    def cancel(self, event=None):
        self.result = None
        self.destroy()

class OnlineStationSearchDialog(tk.Toplevel):
    """Dialog for searching online radio stations via radio-browser.info API."""
    def __init__(self, parent):
        super().__init__(parent)
        self.transient(parent)
        self.title(_("Search Online Stations (radio-browser.info) - {app_name}").format(app_name=APP_NAME))
        self.parent = parent
        self.result_station = None # Will be the selected station dict {'name': ..., 'url': ...}
        self.countries_data = {} # Stores {display_name: country_code} for countries
        self.tags_data = []      # Stores tag names (genres)

        # Variables for Comboboxes and search Entry
        self.country_var = tk.StringVar()
        self.tag_var = tk.StringVar()
        self.search_var = tk.StringVar()


        body = ttkbs.Frame(self, padding=DIALOG_GENERAL_BODY_PADDING)
        self.initial_focus = self.create_widgets(body)
        body.pack(fill=tk.BOTH, expand=True)
        self.create_buttons(body)

        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.geometry(f"+{parent.winfo_rootx()+30}+{parent.winfo_rooty()+30}")
        self.geometry(f"+{parent.winfo_rootx()+ONLINE_SEARCH_DIALOG_OFFSET_X}+{parent.winfo_rooty()+ONLINE_SEARCH_DIALOG_OFFSET_Y}")
        if self.initial_focus:
            self.initial_focus.focus_set()
        
        # Load filter data (countries, tags) and perform an initial empty search
        self._fetch_filter_data_async()
        # Initial search after a short delay (self is Toplevel)
        self.after(ONLINE_SEARCH_DIALOG_INITIAL_DELAY_MS, self.perform_search) 
        self.wait_window(self)

    def create_widgets(self, master):
        filter_frame = ttkbs.Frame(master)
        filter_frame.pack(fill=tk.X, pady=(0,10))

        ttkbs.Label(filter_frame, text=_("Country:")).pack(side=tk.LEFT, padx=(0,5))
        self.country_combo = ttkbs.Combobox(filter_frame, textvariable=self.country_var, 
                                            state="readonly", width=ONLINE_SEARCH_DIALOG_COUNTRY_COMBO_WIDTH)
        self.country_combo.pack(side=tk.LEFT, padx=(0,10))
        self.country_combo.bind("<<ComboboxSelected>>", self.perform_search)

        ttkbs.Label(filter_frame, text=_("Genre:")).pack(side=tk.LEFT, padx=(0,5))
        self.tag_combo = ttkbs.Combobox(filter_frame, textvariable=self.tag_var, 
                                        state="readonly", width=ONLINE_SEARCH_DIALOG_TAG_COMBO_WIDTH)
        self.tag_combo.pack(side=tk.LEFT, padx=(0,10))
        self.tag_combo.bind("<<ComboboxSelected>>", self.perform_search)

        reset_button = ttkbs.Button(filter_frame, text=_("Reset Filters"), command=self.reset_filters, bootstyle="light")
        reset_button.pack(side=tk.LEFT, padx=(5,0))

        search_frame = ttkbs.Frame(master)
        search_frame.pack(fill=tk.X, pady=(0,10))

        ttkbs.Label(search_frame, text=_("Search by Name:")).pack(side=tk.LEFT, padx=(0,5))
        search_entry = ttkbs.Entry(search_frame, textvariable=self.search_var, width=ONLINE_SEARCH_DIALOG_NAME_ENTRY_WIDTH)
        search_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0,5))
        search_entry.bind("<Return>", self.perform_search)
        
        results_frame = ttkbs.Labelframe(master, text=_("Search Results"), padding=5)
        results_frame.pack(fill=tk.BOTH, expand=True)

        self.results_listbox = tk.Listbox(results_frame, 
                                          width=ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_WIDTH, 
                                          height=ONLINE_SEARCH_DIALOG_RESULTS_LISTBOX_HEIGHT, 
                                          exportselection=False)
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=ONLINE_SEARCH_RESULTS_LISTBOX_PACK_PADDING, pady=ONLINE_SEARCH_RESULTS_LISTBOX_PACK_PADDING)
        
        scrollbar = ttkbs.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_listbox.yview) # Scrollbar for the listbox
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_listbox.config(yscrollcommand=scrollbar.set)

        self.results_listbox.bind("<Double-1>", self.add_selected_station) # Double-click to add
        
        self.status_var = tk.StringVar(value=_("Please enter search term or use filters."))
        ttkbs.Label(master, textvariable=self.status_var, anchor="w").pack(fill=tk.X, pady=(5,0))

        self.found_stations_data = [] # Um die vollen Daten der gefundenen Sender zu speichern

        return search_entry

    def create_buttons(self, master):
        button_frame = ttkbs.Frame(master)
        button_frame.pack(fill=tk.X, pady=(10,0))
        ttkbs.Button(button_frame, text=_("Add Selected Station"), command=self.add_selected_station, bootstyle="success").pack(side=tk.LEFT, padx=DIALOG_BUTTON_PACK_PADX)
        ttkbs.Button(button_frame, text=_("Cancel"), command=self.cancel, bootstyle="secondary").pack(side=tk.RIGHT, padx=DIALOG_BUTTON_PACK_PADX)

    def _fetch_filter_data_async(self):
        threading.Thread(target=self._fetch_countries_thread, daemon=True).start()
        threading.Thread(target=self._fetch_tags_thread, daemon=True).start()

    def _fetch_countries_thread(self):
        try:
            if 'requests' not in sys.modules or not requests: return
            response = requests.get(RADIO_BROWSER_COUNTRIES_URL, timeout=API_TIMEOUT)
            response.raise_for_status()
            countries = response.json()
            
            all_countries_label = _("All Countries")
            country_map = {all_countries_label: ""} # Display name to country code
            for country in countries:
                if country.get("name") and country.get("iso_3166_1"):
                    country_map[country["name"]] = country["iso_3166_1"]
            
            actual_country_names = [name for name in country_map.keys() if name != all_countries_label]
            actual_country_names.sort(key=str.lower) 
            sorted_list_for_combo = [all_countries_label] + actual_country_names

            self.parent.after(0, lambda: self._populate_combobox(self.country_combo, self.country_var, sorted_list_for_combo, all_countries_label))
            self.countries_data = country_map
        except Exception as e:
            print(_("Error loading country list: {}").format(e))
            all_countries_label = _("All Countries")
            fallback_countries = [all_countries_label] 
            self.parent.after(0, lambda: self._populate_combobox(self.country_combo, self.country_var, fallback_countries, all_countries_label))
            self.countries_data = {all_countries_label: ""}

    def _fetch_tags_thread(self):
        try:
            if 'requests' not in sys.modules or not requests: return
            response = requests.get(RADIO_BROWSER_TAGS_URL, timeout=API_TIMEOUT)
            response.raise_for_status()
            tags_json = response.json()

            all_genres_label = _("All Genres")
            unique_tags = sorted(list(set(tag_entry["name"] for tag_entry in tags_json if tag_entry.get("name"))), key=str.lower)
            sorted_list_for_combo = [all_genres_label] + unique_tags
            
            self.parent.after(0, lambda: self._populate_combobox(self.tag_combo, self.tag_var, sorted_list_for_combo, all_genres_label))
            self.tags_data = sorted_list_for_combo
        except Exception as e:
            print(_("Error loading genre list: {}").format(e))
            all_genres_label = _("All Genres")
            fallback_tags = [all_genres_label]
            self.parent.after(0, lambda: self._populate_combobox(self.tag_combo, self.tag_var, fallback_tags, all_genres_label))
            self.tags_data = fallback_tags

    def _populate_combobox(self, combobox, combo_var, values, default_value):
        if not self.winfo_exists(): return
        combobox['values'] = values
        if default_value in values:
            combo_var.set(default_value)
        elif values:
            combo_var.set(values[0])
        combobox.config(state="readonly")

    def reset_filters(self):
        self.search_var.set("")
        if _("All Countries") in self.country_combo['values']:
            self.country_var.set(_("All Countries"))
        if _("All Genres") in self.tag_combo['values']:
            self.tag_var.set(_("All Genres"))
        self.perform_search()

    def perform_search(self, event=None):
        name_term = self.search_var.get().strip()
        selected_country_name = self.country_var.get()
        country_code = self.countries_data.get(selected_country_name, "")
        selected_tag = self.tag_var.get()
        tag_term = selected_tag if selected_tag != _("All Genres") else ""

        self.status_var.set(_("Searching for stations..."))
        self.results_listbox.delete(0, tk.END)
        self.found_stations_data = []
        self.update_idletasks()

        threading.Thread(target=self._api_search_thread, args=(name_term, country_code, tag_term), daemon=True).start()

    def _api_search_thread(self, name_term, country_code, tag_term): # Runs in a separate thread
        try:
            if 'requests' not in sys.modules or not requests:
                self.parent.after(0, lambda: Messagebox.show_error(_("The 'requests' module is not loaded. Online search is not possible."), title=_("Module Missing"), parent=self))
                self.parent.after(0, lambda: self.status_var.set(_("Error: 'requests' module missing.")))
                return

            params = {
                "limit": API_STATION_LIMIT,
                "hidebroken": "true",
                "order": "clickcount",
                "reverse": "true"
            }
            if name_term: params["name"] = name_term
            if country_code: params["countrycode"] = country_code
            if tag_term: params["tag"] = tag_term
            
            response = requests.get(RADIO_BROWSER_STATIONS_SEARCH_URL, params=params, timeout=API_TIMEOUT)
            response.raise_for_status()
            stations = response.json()

            self.parent.after(0, lambda: self._populate_results(stations))
        except requests.exceptions.RequestException as e:
            self.parent.after(0, lambda: Messagebox.show_error(_("Error during API request: {}").format(e), title=_("API Error"), parent=self))
            self.parent.after(0, lambda: self.status_var.set(_("Error during API request.")))
        except json.JSONDecodeError: # requests.exceptions.JSONDecodeError in neueren requests Versionen
            self.parent.after(0, lambda: Messagebox.show_error(_("Error processing API response."), title=_("API Error"), parent=self))
            self.parent.after(0, lambda: self.status_var.set(_("Error: Invalid API response.")))

    def _populate_results(self, stations):
        if not self.winfo_exists(): return

        if not stations:
            self.status_var.set(_("No stations found for the current filters."))
            return

        for station in stations: # Iterate through the station data from the API
            name = station.get("name", _("Unknown Station")).strip()
            url = station.get("url_resolved") or station.get("url")
            country = station.get("countrycode", "")
            homepage = station.get("homepage", "")
            tags = station.get("tags","")
            if name and url:
                display_name = f"{name} ({country})" if country else name
                if tags:
                    display_name += f" [{tags.split(',')[0]}]"
                self.results_listbox.insert(tk.END, display_name)
                self.found_stations_data.append({"name": name, "url": url, "country": country, "tags": tags, "homepage": homepage})
        self.status_var.set(_("{} stations found.").format(len(self.found_stations_data)))

    def add_selected_station(self, event=None):
        selected_idx = self.results_listbox.curselection()
        if not selected_idx:
            Messagebox.show_info(_("Please select a station from the results list first."), title=_("No Selection"), parent=self)
            return
        
        self.result_station = self.found_stations_data[selected_idx[0]]
        self.destroy()

    def cancel(self, event=None):
        self.result_station = None
        self.destroy()

class InfoDialog(tk.Toplevel):
    """A general-purpose dialog for displaying informational text with a scrollbar."""
    def __init__(self, parent, title, text_content):
        super().__init__(parent)
        self.transient(parent)
        self.title(title)
        self.parent = parent

        # Make the dialog resizable
        self.resizable(True, True)

        # Main content frame
        main_frame = ttkbs.Frame(self, padding=DIALOG_GENERAL_BODY_PADDING)
        main_frame.pack(fill=tk.BOTH, expand=True)

        can_render_markdown = markdown and HtmlFrame

        if can_render_markdown:
            try:
                # Common Markdown extensions for better formatting
                html_content = markdown.markdown(text_content, extensions=['fenced_code', 'tables', 'nl2br', 'sane_lists'])
                
                html_widget = HtmlFrame(main_frame, horizontal_scrollbar="auto")
                html_widget.pack(fill=tk.BOTH, expand=True, pady=(0, INFO_DIALOG_TEXT_FRAME_PADY_BOTTOM))
                html_widget.set_content(html_content)
            except Exception as e:
                print(f"ERROR: Could not render Markdown to HTML: {e}. Falling back to raw text.")
                self._create_raw_text_widget(main_frame, text_content) # Fallback
        else:
            if not markdown:
                print("DEBUG: Markdown module not available for InfoDialog.")
            if not HtmlFrame:
                print("DEBUG: HtmlFrame module not available for InfoDialog.")
            self._create_raw_text_widget(main_frame, text_content)

        # OK Button
        # The _() function for "OK" should be available from builtins via the main app's gettext setup
        ok_button = ttkbs.Button(main_frame, text=_("OK"), command=self.destroy, bootstyle="primary")
        ok_button.pack(pady=(INFO_DIALOG_OK_BUTTON_PADY_TOP,0))

        self.grab_set() # Make modal
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        # Attempt to center on parent and set a reasonable initial size
        self.update_idletasks() # Ensure dimensions are calculated for centering

        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        x_pos = parent_x + (parent_width // 2) - (INFO_DIALOG_INITIAL_WIDTH // 2)
        y_pos = parent_y + (parent_height // 2) - (INFO_DIALOG_INITIAL_HEIGHT // 2)

        self.geometry(f"{INFO_DIALOG_INITIAL_WIDTH}x{INFO_DIALOG_INITIAL_HEIGHT}+{max(0, x_pos)}+{max(0, y_pos)}")

        self.initial_focus = ok_button # Set focus to OK button
        self.initial_focus.focus_set()
        self.wait_window(self)

    def _create_raw_text_widget(self, master_frame, raw_text_content):
        """Helper to create the tk.Text widget for raw text display."""
        text_widget_frame = ttkbs.Frame(master_frame)
        text_widget_frame.pack(fill=tk.BOTH, expand=True, pady=(0, INFO_DIALOG_TEXT_FRAME_PADY_BOTTOM))

        text_widget = tk.Text(text_widget_frame, wrap=tk.WORD, relief=tk.SUNKEN, borderwidth=1)
        scrollbar = ttkbs.Scrollbar(text_widget_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        text_widget.insert(tk.END, raw_text_content)
        text_widget.config(state=tk.DISABLED) # Make it read-only

        self.grab_set() # Make modal
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        # Attempt to center on parent and set a reasonable initial size
        self.update_idletasks() # Ensure dimensions are calculated for centering
        # Using constants from config.py
        # initial_width = INFO_DIALOG_INITIAL_WIDTH
        # initial_height = INFO_DIALOG_INITIAL_HEIGHT

        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        x_pos = parent_x + (parent_width // 2) - (INFO_DIALOG_INITIAL_WIDTH // 2)
        y_pos = parent_y + (parent_height // 2) - (INFO_DIALOG_INITIAL_HEIGHT // 2)

        self.geometry(f"{INFO_DIALOG_INITIAL_WIDTH}x{INFO_DIALOG_INITIAL_HEIGHT}+{max(0, x_pos)}+{max(0, y_pos)}")


        self.initial_focus = ok_button # Set focus to OK button
        self.initial_focus.focus_set()
        self.wait_window(self)