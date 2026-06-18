# SDRdocuwhisper — Android

Native **Kotlin + Jetpack Compose** app that brings SDRdocuwhisper's trunk
tracking to a phone: two RTL-SDR dongles on a powered USB-OTG hub, on-device
decode, and a Compose dashboard. See [../docs/ANDROID.md](../docs/ANDROID.md) for
the full architecture.

## Status

Scaffold. The Gradle project, manifest (USB host + foreground service), and the
layer interfaces (`radio` / `decode` / `trunk` / `ui`) are in place as compiling
stubs. The driver wiring, decode pipeline, and trunk-follow loop are the next
implementation steps (marked with `TODO` in the source).

## Build

Requires Android Studio (or the Android SDK + JDK 17). From this directory:

```bash
./gradlew assembleDebug
```

> The Gradle wrapper JAR is not committed. Generate it once with a local Gradle
> (`gradle wrapper --gradle-version 8.11.1`) or let Android Studio do it on first
> open. The `gradle/wrapper/gradle-wrapper.properties` is already configured.

## Layout

```
app/src/main/java/com/sdrdocuwhisper/
  MainActivity.kt          # Compose host
  SdrService.kt            # foreground service (radio + decode host)
  radio/                   # USB-OTG dongle management + roles
  decode/                  # DecodeEngine interface
  trunk/                   # TrunkController + TrunkEvent vocabulary
  ui/                      # Compose dashboard + ViewModel
```

## Hardware reminder

Two dongles need a **powered** OTG hub — a phone port can't supply both. Give each
dongle a unique serial (`rtl_eeprom`) so roles bind deterministically.
