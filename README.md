# Qubit Lesson: Learning the Bloch Sphere in VR

A self-paced lesson on single-qubit states and gates, built in Unity for the Meta Quest 3
and a desktop build. The study compares three versions of the same lesson:

| Condition | Device | What the learner does |
|---|---|---|
| C1 | Desktop (monitor and mouse) | 2D lesson |
| C2 | Quest 3 | Watches the Bloch sphere in VR and predicts the outcome of each gate |
| C3 | Quest 3 | Turns the state on the sphere by hand with the controllers |

Learning is measured with a 17-item QISCIT-based quiz (15 core items and 2 stretch items),
taken as a pretest and a posttest on a laptop.

- Demo video (unlisted YouTube): https://youtu.be/ewGEd-DRAjw
- Paper: `docs/paper/main.tex`
- Ready-to-run builds: https://github.com/elredl/bloch-sphere/releases/tag/final
  - `lesson.apk`: Quest 3, conditions 2 and 3. Install with `adb install -r lesson.apk`.
  - `qubit-lesson-linux-x86_64.tar.gz`: desktop, condition 1. Unpack it and run `./lesson.x86_64`.

  These are version 1.0.0, the builds the participants used, made from commit 030e6ab. The commits after it change no lesson code.

## Repository layout

| Path | Contents |
|---|---|
| `Assets/Study/` | All the study code: `Scripts/` (runtime), `Editor/` (build and scene setup), `Scenes/` (Launch, Lesson, Demo), `Tests/EditMode/` |
| `Packages/`, `ProjectSettings/` | Unity packages and settings (pinned versions) |
| `tools/` | Quiz app, data transfer scripts, analysis scripts |
| `data/` | Anonymized study data (see [Data](#data)) |
| `docs/` | Study spec, build information, experimenter checklist, narration script, paper, final presentation |

## Part 1: The system

### Requirements

- **Unity 6000.6.0f1** (install through Unity Hub), with these modules:
  - Android Build Support (with OpenJDK and Android SDK and NDK) for the Quest build
  - Linux Build Support (Mono) for the desktop build. A Windows build would need Windows Build Support (Mono) instead.
- **Hardware:** a Meta Quest 3 with developer mode on and USB debugging allowed, for C2 and C3. Any PC with a 1920 x 1080 monitor and a mouse, for C1.
- **Packages:** Unity resolves these from `Packages/manifest.json` the first time it opens the project:
  - URP 17.6.0
  - OpenXR 1.18.0 with Meta Quest support, and Meta OpenXR 2.6.1
  - XR Management 4.7.0
  - XR Interaction Toolkit 3.6.0, with starter assets 3.5.1
  - Input System 1.20.0
  - TextMeshPro
- **adb:** Unity's Android module includes it. The scripts in `tools/` find it there if it is not on the PATH.
- **Python 3.8 or later:** for the quiz app and the analysis. Only the standard library is used.

### Build

1. Clone the repository and open the folder in Unity Hub with Unity 6000.6.0f1. The first import takes several minutes.
2. Build from the command line, with the Editor closed:

   ```bash
   UNITY=~/Unity/Hub/Editor/6000.6.0f1/Editor/Unity
   # Quest 3 APK (conditions 2 and 3) -> Builds/Quest/lesson.apk
   $UNITY -batchmode -quit -projectPath . -executeMethod Study.EditorTools.StudyBuild.BatchBuildQuest -logFile -
   # Desktop, Linux x86_64 (condition 1) -> Builds/Desktop/lesson/lesson.x86_64
   $UNITY -batchmode -quit -projectPath . -executeMethod Study.EditorTools.StudyBuild.BatchBuildDesktop -logFile -
   # Optional demo app for visitors (not part of the study) -> Builds/QuestDemo/demo.apk
   $UNITY -batchmode -quit -projectPath . -executeMethod Study.EditorTools.StudyBuild.BatchBuildQuestDemo -logFile -
   ```

   Each build writes `BUILD_STAMP.txt` next to its output, with the version, the commit, the time and the Unity version. More detail is in `docs/BUILD_INFO.md`.
3. Install on the Quest with `adb install -r Builds/Quest/lesson.apk`. The app appears in the Quest library under **Unknown Sources** as "Qubit Lesson".

To try it in the Editor without building, open `Assets/Study/Scenes/Launch.unity` and press Play. The Editor runs the desktop (C1) version.

### Run it (experiment mode)

The app is always in experiment mode. It takes the participant's condition from an allocation file, and the condition is never built into the app. A full session goes like this. The step-by-step protocol is in `docs/EXPERIMENTER_CHECKLIST.md`.

1. **Allocation.** Copy an allocation file to the device. For a test run, use `data/allocation_example.csv`, which has the test codes P90 to P94.
   - Quest: `tools/push_allocation.sh data/allocation_example.csv` (on Windows, `tools\push_allocation.ps1`).
   - Desktop: copy the file into the data folder as `allocation.csv`. The launch screen shows the folder; on Linux it is `~/.config/unity3d/Qupacabras/Qubit Lesson/`.
   - Check that the launch screen footer says `allocation.csv: N codes`.
2. **Pretest.** Run `python3 tools/quiz.py` on the laptop. It opens in the browser. Enter the code and pick Pretest.
3. **Lesson.**
   - Start the app and pick the code. The Quest lists only C2 and C3 codes, and the desktop lists only C1. Press CONFIRM.
   - On the Quest, the participant holds **A** for one second while looking straight ahead, which calibrates the eye height. Then they pull the trigger to begin.
   - The lesson is self-paced: one practice round, then 22 steps, each ended with Next.
4. **Posttest.** Run `python3 tools/quiz.py` again and pick Posttest.
5. **Data.** Run `tools/pull_data.sh`. It copies the session files off the Quest into `study_data/<timestamp>/`, checks them, and merges the quiz rows into each participant's session file (`tools/merge_quiz.py`).

Every event is logged to one CSV per participant: `<code>_C<condition>_<yyyyMMdd-HHmm>.csv`. It records the participant code, condition and stratum, the app version and the event fields. It holds no names.

Developer flags for the desktop build, never used in a session: `-dev-windowed` and `-dev-mute`.

### Tests

The EditMode tests are in `Assets/Study/Tests/EditMode/`. Run them from Window > General > Test Runner, or:

```bash
$UNITY -batchmode -projectPath . -runTests -testPlatform EditMode -testResults results.xml
```

### Known problems

- The Android build logs one `NullReferenceException` from the OpenXR package's own project validation (`MetaQuestFeature.cs:539`). It comes from the package, and the build still succeeds.
- The narration audio is a placeholder. The lesson shows the narration as on-screen text instead.
- Hand tracking is off: the Quest build needs the controllers.
- Uninstalling the Quest app deletes its data folder, including `session_index.csv`. Pull the data before you uninstall.
- The display must run at 90 Hz on the Quest and 60 Hz on the desktop. The launch screen shows the rate in red if it is wrong. Restarting the app usually fixes it.
- Sometimes the Editor hangs on "Compiling scripts". This is a stuck `VBCSCompiler` process: end it and Unity recovers.

## Part 2: The statistics

### Requirements

Python 3.8 or later. Only the standard library is used, so there is nothing to install.

### Reproduce the numbers in the paper

```bash
python3 tools/describe_all12.py data/all12.csv
```

This prints everything the Results section of `docs/paper/main.tex` reports:

- the per-participant table: core pretest and posttest scores, gain, lesson minutes, median seconds per text box, and correct predictions out of 4
- mean (SD) pretest score, posttest score and gain, for all 12 participants, by condition (C1, C2, C3) and by stratum (math-literate, novice)
- the median and range of gains, and how many participants improved
- the lesson time, the prediction accuracy and the quiz times

The analysis is descriptive. With n = 4 per condition, the paper reports no significance tests.

The slope figure (Figure `fig:slopes`) is drawn by pgfplots inside `main.tex`. Its points are the `pre` and `post` columns of `data/all12.csv`. To make the figure and the tables, compile the paper with `pdflatex main.tex` in `docs/paper/`, or open it in the group's Overleaf project.

### How `data/all12.csv` was made

`tools/combine_all12.py` rebuilds the table from the raw logs:

```bash
python3 tools/combine_all12.py data/QubitLesson_Pilot_Data_20261118.zip data/raw all12_rebuilt.csv
```

It rescores every quiz from the raw answer events, keeping the last non-empty answer per item. It asserts that each score matches the quiz app's own score, computes the lesson measures from the session events, and then prints the same summary. Its output is identical to `data/all12.csv`. `tools/analyze_pilot.py` is the earlier analysis of the first pilot export only.

### Data

`data/` holds anonymized data. Participants are known only by codes (P01 to P14), and the files contain no names, emails or other identifying information.

| File | Contents |
|---|---|
| `data/all12.csv` | One row per participant (n = 12): condition, stratum, core and total quiz scores, gain, lesson minutes, median box time, predictions correct, quiz minutes, headset removals, batch |
| `data/raw/P*_C*.csv` | Raw session event logs (P04, P05, P07, P08, P09, P10, P13) |
| `data/raw/quiz/` | Raw pretest and posttest logs for the five later participants (P04, P05, P08, P09, P10) |
| `data/QubitLesson_Pilot_Data_20261118.zip` | The pilot export, as exported: raw session and quiz logs, a summary and a README for the first seven participants (P01, P02, P03, P07, P11, P13, P14) |
| `data/allocation_example.csv` | Test codes for trying the app; not study data |

All the raw data is here, so the full analysis runs from the repository: `combine_all12.py` rebuilds `data/all12.csv` byte for byte from the raw logs. Test sessions (P98, P99) are left out.

`data/all12.csv` columns:
- `pre`, `post`, `gain`: core items, out of 15
- `pre_tot`, `post_tot`: all 17 items
- `lesson`: lesson minutes
- `box`: median seconds per text box
- `pred`: correct predictions, out of 4
- `premin`, `postmin`: quiz minutes
- `rem`: headset removals
- `batch`: `pilot` or `new`

## Use of AI in the code

We used **Claude Code**, Anthropic's coding assistant, running Claude Opus 5.5, during development. Commits it helped with carry a `Co-Authored-By: Claude` line. It helped with:

- **Unity code** (`Assets/Study/Scripts/`): the session flow and logging, the lesson step sequencing, the guided and hands-on gate turns, the Bloch sphere state math (`Study.Quantum`), and debugging of the XR interaction and display rate.
- **Editor tooling** (`Assets/Study/Editor/`): the scene builders, and the build scripts with their batch-mode entry points.
- **Tools** (`tools/`): the browser quiz app, the data pull, allocation and quiz-merge scripts, and the narration script generator.
- **Analysis** (`tools/analyze_pilot.py`, `tools/combine_all12.py`, `tools/describe_all12.py`): quiz rescoring and the descriptive statistics.
- **Documentation:** the build notes, the experimenter checklist, and this README.

We designed the study, the lesson content and the conditions ourselves. We reviewed, tested and ran every part of the code on the headset and the desktop.
