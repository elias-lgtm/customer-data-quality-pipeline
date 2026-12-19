# Habit & Goal Tracker — Android

A native Android habit tracker built with Kotlin and Jetpack Compose. It stores a simple personal habit list on the device.

## Features
- Add and remove habits or personal goals
- Mark each habit complete or incomplete for the current checklist
- View a completion count
- Persist the list locally with Android SharedPreferences
- Works offline and requires no account

## Technology
Kotlin, Android Studio, Jetpack Compose, Material 3, SharedPreferences.

## Open and run
1. Open this folder in Android Studio.
2. Allow Gradle sync using a compatible JDK 17 and Android SDK 36 setup.
3. Run the app on an emulator or Android device.

## Scope
This starter tracks a simple current checklist. It does not yet maintain historical daily completion logs, reminders, widgets, cloud sync, or analytics. SharedPreferences is used to keep the starter dependency-light; a production version could move to Room and WorkManager.

## Author
Elias Abdu — https://github.com/elias-lgtm
