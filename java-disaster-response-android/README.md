# Field Response Reports — Android (Java)

A native Java Android application for recording field incidents and resource needs when connectivity is unreliable.

## Features
- Create reports by category: infrastructure, water, food, shelter, safety, or other
- Record priority, location description, and incident details
- Store reports locally using Room persistence
- View saved reports with timestamps and local-only sync state
- Database work is performed on a background executor

## Stack
Java 17, Android Studio, Android SDK 35, Room, SQLite.

## Open and run
Open this folder in Android Studio, sync Gradle, and run the `app` configuration on an emulator or Android device.

## Scope and safety
This starter stores reports offline. It does not transmit data, locate users, dispatch emergency services, or provide medical/evacuation advice. It has no synchronization service yet. Do not enter sensitive personal or health information into a demo build. This app is not an emergency service.

## Author
Elias Abdu — https://github.com/elias-lgtm
