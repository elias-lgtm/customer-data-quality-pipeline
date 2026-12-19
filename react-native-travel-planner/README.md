# Travel Planner — React Native / Expo

A cross-platform mobile itinerary planner built with React Native and Expo. Trips and itinerary stops are stored locally on the device.

## Features
- Create trips with destination and date range
- Add dated itinerary activities with time, place, and estimated cost
- Automatically sort activities by date and time
- Validate itinerary dates against trip boundaries
- Calculate total estimated itinerary costs
- Edit itinerary by adding and removing stops
- Persist trips with AsyncStorage

## Run
Requires Node.js 20+.

```bash
npm install
npx expo start
```

Use the Expo Go app or an Android/iOS simulator. For native build configuration, follow Expo's current development-build instructions.

## Scope
This is an offline itinerary planner, not a booking engine. It does not book flights or hotels, make payments, provide live maps, or sync across devices. The displayed budget is only a sum of user-entered estimated costs.

## Author
Elias Abdu — https://github.com/elias-lgtm
