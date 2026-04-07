import os
import webbrowser

GARMIN_IMPORT_URL = "https://connect.garmin.com/modern/import-data"


def open_for_upload(tcx_path: str):
    abs_path = os.path.abspath(tcx_path)
    print(f"\nTCX file saved to:\n  {abs_path}\n")
    print("Opening Garmin Connect import page in your browser...")
    webbrowser.open(GARMIN_IMPORT_URL)
    print("\nDrag and drop the file above onto the Garmin Connect import page, or click 'Import Data' and select it.")
