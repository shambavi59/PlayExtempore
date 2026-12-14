# PlayExtempore Android App (Kotlin + Jetpack Compose)

Open or initialize an Android Studio project here (`com.playextempore.app`, Min SDK 26+, Target SDK 35).

## Recommended Libraries
- **UI:** Jetpack Compose + Material 3 + `Canvas` / `Animatable` (Wheel, Dice, Card flip)
- **Charts:** **Vico** (`com.patrykandpatrick.vico:compose-m3`) for progress & trend graphs
- **Networking:** Retrofit 2 + OkHttp 4 (60s read/write timeout for audio analysis) + Kotlinx Serialization / Moshi
- **DI:** Hilt (`dagger.hilt.android`)
- **Audio:** `android.media.AudioRecord` configured to **16,000 Hz, Mono, PCM 16-bit**, written with a 44-byte RIFF/WAV header
- **Local Storage:** Jetpack DataStore (JWT token, user settings) + Room (optional offline cache)

## Package Layout
- `ui/screens/home/` — Dashboard, streak summary, challenge launcher
- `ui/screens/game/` — Spin the Wheel, Roll the Dice, Mystery Card picker
- `ui/screens/recording/` — Countdown timer, live waveform visualizer, WAV recorder
- `ui/screens/results/` — Score breakdown, transcript diff, better vocabulary cards
- `ui/screens/progress/` — Vico line/bar charts tracking score dimensions over time
- `data/remote/` — Retrofit API interfaces and DTOs
- `data/repository/` — Auth, Topics, Sessions, and Progress repositories
