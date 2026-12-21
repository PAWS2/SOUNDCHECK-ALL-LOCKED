SOUND CHECK - WHAT IS WHAT
==========================
Mac app (talks to the mixer, shows the page on the Mac, also on iPhone/iPad over Wi-Fi)
   Built by the GitHub workflow "Build Mac app". Download it from Actions > the run > Artifacts.
   Start it, type the mixer IP (or  mic  for microphone only, or press Return for the demo).
Phone web app (iPhone, iPad, Android: listens with the phone's own microphone, no mixer)
   Built by the workflow "Publish demo website and phone app". Address: https://YOURNAME.github.io/REPONAME/
   The demo (fake mixer) is at the same address plus /demo/
Xcode app (optional, talks to the mixer from the phone itself)  folder: ios

UPDATING AN EXISTING REPO: upload every file from SoundCheck-repo.zip again (Add file > Upload files), it overwrites the old
ones. Then edit the three files in .github/workflows if they changed (see GITHUB-STEPS.txt). Then run both workflows.
Always upload ALL files together: the files only work as a matching set.


WHAT IS NEW: SOUND LEVEL, CALIBRATION AND A SMOOTHER DISPLAY
-------------------------------------------------------------
1. SOUND LEVEL panel: level now, average since restart, last 15 minutes (LAeq), loudest and peak.
2. WEIGHTING menu above the graph: Z (flat), A or C. It changes the graph, the bars and the numbers.
3. TO READ REAL dB SPL: open "Calibrate and level settings", put a sound level calibrator on the microphone,
   type its level (usually 94), press Calibrate. Without it the numbers are dB FS (digital level).
4. LEVEL LIMIT: type a limit (for example 100). A warning appears in "Problems found" if the 15-minute average goes over.
5. MICROPHONE FILE: you can load the calibration file that comes with a measurement microphone (.txt).
6. AVERAGING and LIVE RESPONSE can be changed. The graph updates about 12 times a second.
7. The 1/3-octave bars are now measured with a longer analysis below 400 Hz, so the low bands are properly measured.
8. validate.py and VALIDATION.md show the self-check of the maths (81 checks). It is a numerical check, not a test with a real microphone.

IMPORTANT: upload ALL the files from SoundCheck-repo.zip again. The program files are a matching set
(soundcheck.py, stagehand_mixer.py, phone_engine.js, demo_sim.js). Updating only some of them breaks the app.


NEW IN THIS VERSION: PROBLEMS, BAND MODE, MONITORS, SNAPSHOTS, REPORTS, AUTO-CONNECT
-----------------------------------------------------------------------------------
PROBLEMS panel + automatic alerts: rumble, boom, mud, feedback, sibilance, hum, hiss, clipping, crackle, quiet or dead signal.
   Every problem says what to do on the mixer (for example "cut 140 Hz by 3 to 4 dB, Q 1.5, using EQ band 3 on Lead Vox").
   A red alert bar appears when a new problem starts. Tick "Alert sound" for a beep. Choose the right source type
   (Lead vocal, Kick...) because boom, mud and sibilance are judged against that source.
BAND MODE button above the graph: coloured regions (Sub, Bass, Warmth, Mud, Midrange, Presence, Brilliance, Air) and, for the
   chosen source, lanes such as "kick thump 40-100 Hz" or "vocal sibilance 5k-9k". Hover to read the region.
LISTEN TO JUST ONE BAND: press the microphone button first, pick a band, tap Listen twice (headphones only).
   In 1/3 octave bars mode you can tap a bar to choose the band.
MONITOR FEEDBACK ASSISTANT: pick the monitor mix, press Start, raise that mix slowly. The frequencies that ring first are
   listed in order with a suggested notch. "Apply" makes the cut on that mix (needs the Mac app, the mixer and Allow changes).
SNAPSHOTS: take a snapshot, change something, press Compare with now. The graph shows the old sound as a dashed grey line,
   and you get the change per band, the overall level change and any EQ changes.
REPORT: Save report (.html) makes a one-file report (printable to PDF) with levels, the graph, problems, notches, EQ and the
   snapshot comparison. Save numbers (.csv) saves the 1/3-octave levels.
FIND MY MIXER: in the Mac app type  find  instead of an IP address. If the mixer disappears (Wi-Fi drop, power cut, new IP)
   the app keeps asking, searches the network, and reconnects and re-reads everything by itself.

LEVEL METER L/R: a stereo meter with RMS bar and held peak, and a CLIP lamp (tap the meter to reset). The left side is the Input number chosen at the top, the right side is the next input. A stereo USB interface or a stereo microphone gives both sides; a phone or laptop microphone gives one.

LED level meters and full check
-------------------------------
The Levels section now shows every input and the main L / R as segmented LED meters (green, amber, red, with the held peak and a clip lamp).
Every button, slider and live display was tested again. Fixed: the "Alert sound" switch was hidden in microphone-only mode, copying a list could raise an error, and saving a sound was slow in demo mode.

New look
--------
Three zones: channel list on the left, graph and level readout in the middle, problems and tools on the right, with the level meters fixed along the bottom (Hide / show). On a phone there are four tabs at the bottom: Live, Fix, Levels, Saved.
The top bar is one row. Audio device and Input number are under "Input". Smoothing, Show, Weighting and Range are under "Display". Allow changes shows a lock and a CHANGES ON badge when it is on.
Problems are cards with the frequency, what to do, and an Apply cut button for feedback (needs Allow changes). Fix all feedback applies up to 4 cuts.
The half-circle button at the top right cycles dark, light and night (red) themes.

Sharing with an iPad or iPhone, and the new layout
--------------------------------------------------
Click Share at the top of Sound Check (on the Mac) and switch on "Show on an iPad or iPhone". It shows the Mac's addresses and a short code. On the iPad open one of the addresses in Safari and type the code. The Mac and the iPad must be on the same router (not a Guest Wi-Fi). If macOS asks to allow incoming connections, click Allow. Adding /hello to the address tests the connection.
The iPad cannot use its own microphone on those addresses (Safari only allows that on https pages). For the iPad or iPhone microphone use the phone app (the GitHub Pages link).
Listen now shows "Stop listening" while it is on and stops it when pressed.
Layout: channels on the left, graph and readout in the middle, Problems / Tune / Feedback / More tabs on the right, levels along the bottom. On a phone or iPad held upright there are six tabs along the bottom.

Bigger graph
------------
The graph now takes most of the screen. The level meters moved to the Levels tab on the right (and the Levels tab on a phone), and the Getting started box is in the Problems tab. The expand button next to Display makes the graph full size (Esc or Back returns).


WHAT IS NEW: TOOLS FOR A WORKING ENGINEER
-----------------------------------------
Waterfall (press 4, or the Waterfall button above the graph)
  Frequency runs across, time runs downwards, newest at the top. Feedback shows as a bright line that
  grows from the top. Hum shows as steady lines. Move the pointer over it to read the frequency, the level
  and how many seconds ago. Display > Waterfall time chooses 30 seconds, 1 minute or 2 minutes.

Show tab (on the right, or at the bottom on a phone)
  Line check    Steps through every channel. Someone speaks or plays into each mic and you watch the bar.
                Enter = OK, X = fault, S = skip, Backspace = back. Tick "Move on by itself" and it marks OK
                when it hears a signal. Notes are kept per channel. Results can be saved as a .csv and go into
                the report. It only reads from the mixer.
  Venue presets Saves calibration, level limit, weighting, display settings and source types for a room.
                Load them next time in one tap. Export and Import move them between computers.
  Changes       A list of every change this app sent to the mixer in the session. "Undo all changes" puts
                everything back (it needs Allow changes, and asks you to tap twice).
  Report        Now has venue, engineer and your logo. "Print or save as PDF" opens the print window; choose
                Save as PDF. It includes loudness, the sound level log, the line check, problems and changes.

Levels tab
  Loudness      Momentary, short-term and integrated LUFS (ITU-R BS.1770 / EBU R128), true peak in dBTP, and
                a phase correlation meter for the left and right inputs.
  Sound level log  A chart of the A-weighted level every 5 seconds, with your limit as a red line, the time
                spent over the limit, and the average over the whole log. Tick "Beep when over" for an alarm.
                A red banner appears at the top whenever the 15-minute average is over the limit.
                The log is kept if you reload the page. Save it as a .csv.
  Meters        Display > Meters chooses how the bars move: as the mixer sends them, PPM (fast up, slow
                down) or VU (slow and smooth).

Look and feel
  Stage mode    The Stage button (or G). Big readouts, only Problems and Levels on the right, nothing else.
                Esc leaves it.
  Large controls  Display > Controls > Large makes every button and menu bigger for dark stages and fingers.
  Keyboard      Press H or ? for the list. Space freezes, 1 2 3 4 change the graph, P peak hold, F full graph,
                G stage mode, T theme, , and . move between the right-hand panels, C check, R restart.

Tested here with simulated audio and signals: the loudness figures agree with an independent reference
within 0.15 LU (see VALIDATION.md). Not tested on a real mixer, microphone, iPad or iPhone.
