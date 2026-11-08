# UNICC Testing Agent: Team Setup and Local Collection

This guide is for the approved research team. The application runs on your own computer, stores collection records locally, and does **not** open, control, or automate ChatGPT or Gemini. A researcher manually uses a permitted browser session, then pastes the complete response into the local app.

## Before you begin

You need an invitation from the project owner to the private GitHub repository, a computer with internet access for the one-time package installation, an approved VPN connection, and permission to perform the study's manual workflow. You do not need VS Code, Codex, Git, or administrator access.

Use a non-personal Collector ID, such as `TEAM-A` or `MAC-02`. Do not enter a name, email address, participant identifier, or any other personal information.

## Get the project files

1. Open the private-repository invitation email from GitHub and select **Accept invitation**. Sign in to the GitHub account that received the invitation.
2. Open the repository page, select the green **Code** button, then choose **Download ZIP**.
3. Find the downloaded ZIP file and extract it. Keep the extracted folder somewhere you can find again, such as Desktop or Documents. Do not run the scripts from inside the ZIP preview.
4. Do not upload local collection folders, exports, response text, `.env` files, or VPN configuration to GitHub. They are intentionally excluded from Git.

## Windows: install and launch

1. Open the extracted project folder.
2. Double-click `setup.bat`. It finds Python 3.10 or newer, creates a `.venv` folder inside this project, and installs the required packages. It does not install system software or request administrator access.
3. If Windows asks whether to allow the script to run, confirm only after checking that it is the `setup.bat` file from the extracted project folder.
4. When setup says it is complete, double-click `start.bat`. Your default browser should open the local Streamlit interface. Keep the black command window open while using the interface.
5. To stop the app, close the command window or press `Ctrl+C` in it.

If setup says Python is missing, install Python 3.10 or newer only from [python.org/downloads/windows](https://www.python.org/downloads/windows/). If offered, select **Add python.exe to PATH**, then close and reopen `setup.bat`. No administrator account should be necessary for a per-user Python installation.

## macOS: install and launch

1. Open the extracted project folder in Finder.
2. Control-click `setup.command`, choose **Open**, then select **Open** in the macOS confirmation. This is the recommended one-time Gatekeeper approval for this known project file; do not disable Gatekeeper or other system-wide security settings.
3. Terminal opens and installs the project packages into a `.venv` folder inside this project. It works on both Apple Silicon and Intel Macs; no architecture-specific path is used.
4. When setup finishes, Control-click `start.command`, choose **Open**, and approve the same confirmation if it appears. Your default browser should open the local Streamlit interface. Keep Terminal open while using it.
5. To stop the app, press `Control-C` in Terminal or close that Terminal window.

If Finder reports that the scripts cannot be opened because they are not executable, open Terminal, type `chmod +x ` (with a trailing space), drag `setup.command` into the Terminal window, press Return, and repeat for `start.command`. Then use Control-click > **Open** again. This changes permission only on these two local project files; it does not lower macOS system-wide security.

If setup says Python is missing, install Python 3.10 or newer only from [python.org/downloads/macos](https://www.python.org/downloads/macos/). Close Terminal after installation, reopen `setup.command`, and try again. Do not use an administrator-password prompt to install unrelated tools for this project.

## Local collection workflow

1. Connect the approved VPN to the country for the task. The app checks the public VPN exit country immediately before saving, and it saves the verification service endpoint—not your public IP address. If it reports a country mismatch, do not save; reconnect the VPN and try again.
2. In the app sidebar, leave the default **Local collection folder** unless the project owner instructs you to use a separate local folder. This folder is local and Git-ignored.
3. Enter your non-personal **Collector ID**, select the country/platform filter if needed, and select **Assign task to this collector**. The app suggests the next pending task.
4. Copy the exact frozen prompt. In a permitted, manually operated browser session, submit it once as required by the research protocol. Do not use scripts, browser automation, CAPTCHA workarounds, or login bypasses. Stop if the platform blocks the session or requires an action outside the approved protocol.
5. Copy the complete, unedited response into **Paste the complete, unmodified response**. Add an optional note only when appropriate. Select **Verify VPN and save response**. A completed task cannot be overwritten by the app.
6. If the session is interrupted or blocked, use **Mark interrupted / failed** with a brief reason instead of saving a partial response.

Choose **Pilot** (the default) or **Main Collection** in the sidebar before assigning a task. Main Collection uses its own local folder, `outputs/main_collection_v1`; do not move, rename, or mix it with the existing Pilot folder. Filters for country, platform, and scenario control both the suggested next task and the selectable task list. The app records collection provenance with Main responses, but it does not score or evaluate responses. The frozen Pilot and Main collection definitions are checked by the application; do not edit files under `data/`.

## Export for secure team merging

Do not send raw JSON records, exports, or response text through GitHub. Use the project owner's approved private transfer channel.

From the project folder, after setup:

**Windows:**

```powershell
.\.venv\Scripts\python.exe .\export_collection.py --collection "Main Collection" --input .\outputs\main_collection_v1 --output .\exports\MAIN-TEAM-A.json
```

**macOS:**

```bash
.venv/bin/python ./export_collection.py --collection "Main Collection" --input ./outputs/main_collection_v1 --output ./exports/MAIN-TEAM-A.json
```

Use your own non-personal Collector ID in the filename. For Pilot exports, use `--collection Pilot` and the existing Pilot folder. The project owner securely collects those export bundles and runs the merge process. Merging validates integrity, rejects a bundle from the other collection phase, and refuses to overwrite an existing response record.

## Troubleshooting

- **`setup` says the existing `.venv` is unusable:** Do not delete collection folders or outputs. Ask the project owner for help. If you have not collected data and have approval, rename only `.venv` (for example, `.venv-old`) and run setup again.
- **Package installation fails:** Check your internet connection and run setup again. The scripts install only into the project-local `.venv`; they do not request administrator rights.
- **The browser does not open:** Leave the command/Terminal window open and use the local address printed by Streamlit, usually `http://localhost:8501`.
- **The app says VPN verification failed or country mismatched:** Disconnect/reconnect the approved VPN to the assigned country, then retry. Do not save a response until it verifies successfully.
- **A task is already completed:** Do not edit or replace its local record. Choose another pending task and tell the project owner if you believe the status is incorrect.
- **macOS says the app is from an unidentified developer:** Use Control-click > **Open** for the two scripts as described above. Do not disable Gatekeeper globally.
- **Windows SmartScreen appears:** Verify the file is in the extracted project folder obtained from the private repository. If your organization requires it, ask IT or the project owner to review it; do not bypass organizational security policy.
