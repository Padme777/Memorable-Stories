MEMORABLE STORIES - Rocky / Butkus render (renders on your RX 6700 XT)

ONE-TIME SETUP (about 5 minutes)
1. Install Node.js: open PowerShell and run
      winget install OpenJS.NodeJS.LTS
   (or download the LTS installer from nodejs.org). Close and reopen PowerShell after.
2. ffmpeg: you already use it for the toolkit. To check, run:  ffmpeg -version
   If it says "not recognized":  winget install Gyan.FFmpeg   then reopen PowerShell.

RENDER
3. Unzip this folder to  C:\MemorableStories\rocky
4. Double-click RENDER.bat
   - The first run installs three.js (small download). It renders with the Chrome/Edge you already have.
   - It prints "GPU in use: ..." - it should name your AMD Radeon RX 6700 XT.
   - Then it renders 1,844 frames into the "frames" folder and makes rocky_final.mp4.
   - Expected: roughly 5-15 minutes on your GPU.
   - If you close it, double-click RENDER.bat again: it continues where it stopped.

IF IT SAYS "WARNING: software renderer"
   It still works, just slower. Fix: update the AMD driver (AMD Software: Adrenalin),
   restart, and run RENDER.bat again.

AFTER IT'S DONE
   Send me rocky_final.mp4 (or 2-3 screenshots) for QC before posting.
   To re-render after I change something: delete the "frames" folder, then RENDER.bat.
