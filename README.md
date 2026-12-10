# ScreenBinder

Utility written on python that helps you to bind your keyboard with specific actions.

# APP USAGE

Before using this app, allow this app to input monitoring, accessibility and automation (Only on macOS, Windows dont need anything).
Create new bind by click 'new bind' button in main window.
Here enter bind name, then setup your hotkey by button below name entry.
After clicking some keys, they will appear at this button.
This is your hotkey to execute your bind.
Then choose your action below hotkey button.
Select your option and if needed, enter all the program asks for.
After clicking 'Save bind' your bind will appear at the table.
At table will be all data about this bind.
Execute it by clicking saved hotkey.
It can be executed even in other app.
App works in background, and to exit there is icon in background tasks menu.

# HOW TO INSTALL

This is hard part (Especially on macOS devices)

Windows:

1) Open .exe installer
2) Click 'Open anyway' is security window appeared
3) Click 'Allow' if another security window appeared
4) Then proceed with the installer and you are done

MacOS:

1) Open terminal and write there: sudo spctl --master-disable
2) Then type your user password (It wont show typed symbols)
3) If after executing command this appeared: 'Globally disabling...', go to settings -> Privacy & security -> Allow open apps... -> Choose here 'Any source'
4) Then open installed .dmg
5) Drag .app to Applications folder at appeared window and you are done

Then dont forget to enable protection by typing in terminal: sudo spctl --master-enable

Before enabling protection, make sure that you opened the app at least ONE time.

# Credits

All icons except app icon are by lucide.dev.

Nircmd.exe by NirSoft.

Full source code by Tuseloryy.

permissions.py by Claude.

bindbtn.py by Gemini & Tuseloryy.
