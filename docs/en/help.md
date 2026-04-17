# Quick Guide {app_name}

## Main Window Panes:
The application is divided into sections for managing stations, the schedule, and controlling playback.

## Radio Stations:
- Add: Opens a dialog to enter a new station's name, stream URL, and an optional homepage URL. You can also use the 'File > Search Online Stations...' menu option to find stations.
- Edit: Allows you to modify the name, stream URL, and homepage URL of the selected station.
- Delete: Removes the selected station from your list. This will also remove any schedule entries associated with this station.
- Right-Click Station: Right-clicking on a station in the list opens a context menu to copy its stream or homepage URL, or to open its homepage in a web browser.

## Schedule:
- Add: Opens a dialog to create a new schedule entry. You need to set a start time (in HH:MM format, e.g., 08:30 or 17:00) and select an existing station from your list. The radio will automatically switch to this station at the specified time if scheduled playback is active.
- Edit: Allows you to change the time or the assigned station for the selected schedule entry.
- Delete: Removes the selected entry from the schedule.

## Controls:
- Start/Resume Schedule: Activates the automated schedule. The application will play the station designated for the current time and automatically switch stations according to your schedule. If playback was stopped, this button resumes it.
- Play Selected Station Manually: Immediately plays the station currently highlighted in the 'Radio Stations' list, regardless of the schedule. If scheduled playback was active, it might resume its course at the next scheduled time slot or if 'Start/Resume Schedule' is pressed again.
- Stop Radio: Stops any current audio playback and deactivates the automatic schedule. The schedule will not switch stations until 'Start/Resume Schedule' is pressed again.
- Volume: Adjusts the playback volume using the slider.

## Recently Played:
- This section displays a list of the most recent song titles detected from the playing stream, if the station provides this information. The list updates automatically.

## Menu Bar:
- File > Search Online Stations...: Opens a dialog to search for radio stations on radio-browser.info. You can search by name, country, or genre and add selected stations directly to your list.
- File > Exit: Closes the application.
- View > Theme: Allows you to change the visual appearance (theme) of the application. The selected theme is saved for future sessions.
- View > Language: Allows you to change the application's display language. A restart of the application is required for the change to take full effect. The selected language is saved.
- Help > Instructions: Shows this help information.
- Help > About {app_name}: Displays information about the application, including its version and license.

## Configuration:
All your stations, schedule entries, selected theme, and language preference are automatically saved in the '{config_file_name}' file, located in the program's directory. This file is loaded each time you start the application.