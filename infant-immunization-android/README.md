# Infant Immunization Records — Android

An Android Studio application for caregivers to maintain an infant's immunization history and appointment notes. Uses Firebase Authentication and Cloud Firestore.

## Features

- Caregiver email/password registration and sign-in
- Create and view child profiles
- Store immunization history per child
- Record vaccine name, dose label, administration date, and facility
- Optionally store the next appointment date with a vaccination record
- View administrator-published vaccine schedule templates
- Real-time Firestore listeners for child and record updates
- Owner-scoped Firestore security rules
- Batched writes for a vaccination record and its optional appointment

## Technology

- Kotlin
- Android Studio
- Jetpack Compose and Material 3
- Firebase Authentication
- Cloud Firestore
- Firebase Android BoM 35.2.0

## Firebase setup required

This repository intentionally does **not** include `google-services.json`. It is specific to your Firebase project and Android package registration.

1. Create or select a project in the Firebase console.
2. Add an Android app with package name `com.eliasabdu.infantimmunization`.
3. Download `google-services.json` and place it in `app/google-services.json`.
4. In Firebase Authentication, enable the Email/Password provider.
5. Create a Cloud Firestore database.
6. Publish the rules from `firestore.rules`.
7. Sync the Android project in Android Studio.

The app reads active schedule templates from `vaccineScheduleTemplates`. Only an authorized administrator with the Firebase custom claim `admin: true` can create or modify these documents. A template can contain `vaccineName`, `doseLabel`, `recommendedAgeDays`, `note`, and `active`.

## Firestore data layout

```text
users/{uid}/
  children/{childId}
    immunizations/{recordId}
    appointments/{appointmentId}

vaccineScheduleTemplates/{templateId}
```

Child profiles and their nested records are scoped to the authenticated caregiver's UID. Schedule templates are readable by authenticated users and writable only by administrators.

## Open in Android Studio

1. Clone or download this repository.
2. Add your own `app/google-services.json` as described above.
3. Open the `infant-immunization-android` directory in Android Studio.
4. Allow Gradle sync and run the app on a device or emulator.

The project uses Android Gradle Plugin 8.13.2, Kotlin 2.4.21, Compose BOM 2026.11.01, Firebase BoM 35.2.0, compile SDK 36, and Java 17.

## Important health and privacy notice

This is a **record-keeping and appointment-note prototype**, not a clinical decision-support system. It does not prescribe vaccines, determine whether a child is due for a dose, or replace a vaccination card or licensed health professional.

No national or regional vaccine schedule is embedded. Schedule templates must be reviewed and published by an authorized health administrator against the current applicable health-authority guidance. Caregivers should confirm vaccine timing and eligibility with their clinic.

Child health data is sensitive. Before any real-world deployment, review Firestore rules in the Firebase Emulator Suite, configure least-privilege administrator claims, enable Firebase App Check, establish backups and retention policies, and obtain the required privacy, clinical, and regulatory approvals. Do not use real patient data in this portfolio demo.

## Current limitations

- The Firebase project and `google-services.json` must be configured by the developer.
- The app currently records appointments but does not send push or local notifications.
- Schedule-template administration is performed through a secured administrative process, not an in-app admin screen.
- Automated Firestore emulator tests and production security review remain to be added.

## Author

Elias Abdu — https://github.com/elias-lgtm
