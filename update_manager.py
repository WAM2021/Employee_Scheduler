"""Application version checks and update helpers."""
import requests
import threading
from tkinter import messagebox

APP_VERSION = "1.1.0"  # Current application version
GITHUB_REPO = "WAM2021/Employee_Scheduler"  # Your actual GitHub repo
UPDATE_CHECK_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

def version_compare(version1, version2):
    """Compare two version strings. Returns 1 if version1 > version2, -1 if version1 < version2, 0 if equal."""
    def version_tuple(v):
        return tuple(map(int, (v.split("."))))

    v1_tuple = version_tuple(version1)
    v2_tuple = version_tuple(version2)

    if v1_tuple > v2_tuple:
        return 1
    elif v1_tuple < v2_tuple:
        return -1
    else:
        return 0

def check_for_updates(callback=None):
    """Check GitHub for latest release version. Runs in background thread."""
    def _check():
        try:
            response = requests.get(UPDATE_CHECK_URL, timeout=10)
            if response.status_code == 200:
                release_data = response.json()
                latest_version = release_data.get('tag_name', '').lstrip('v')
                download_url = None

                # Look for .exe file in assets
                for asset in release_data.get('assets', []):
                    if asset['name'].endswith('.exe'):
                        download_url = asset['browser_download_url']
                        break

                if callback:
                    callback(latest_version, download_url, release_data.get('body', ''))
            else:
                if callback:
                    callback(None, None, f"Failed to check for updates: HTTP {response.status_code}")
        except Exception as e:
            if callback:
                callback(None, None, f"Error checking for updates: {str(e)}")

    thread = threading.Thread(target=_check, daemon=True)
    thread.start()

def apply_update(update_file_path=None):
    """Direct user to GitHub releases page for manual update."""
    try:
        # Direct browser link to releases
        import webbrowser
        webbrowser.open(f"https://github.com/{GITHUB_REPO}/releases/latest")
        messagebox.showinfo(
            "Update Available",
            f"A new version is available!\n\n"
            f"Please download the latest version from the webpage that just opened.\n"
            f"Then replace your current Employee_Scheduler.exe file with the new one."
        )
        return True

    except Exception:
        # Handle any browser opening failures
        messagebox.showinfo(
            "Update Available",
            f"A new version is available!\n\n"
            f"Please visit: https://github.com/{GITHUB_REPO}/releases/latest\n"
            f"Download the latest .exe file and replace your current one."
        )
        return True
