# Ethiopian Calendar — Android

An Android Studio application for browsing the Ethiopian (Amete Mihret) calendar, viewing today's date, navigating the 13 months, and selecting dates to see their Gregorian equivalents.

## Features

- Ethiopian date for the device's current local date
- 13-month calendar with Amharic and English month names
- Month navigation across Ethiopian years
- Gregorian equivalent for each selected date
- Ethiopian leap-year and Pagume 5/6-day handling
- Offline date conversion; no account or network connection required

## Technology

- Kotlin
- Android Studio
- Jetpack Compose and Material 3
- Java Time API
- JUnit 4 unit tests

## Open in Android Studio

1. Clone or download this repository.
2. In Android Studio, choose **Open** and select the `ethiopian-calendar-android` directory.
3. Allow Gradle to sync.
4. Run the `app` configuration on an Android emulator or device.

The project uses Android Gradle Plugin 8.13.2, Kotlin 2.4.21, Compose BOM 2026.11.01, compile SDK 36, and Java 17. Use an Android Studio version compatible with these toolchain requirements.

## Run date-conversion tests

```bash
./gradlew test
```

On Windows:

```powershell
.\gradlew.bat test
```

If wrapper scripts are not present in this source snapshot, open the project in Android Studio and create/sync a Gradle wrapper with the compatible Gradle installation.

## Calendar conversion

Conversions use Julian Day Number arithmetic with the Ethiopian calendar epoch and four-year leap cycle. Ethiopian years whose remainder is 3 when divided by 4 have six Pagume days; other years have five.

## Scope

This is an offline civil-calendar viewer and date converter. It does not currently include Ethiopian Orthodox movable feast calculations, public-holiday feeds, reminders, or Geez numeral input.

## Author

Elias Abdu — https://github.com/elias-lgtm
