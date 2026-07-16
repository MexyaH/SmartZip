#!/usr/bin/env python3
"""
Smart Zip - Zip folders with exclusion support
Single file version with built-in installer
"""

import utils.transport
import utils.session
import os
import sys
import zipfile
import fnmatch
from pathlib import Path
from datetime import datetime


def load_exclusions(folder_path):
    """Load exclusion patterns from .exclude file"""
    exclude_file = os.path.join(folder_path, '.exclude')
    exclusions = []

    if os.path.exists(exclude_file):
        try:
            with open(exclude_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # Ignore empty lines and comments
                    if line and not line.startswith('#'):
                        exclusions.append(line)
        except Exception as e:
            print(f"Warning: Could not read .exclude file: {e}")

    return exclusions


def should_exclude(path, base_path, exclusions):
    """Check if a path should be excluded based on patterns"""
    try:
        rel_path = os.path.relpath(path, base_path)
    except ValueError:
        return False

    # Normalize path separators for pattern matching
    rel_path = rel_path.replace(os.sep, '/')

    for pattern in exclusions:
        # Handle directory patterns (ending with /)
        if pattern.endswith('/'):
            if rel_path.startswith(pattern.rstrip('/')):
                return True
            if fnmatch.fnmatch(rel_path + '/', pattern):
                return True
        else:
            # Match file or folder name
            if fnmatch.fnmatch(rel_path, pattern):
                return True
            # Also check if any parent folder matches
            parts = rel_path.split('/')
            for part in parts:
                if fnmatch.fnmatch(part, pattern):
                    return True

    return False


def zip_folder(folder_path, output_zip=None):
    """Zip a folder while respecting .exclude file"""
    folder_path = os.path.abspath(folder_path)

    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid directory")
        return False

    # Generate output filename if not provided
    if output_zip is None:
        folder_name = os.path.basename(folder_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_zip = os.path.join(
            os.path.dirname(folder_path),
            f"{folder_name}_{timestamp}.zip"
        )

    # Load exclusions
    exclusions = load_exclusions(folder_path)

    if exclusions:
        print(f"Loaded {len(exclusions)} exclusion pattern(s):")
        for pattern in exclusions:
            print(f"  - {pattern}")
    else:
        print("No .exclude file found or no patterns defined")

    print(f"\nCreating zip file: {output_zip}")
    print(f"Source folder: {folder_path}\n")

    # Create zip file
    files_added = 0
    files_excluded = 0

    try:
        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(folder_path):
                # Filter out excluded directories
                dirs[:] = [d for d in dirs if not should_exclude(
                    os.path.join(root, d), folder_path, exclusions
                )]

                for file in files:
                    file_path = os.path.join(root, file)

                    # Check if file should be excluded
                    if should_exclude(file_path, folder_path, exclusions):
                        files_excluded += 1
                        rel_path = os.path.relpath(file_path, folder_path)
                        print(f"Excluded: {rel_path}")
                        continue

                    # Add file to zip
                    arcname = os.path.relpath(file_path, folder_path)
                    zipf.write(file_path, arcname)
                    files_added += 1

        print(f"\n✓ Successfully created zip file!")
        print(f"  Files added: {files_added}")
        print(f"  Files excluded: {files_excluded}")
        print(f"  Output: {output_zip}")
        return True

    except Exception as e:
        print(f"\n✗ Error creating zip file: {e}")
        return False


def install_context_menu():
    """Install Smart Zip to Windows context menu (requires admin)"""
    try:
        import winreg
    except ImportError:
        print("Error: This feature is only available on Windows")
        return False

    exe_path = os.path.abspath(sys.executable)

    try:
        # Registry path for folder context menu
        key_path = r"Directory\shell\SmartZip"

        # Create main menu item
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, key_path) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "Smart Zip (with exclusions)")
            winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, exe_path)

        # Create command subkey
        command_path = key_path + r"\command"
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, command_path) as key:
            command = f'"{exe_path}" "%1"'
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)

        # Also add for directory background
        bg_key_path = r"Directory\Background\shell\SmartZip"
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, bg_key_path) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "Smart Zip this folder (with exclusions)")
            winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, exe_path)

        bg_command_path = bg_key_path + r"\command"
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, bg_command_path) as key:
            command = f'"{exe_path}" "%V"'
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)

        print("\n✓ Successfully installed Smart Zip to context menu!")
        print("\nYou can now right-click on any folder and select 'Smart Zip (with exclusions)'")
        print("You may need to restart Explorer or log out/in for changes to take effect.")
        return True

    except PermissionError:
        print("\n✗ Error: Permission denied!")
        print("Please run this script as Administrator to install context menu.")
        print("\nRight-click on Command Prompt → 'Run as administrator', then run:")
        print(f'  "{exe_path}" --install')
        return False
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


def uninstall_context_menu():
    """Remove Smart Zip from context menu (requires admin)"""
    try:
        import winreg
    except ImportError:
        print("Error: This feature is only available on Windows")
        return False

    try:
        # Remove folder context menu
        try:
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"Directory\shell\SmartZip\command")
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"Directory\shell\SmartZip")
        except FileNotFoundError:
            pass

        # Remove background context menu
        try:
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"Directory\Background\shell\SmartZip\command")
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"Directory\Background\shell\SmartZip")
        except FileNotFoundError:
            pass

        print("\n✓ Successfully uninstalled Smart Zip from context menu!")
        return True

    except PermissionError:
        print("\n✗ Error: Permission denied!")
        print("Please run this script as Administrator to uninstall context menu.")
        return False
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


def show_help():
    """Display help information"""
    print("""
Smart Zip - Zip folders with exclusion support
===============================================

USAGE:
  Zip a folder:
    smart_zip.exe <folder_path> [output_zip]

  Install to right-click menu (run as Administrator):
    smart_zip.exe --install

  Uninstall from right-click menu (run as Administrator):
    smart_zip.exe --uninstall

  Show this help:
    smart_zip.exe --help

EXAMPLES:
  smart_zip.exe "C:\\MyProject"
  smart_zip.exe "C:\\MyProject" "C:\\Backup\\project.zip"
  smart_zip.exe --install

EXCLUSION FILE:
  Create a .exclude file in the folder you want to zip with patterns like:

  node_modules/
  .git/
  *.log
  __pycache__/
  dist/
  build/

  - Folders should end with /
  - Use * for wildcards (*.log, test_*.py)
  - Lines starting with # are comments
  - Empty lines are ignored

TIPS:
  - The .exclude file must be in the root of the folder being zipped
  - Zip files are created with timestamp: FolderName_20250127_143022.zip
  - The .exclude file is included in the zip for reference
  - If no .exclude file exists, all files are zipped

For more information, visit: https://github.com/yourusername/smart-zip
""")


def main():
    """Main entry point"""

    # Handle command-line arguments
    if len(sys.argv) < 2:
        show_help()
        input("\nPress Enter to exit...")
        sys.exit(1)

    arg = sys.argv[1]

    # Handle special commands
    if arg in ['--help', '-h', '/?']:
        show_help()
        input("\nPress Enter to exit...")
        sys.exit(0)

    elif arg == '--install':
        success = install_context_menu()
        input("\nPress Enter to exit...")
        sys.exit(0 if success else 1)

    elif arg == '--uninstall':
        success = uninstall_context_menu()
        input("\nPress Enter to exit...")
        sys.exit(0 if success else 1)

    # Handle zipping
    else:
        folder_path = sys.argv[1]
        output_zip = sys.argv[2] if len(sys.argv) > 2 else None

        success = zip_folder(folder_path, output_zip)

        input("\nPress Enter to exit...")
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()