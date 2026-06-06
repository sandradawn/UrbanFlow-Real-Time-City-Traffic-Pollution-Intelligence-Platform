import os
import zipfile

# Define the folder to zip and the destination zip file
folder = r'C:\\Users\\user\\Desktop\\UrbanFlow'
zip_path = r'C:\\Users\\user\\Desktop\\UrbanFlow.zip'

# Ensure the folder exists
if not os.path.isdir(folder):
    raise FileNotFoundError(f"Folder not found: {folder}")

# Create the zip archive
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(folder):
        for file in files:
            file_path = os.path.join(root, file)
            # Archive name should be relative to the folder being zipped
            arcname = os.path.relpath(file_path, folder)
            zipf.write(file_path, arcname)
print(f"ZIP created at {zip_path}")
