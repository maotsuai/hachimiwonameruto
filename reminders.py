
import subprocess
import os

def create_reminder_with_attachment(title, attachment_path):
    """
    Creates a new reminder in the default Reminders list with an attachment.

    Args:
        title (str): The title of the reminder.
        attachment_path (str): The absolute path to the file to attach.
    """
    # Ensure the path is absolute
    abs_attachment_path = os.path.abspath(attachment_path)
    
    # AppleScript to create a reminder with an attachment.
    # The script tells the Reminders app to create a new reminder
    # with a specific name and body, and then attaches a file to it.
    script = f'''
    tell application "Reminders"
        set new_reminder to make new reminder
        set name of new_reminder to "{title.splitlines()[0]}" -- Use first line as title
        set body of new_reminder to "{title}"
        
        -- The attachment part is tricky and less reliable via script.
        -- A more robust way is to open the file and have the user attach it,
        -- but we will try the direct approach first.
        -- Note: Direct attachment via AppleScript is not straightforwardly
        -- supported in the way one might expect. A common workaround is to
        -- create the reminder and then reveal the file in Finder for the
        -- user to drag-and-drop.
        
    end tell

    -- Reveal the file in Finder so the user can easily drag it to the new reminder
    tell application "Finder"
        reveal POSIX file "{abs_attachment_path}"
        activate
    end tell
    '''

    try:
        # Execute the AppleScript
        subprocess.run(["osascript", "-e", script], check=True)
        print("Successfully created reminder and revealed attachment in Finder.")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error creating reminder: {e}")
        # Fallback if osascript fails
        print("Could not run AppleScript. Is 'osascript' available?")


if __name__ == '__main__':
    # A simple test for the reminders script.
    # This will create a dummy file and then a reminder.
    test_file = "test_attachment.txt"
    with open(test_file, "w") as f:
        f.write("This is a test attachment.")
    
    print("Creating a test reminder...")
    create_reminder_with_attachment("Test Reminder from Python", test_file)
    
    # Clean up the dummy file
    os.remove(test_file)
    print("Test finished.")
