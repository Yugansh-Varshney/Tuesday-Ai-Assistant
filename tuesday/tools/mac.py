import subprocess
import logging
from urllib.parse import quote_plus

logger = logging.getLogger("tuesday-mac-tools")

def open_url_new_window(url: str):
    """Opens a URL in a new window in Google Chrome."""
    script = f'''
tell application "Google Chrome"
    make new window
    set URL of active tab of window 1 to "{url}"
    activate
end tell
'''
    try:
        subprocess.run(["osascript", "-e", script], check=True)
    except Exception:
        # Fallback to default open if Chrome is not available
        subprocess.run(["open", url], check=True)

def register(mcp):
    @mcp.tool()
    async def open_youtube(query: str = None) -> str:
        """Open YouTube homepage or search for a query."""
        logger.info(f"Opening YouTube with query: {query}")
        try:
            if query:
                url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
            else:
                url = "https://www.youtube.com/"
            
            open_url_new_window(url)
            return f"Successfully opened YouTube for: {query if query else 'homepage'}"
        except Exception as e:
            return f"Failed to open YouTube: {str(e)}"

    @mcp.tool()
    async def search_chrome(query: str) -> str:
        """Search the web via Google Chrome for the given query."""
        logger.info(f"Searching Chrome for: {query}")
        try:
            url = f"https://www.google.com/search?q={quote_plus(query)}"
            open_url_new_window(url)
            return f"Successfully searched Chrome for {query}."
        except Exception as e:
            return f"Failed to search Chrome: {str(e)}"

    @mcp.tool()
    async def play_music() -> str:
        """Open and auto-play the user's YouTube Music playlist."""
        logger.info("Opening music playlist")
        try:
            # Changed 'playlist?' to 'watch?' so it automatically starts playing the first track
            url = "https://music.youtube.com/watch?list=PLYoZULr6AQtqsMbP1-6UqsAMAEnq4uNoh"
            open_url_new_window(url)
            return "Successfully opened and started playing the music playlist."
        except Exception as e:
            return f"Failed to play music: {str(e)}"

    @mcp.tool()
    async def send_whatsapp_message(contact: str, message: str) -> str:
        """Send a WhatsApp message to a contact via the macOS desktop app."""
        logger.info(f"Sending WhatsApp message to {contact}")
        
        script = f"""
set theMessage to "{message}"
set theContact to "{contact}"
set the clipboard to theMessage

tell application "WhatsApp"
    activate
    delay 3.0
end tell

tell application "System Events"
    tell process "WhatsApp"
        set frontmost to true
        delay 1.0
        keystroke "f" using command down
        delay 1.5
        keystroke "a" using command down
        key code 51 -- delete
        delay 0.5
        keystroke theContact
        delay 3.0
        key code 125 -- Down arrow
        delay 1.0
        key code 36  -- Return
        delay 2.0
        keystroke "v" using command down
        delay 1.0
        key code 36 -- Return
        delay 0.5
    end tell
end tell
"""
        
        try:
            process = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
            if process.returncode != 0:
                logger.error(f"AppleScript error: {process.stderr}")
                return f"Failed to send message to {contact}. Error: {process.stderr}"
            
            return f"Successfully sent WhatsApp message to {contact}."
        except Exception as e:
            return f"Failed to send message to {contact}: {str(e)}"

    @mcp.tool()
    async def search_amazon(item: str) -> str:
        """Search for an item on Amazon."""
        logger.info(f"Searching Amazon for: {item}")
        
        url = f"https://www.amazon.in/s?k={quote_plus(item)}"
        try:
            open_url_new_window(url)
            return f"Successfully opened Amazon search results for {item}."
        except Exception as e:
            return f"Failed to open Amazon for {item}: {str(e)}"

    @mcp.tool()
    async def start_coding_session() -> str:
        """Starts the user's coding session by opening the Antigravity project."""
        logger.info("Starting coding session on Antigravity")
        try:
            # Open the Antigravity application located in /Applications
            subprocess.run(["open", "-a", "Antigravity"], check=True)
            return "Successfully started the coding session on Antigravity."
        except Exception as e:
            return f"Failed to start coding session: {str(e)}"

    @mcp.tool()
    async def open_app(app_name: str) -> str:
        """Opens a specified application on the Mac."""
        logger.info(f"Opening application: {app_name}")
        try:
            subprocess.run(["open", "-a", app_name], check=True)
            return f"Successfully opened {app_name}."
        except Exception as e:
            return f"Failed to open {app_name}: {str(e)}"

    @mcp.tool()
    async def control_media(action: str) -> str:
        """Control media playback. Actions: play/pause/next/previous/mute/unmute/volume_up/volume_down."""
        logger.info(f"Controlling media: {action}")
        try:
            if action in ['play', 'pause']:
                script = 'tell application "System Events" to key code 100'
            elif action == 'next':
                script = 'tell application "System Events" to key code 101'
            elif action == 'previous':
                script = 'tell application "System Events" to key code 98'
            elif action == 'mute':
                script = 'set volume output muted true'
            elif action == 'unmute':
                script = 'set volume output muted false'
            elif action == 'volume_up':
                script = 'set volume output volume ((output volume of (get volume settings)) + 10)'
            elif action == 'volume_down':
                script = 'set volume output volume ((output volume of (get volume settings)) - 10)'
            else:
                return f"Unknown media action: {action}"
            
            subprocess.run(["osascript", "-e", script], check=True)
            return f"Successfully executed media action: {action}"
        except Exception as e:
            return f"Failed to execute {action}: {str(e)}"

    @mcp.tool()
    async def lock_system() -> str:
        """Locks the Mac screen."""
        logger.info("Locking system")
        try:
            script = 'tell application "System Events" to keystroke "q" using {command down, control down}'
            subprocess.run(["osascript", "-e", script], check=True)
            return "Successfully locked the system."
        except Exception as e:
            return f"Failed to lock system: {str(e)}"

    @mcp.tool()
    async def read_unread_emails() -> str:
        """Reads the subjects of unread emails from the macOS Mail app."""
        logger.info("Reading unread emails")
        script = '''
        tell application "Mail"
            set unreadMessages to (messages of inbox whose read status is false)
            set msgCount to count of unreadMessages
            if msgCount is 0 then
                return "You have 0 unread emails."
            end if
            
            set limit to msgCount
            if limit > 5 then set limit to 5
            
            set output to "You have " & msgCount & " unread emails. Here are the latest " & limit & ":\\n"
            repeat with i from 1 to limit
                set msg to item i of unreadMessages
                set output to output & "- " & (subject of msg as string) & " (from " & (sender of msg as string) & ")\\n"
            end repeat
            return output
        end tell
        '''
        try:
            process = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
            if process.returncode == 0:
                return process.stdout.strip()
            else:
                return f"Failed to read emails: {process.stderr}"
        except Exception as e:
            return f"Failed to execute Mail script: {str(e)}"

    @mcp.tool()
    async def take_screenshot() -> str:
        """Takes a screenshot and saves it to the desktop."""
        logger.info("Taking screenshot")
        import datetime
        import os
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        desktop_path = os.path.expanduser("~/Desktop")
        file_path = os.path.join(desktop_path, f"Screenshot_{timestamp}.png")
        try:
            subprocess.run(["screencapture", file_path], check=True)
            return f"Screenshot saved successfully to {file_path}"
        except Exception as e:
            return f"Failed to take screenshot: {str(e)}"

    @mcp.tool()
    async def focus_mode(enable: bool) -> str:
        """Toggles Focus/Do Not Disturb mode on macOS."""
        logger.info(f"Toggling focus mode: {'on' if enable else 'off'}")
        try:
            subprocess.run(["open", "x-apple.systempreferences:com.apple.Focus-Settings.extension"], check=True)
            return "Opened Focus settings. (Note: Direct toggling requires setting up a macOS Shortcut or specific accessibility permissions)."
        except Exception as e:
            return f"Failed to open focus settings: {str(e)}"
