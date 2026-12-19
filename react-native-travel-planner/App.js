import React, { useEffect, useMemo, useState } from "react";
import {
  Alert,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { StatusBar } from "expo-status-bar";

const STORAGE_KEY = "travel-planner:v1";

function ActionButton({ title, onPress, secondary = false }) {
  return (
    <TouchableOpacity
      accessibilityRole="button"
      onPress={onPress}
      style={[styles.button, secondary && styles.secondaryButton]}
    >
      <Text style={[styles.buttonText, secondary && styles.secondaryButtonText]}>{title}</Text>
    </TouchableOpacity>
  );
}

export default function App() {
  const [trips, setTrips] = useState([]);
  const [activeTripId, setActiveTripId] = useState(null);
  const [loaded, setLoaded] = useState(false);

  const [tripName, setTripName] = useState("");
  const [destination, setDestination] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  const [activityTitle, setActivityTitle] = useState("");
  const [activityDate, setActivityDate] = useState("");
  const [activityTime, setActivityTime] = useState("");
  const [activityPlace, setActivityPlace] = useState("");
  const [activityCost, setActivityCost] = useState("");

  useEffect(() => {
    let mounted = true;
    AsyncStorage.getItem(STORAGE_KEY)
      .then(raw => {
        if (!mounted || !raw) return;
        const saved = JSON.parse(raw);
        setTrips(Array.isArray(saved.trips) ? saved.trips : []);
        setActiveTripId(saved.activeTripId ?? null);
      })
      .catch(() => Alert.alert("Storage error", "Saved trips could not be loaded."))
      .finally(() => mounted && setLoaded(true));
    return () => { mounted = false; };
  }, []);

  useEffect(() => {
    if (!loaded) return;
    AsyncStorage.setItem(STORAGE_KEY, JSON.stringify({ trips, activeTripId }))
      .catch(() => Alert.alert("Storage error", "Changes could not be saved."));
  }, [trips, activeTripId, loaded]);

  const activeTrip = trips.find(trip => trip.id === activeTripId) ?? null;
  const tripSpend = useMemo(
    () => activeTrip?.activities.reduce((sum, activity) => sum + activity.cost, 0) ?? 0,
    [activeTrip]
  );

  function addTrip() {
    if (!tripName.trim() || !destination.trim() || !validDate(startDate) || !validDate(endDate)) {
      Alert.alert("Check trip details", "Enter a trip name, destination and valid dates (YYYY-MM-DD).");
      return;
    }
    if (endDate < startDate) {
      Alert.alert("Invalid dates", "The end date cannot be before the start date.");
      return;
    }
    const trip = {
      id: String(Date.now()),
      name: tripName.trim(),
      destination: destination.trim(),
      startDate,
      endDate,
      activities: []
    };
    setTrips(current => [...current, trip]);
    setActiveTripId(trip.id);
    setTripName(""); setDestination(""); setStartDate(""); setEndDate("");
  }

  function addActivity() {
    const cost = Number(activityCost || "0");
    if (!activeTrip) return;
    if (!activityTitle.trim() || !validDate(activityDate) || !Number.isFinite(cost) || cost < 0) {
      Alert.alert("Check itinerary item", "Enter a title, valid date and non-negative estimated cost.");
      return;
    }
    if (activityDate < activeTrip.startDate || activityDate > activeTrip.endDate) {
      Alert.alert("Outside trip dates", "This activity date must fall within the trip date range.");
      return;
    }
    const item = {
      id: String(Date.now()),
      title: activityTitle.trim(),
      date: activityDate,
      time: activityTime.trim(),
      place: activityPlace.trim(),
      cost
    };
    setTrips(current => current.map(trip =>
      trip.id === activeTrip.id
        ? { ...trip, activities: [...trip.activities, item].sort((a, b) =>
            a.date.localeCompare(b.date) || a.time.localeCompare(b.time)) }
        : trip
    ));
    setActivityTitle(""); setActivityDate(""); setActivityTime("");
    setActivityPlace(""); setActivityCost("");
  }

  function removeActivity(activityId) {
    setTrips(current => current.map(trip =>
      trip.id === activeTripId
        ? { ...trip, activities: trip.activities.filter(item => item.id !== activityId) }
        : trip
    ));
  }

  function deleteTrip(tripId) {
    Alert.alert("Delete trip?", "This will remove its itinerary from this device.", [
      { text: "Keep", style: "cancel" },
      { text: "Delete", style: "destructive", onPress: () => {
        setTrips(current => current.filter(trip => trip.id !== tripId));
        if (activeTripId === tripId) setActiveTripId(null);
      }}
    ]);
  }

  if (!loaded) {
    return <SafeAreaView style={styles.container}><Text style={styles.loading}>Loading saved trips…</Text></SafeAreaView>;
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="dark" />
      <KeyboardAvoidingView
        style={styles.flex}
        behavior={Platform.OS === "ios" ? "padding" : undefined}
      >
        <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
          <Text style={styles.eyebrow}>PLAN • EXPLORE • REMEMBER</Text>
          <Text style={styles.heading}>Travel Planner</Text>
          <Text style={styles.subtitle}>Your itinerary and trip budget, saved offline.</Text>

          <View style={styles.card}>
            <Text style={styles.sectionTitle}>Create a trip</Text>
            <TextInput style={styles.input} placeholder="Trip name" value={tripName} onChangeText={setTripName} />
            <TextInput style={styles.input} placeholder="Destination" value={destination} onChangeText={setDestination} />
            <View style={styles.row}>
              <TextInput style={[styles.input, styles.half]} placeholder="Start YYYY-MM-DD" value={startDate} onChangeText={setStartDate} />
              <TextInput style={[styles.input, styles.half]} placeholder="End YYYY-MM-DD" value={endDate} onChangeText={setEndDate} />
            </View>
            <ActionButton title="Save trip" onPress={addTrip} />
          </View>

          <View style={styles.card}>
            <Text style={styles.sectionTitle}>My trips ({trips.length})</Text>
            {trips.length === 0 ? <Text style={styles.muted}>No trips yet. Create your first trip above.</Text> : null}
            {trips.map(trip => (
              <View key={trip.id} style={[styles.tripRow, trip.id === activeTripId && styles.selectedTrip]}>
                <TouchableOpacity style={styles.tripMain} onPress={() => setActiveTripId(trip.id)}>
                  <Text style={styles.tripName}>{trip.name}</Text>
                  <Text style={styles.muted}>{trip.destination} • {trip.startDate} to {trip.endDate}</Text>
                </TouchableOpacity>
                <TouchableOpacity onPress={() => deleteTrip(trip.id)}><Text style={styles.deleteText}>Delete</Text></TouchableOpacity>
              </View>
            ))}
          </View>

          {activeTrip ? (
            <>
              <View style={styles.summary}>
                <Text style={styles.summaryTitle}>{activeTrip.name}</Text>
                <Text style={styles.summaryDestination}>{activeTrip.destination}</Text>
                <View style={styles.row}>
                  <View><Text style={styles.summaryLabel}>ITINERARY</Text><Text style={styles.summaryValue}>{activeTrip.activities.length} stops</Text></View>
                  <View><Text style={styles.summaryLabel}>ESTIMATED COST</Text><Text style={styles.summaryValue}>{tripSpend.toFixed(2)}</Text></View>
                </View>
              </View>

              <View style={styles.card}>
                <Text style={styles.sectionTitle}>Add itinerary item</Text>
                <TextInput style={styles.input} placeholder="Activity or place" value={activityTitle} onChangeText={setActivityTitle} />
                <View style={styles.row}>
                  <TextInput style={[styles.input, styles.half]} placeholder="Date YYYY-MM-DD" value={activityDate} onChangeText={setActivityDate} />
                  <TextInput style={[styles.input, styles.half]} placeholder="Time (optional)" value={activityTime} onChangeText={setActivityTime} />
                </View>
                <TextInput style={styles.input} placeholder="Address / place (optional)" value={activityPlace} onChangeText={setActivityPlace} />
                <TextInput style={styles.input} placeholder="Estimated cost (number)" keyboardType="decimal-pad" value={activityCost} onChangeText={setActivityCost} />
                <ActionButton title="Add to itinerary" onPress={addActivity} />
              </View>

              <View style={styles.card}>
                <Text style={styles.sectionTitle}>Itinerary</Text>
                {activeTrip.activities.length === 0 ? <Text style={styles.muted}>Add activities for this trip.</Text> : null}
                {activeTrip.activities.map(item => (
                  <View key={item.id} style={styles.activity}>
                    <View style={styles.activityHeader}>
                      <Text style={styles.activityTitle}>{item.title}</Text>
                      <TouchableOpacity onPress={() => removeActivity(item.id)}><Text style={styles.deleteText}>Remove</Text></TouchableOpacity>
                    </View>
                    <Text style={styles.muted}>{item.date} {item.time ? "• " + item.time : ""}</Text>
                    {item.place ? <Text style={styles.muted}>{item.place}</Text> : null}
                    <Text style={styles.cost}>Estimated cost: {item.cost.toFixed(2)}</Text>
                  </View>
                ))}
              </View>
            </>
          ) : <Text style={styles.muted}>Select a trip to manage its itinerary.</Text>}
          <Text style={styles.footer}>Offline-first demo • No bookings or payments are made.</Text>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

function validDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(value + "T00:00:00Z");
  return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === value;
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: { flex: 1, backgroundColor: "#F3F6FA" },
  content: { padding: 18, paddingBottom: 42 },
  loading: { padding: 24, fontSize: 18 },
  eyebrow: { color: "#3367A5", fontSize: 11, letterSpacing: 2, fontWeight: "700" },
  heading: { color: "#14283F", fontSize: 30, fontWeight: "800", marginTop: 5 },
  subtitle: { color: "#607083", marginTop: 4, marginBottom: 18 },
  card: { backgroundColor: "#FFFFFF", borderRadius: 16, padding: 15, marginBottom: 14 },
  sectionTitle: { fontSize: 18, fontWeight: "700", color: "#192D43", marginBottom: 10 },
  input: { backgroundColor: "#F6F8FB", borderWidth: 1, borderColor: "#DDE5EF", borderRadius: 10, padding: 11, marginBottom: 9, flex: 1, color: "#182B40" },
  row: { flexDirection: "row", gap: 8 },
  half: { minWidth: 0 },
  button: { backgroundColor: "#1B5E9A", padding: 13, borderRadius: 10, alignItems: "center" },
  secondaryButton: { backgroundColor: "#E9F0F7" },
  buttonText: { color: "#FFFFFF", fontWeight: "700" },
  secondaryButtonText: { color: "#1B5E9A" },
  muted: { color: "#66788A", fontSize: 13, marginTop: 3 },
  tripRow: { flexDirection: "row", alignItems: "center", borderBottomWidth: 1, borderBottomColor: "#EDF1F5", paddingVertical: 9 },
  selectedTrip: { backgroundColor: "#F0F6FC", borderRadius: 8, paddingHorizontal: 6 },
  tripMain: { flex: 1 },
  tripName: { fontWeight: "700", color: "#1A2F45" },
  deleteText: { color: "#B33D3D", fontWeight: "600", padding: 5 },
  summary: { backgroundColor: "#173B5C", padding: 17, borderRadius: 16, marginBottom: 14 },
  summaryTitle: { fontSize: 21, fontWeight: "800", color: "#FFFFFF" },
  summaryDestination: { color: "#D5E2EF", marginBottom: 13 },
  summaryLabel: { color: "#B7CBE0", fontSize: 10, fontWeight: "700", letterSpacing: 1 },
  summaryValue: { color: "#FFFFFF", fontSize: 18, fontWeight: "700", marginTop: 3 },
  activity: { borderBottomWidth: 1, borderBottomColor: "#E9EEF4", paddingVertical: 11 },
  activityHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  activityTitle: { fontWeight: "700", color: "#1A2F45", flex: 1 },
  cost: { color: "#2F6D53", fontWeight: "600", marginTop: 5 },
  footer: { color: "#8190A0", fontSize: 11, textAlign: "center", marginTop: 8 }
});
