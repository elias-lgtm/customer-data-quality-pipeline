package com.eliasabdu.infantimmunization

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    ImmunizationApp()
                }
            }
        }
    }
}

@Composable
private fun ImmunizationApp() {
    val auth = remember { FirebaseAuth.getInstance() }
    var user by remember { mutableStateOf(auth.currentUser) }

    DisposableEffect(auth) {
        val listener = FirebaseAuth.AuthStateListener { firebaseAuth ->
            user = firebaseAuth.currentUser
        }
        auth.addAuthStateListener(listener)
        onDispose { auth.removeAuthStateListener(listener) }
    }

    if (user == null) {
        AuthenticationScreen(auth)
    } else {
        CaregiverDashboard(
            uid = user!!.uid,
            email = user!!.email.orEmpty(),
            onSignOut = { auth.signOut() }
        )
    }
}

@Composable
private fun AuthenticationScreen(auth: FirebaseAuth) {
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var createAccount by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf("") }

    Column(
        modifier = Modifier.fillMaxSize().padding(22.dp),
        verticalArrangement = Arrangement.Center
    ) {
        Text("Infant Immunization Records", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Caregiver sign-in", style = MaterialTheme.typography.titleMedium)
        Spacer(Modifier.height(18.dp))
        OutlinedTextField(email, { email = it }, label = { Text("Email") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(password, { password = it }, label = { Text("Password") }, visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(12.dp))
        Button(
            onClick = {
                message = "Please wait…"
                val task = if (createAccount) {
                    auth.createUserWithEmailAndPassword(email.trim(), password)
                } else {
                    auth.signInWithEmailAndPassword(email.trim(), password)
                }
                task.addOnSuccessListener { message = "Signed in." }
                    .addOnFailureListener { message = it.localizedMessage ?: "Authentication failed." }
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(if (createAccount) "Create caregiver account" else "Sign in")
        }
        TextButton(onClick = {
            createAccount = !createAccount
            message = ""
        }) {
            Text(if (createAccount) "Already registered? Sign in" else "New caregiver? Create an account")
        }
        if (message.isNotBlank()) Text(message, color = MaterialTheme.colorScheme.secondary)
        Spacer(Modifier.height(12.dp))
        Text(
            "Use a strong password. This app stores sensitive child health information; only use it with a properly configured and reviewed Firebase project.",
            style = MaterialTheme.typography.bodySmall
        )
    }
}

@Composable
private fun CaregiverDashboard(uid: String, email: String, onSignOut: () -> Unit) {
    val repository = remember { ImmunizationRepository(FirebaseFirestore.getInstance()) }
    var children by remember { mutableStateOf(emptyList<ChildRecord>()) }
    var selectedChildId by remember { mutableStateOf<String?>(null) }
    var records by remember { mutableStateOf(emptyList<ImmunizationRecord>()) }
    var schedule by remember { mutableStateOf(emptyList<ScheduleTemplate>()) }
    var statusMessage by remember { mutableStateOf("") }

    var childName by remember { mutableStateOf("") }
    var childDob by remember { mutableStateOf("") }
    var vaccineName by remember { mutableStateOf("") }
    var doseLabel by remember { mutableStateOf("") }
    var administeredDate by remember { mutableStateOf("") }
    var facility by remember { mutableStateOf("") }
    var nextAppointment by remember { mutableStateOf("") }

    DisposableEffect(uid) {
        val childrenListener = repository.listenChildren(
            uid,
            onData = { data ->
                children = data
                if (selectedChildId == null && data.isNotEmpty()) selectedChildId = data.first().id
                if (data.none { it.id == selectedChildId }) selectedChildId = data.firstOrNull()?.id
            },
            onError = { statusMessage = it.localizedMessage ?: "Could not load children." }
        )
        val scheduleListener = repository.listenScheduleTemplates(
            onData = { schedule = it },
            onError = { statusMessage = "Schedule templates are unavailable: ${it.localizedMessage}" }
        )
        onDispose {
            childrenListener.remove()
            scheduleListener.remove()
        }
    }

    DisposableEffect(uid, selectedChildId) {
        val childId = selectedChildId
        if (childId == null) {
            records = emptyList()
            onDispose { }
        } else {
            val listener = repository.listenImmunizations(
                uid,
                childId,
                onData = { records = it },
                onError = { statusMessage = it.localizedMessage ?: "Could not load records." }
            )
            onDispose { listener.remove() }
        }
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        item {
            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Column(Modifier.weight(1f)) {
                    Text("Infant Immunization Records", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                    Text(email, style = MaterialTheme.typography.bodySmall)
                }
                TextButton(onClick = onSignOut) { Text("Sign out") }
            }
            Text(
                "This is a record-keeping tool. Follow the schedule and advice provided by your licensed health professional.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.secondary
            )
        }

        item {
            SectionCard("Add infant profile") {
                OutlinedTextField(childName, { childName = it }, label = { Text("Child's name") }, modifier = Modifier.fillMaxWidth())
                OutlinedTextField(childDob, { childDob = it }, label = { Text("Date of birth (YYYY-MM-DD)") }, modifier = Modifier.fillMaxWidth())
                Button(
                    onClick = {
                        repository.addChild(uid, childName, childDob) { error ->
                            statusMessage = error?.localizedMessage ?: "Child profile saved."
                            if (error == null) { childName = ""; childDob = "" }
                        }
                    },
                    modifier = Modifier.fillMaxWidth()
                ) { Text("Save child profile") }
            }
        }

        item {
            SectionCard("Children") {
                if (children.isEmpty()) {
                    Text("No child profiles yet.")
                } else {
                    children.forEach { child ->
                        Card(
                            modifier = Modifier.fillMaxWidth().clickable { selectedChildId = child.id },
                            colors = CardDefaults.cardColors(
                                containerColor = if (selectedChildId == child.id)
                                    MaterialTheme.colorScheme.primaryContainer
                                else MaterialTheme.colorScheme.surfaceVariant
                            )
                        ) {
                            Column(Modifier.padding(12.dp)) {
                                Text(child.name, fontWeight = FontWeight.SemiBold)
                                Text("Date of birth: ${child.dateOfBirth}")
                                Text(if (selectedChildId == child.id) "Selected" else "Tap to select")
                            }
                        }
                    }
                }
            }
        }

        if (selectedChildId != null) {
            item {
                SectionCard("Record an administered vaccine") {
                    OutlinedTextField(vaccineName, { vaccineName = it }, label = { Text("Vaccine name (from clinic record)") }, modifier = Modifier.fillMaxWidth())
                    OutlinedTextField(doseLabel, { doseLabel = it }, label = { Text("Dose label") }, modifier = Modifier.fillMaxWidth())
                    OutlinedTextField(administeredDate, { administeredDate = it }, label = { Text("Date administered (YYYY-MM-DD)") }, modifier = Modifier.fillMaxWidth())
                    OutlinedTextField(facility, { facility = it }, label = { Text("Health facility (optional)") }, modifier = Modifier.fillMaxWidth())
                    OutlinedTextField(nextAppointment, { nextAppointment = it }, label = { Text("Next appointment date (optional)") }, modifier = Modifier.fillMaxWidth())
                    Button(
                        onClick = {
                            repository.addImmunization(
                                uid, selectedChildId!!, vaccineName, doseLabel,
                                administeredDate, facility, nextAppointment
                            ) { error ->
                                statusMessage = error?.localizedMessage ?: "Immunization record saved."
                                if (error == null) {
                                    vaccineName = ""; doseLabel = ""; administeredDate = ""
                                    facility = ""; nextAppointment = ""
                                }
                            }
                        },
                        modifier = Modifier.fillMaxWidth()
                    ) { Text("Save immunization record") }
                }
            }

            item {
                SectionCard("Immunization history") {
                    if (records.isEmpty()) Text("No immunization records for this child yet.")
                    records.forEach { record ->
                        Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                            Text("${record.vaccineName} — ${record.doseLabel}", fontWeight = FontWeight.SemiBold)
                            Text("Administered: ${record.dateAdministered}")
                            if (record.healthFacility.isNotBlank()) Text("Facility: ${record.healthFacility}")
                            record.nextAppointmentDate?.let { Text("Next appointment recorded: $it") }
                        }
                    }
                }
            }
        }

        item {
            SectionCard("Health-authority schedule templates") {
                Text(
                    "Templates are displayed only when an authorized administrator publishes them in Firestore. Confirm all dates with your local health authority or clinic.",
                    style = MaterialTheme.typography.bodySmall
                )
                if (schedule.isEmpty()) {
                    Text("No approved schedule templates have been published.")
                } else {
                    schedule.forEach { template ->
                        Text(
                            "${template.vaccineName} — ${template.doseLabel} — age setting: ${template.recommendedAgeDays} days",
                            fontWeight = FontWeight.SemiBold
                        )
                        if (template.note.isNotBlank()) Text(template.note, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }

        if (statusMessage.isNotBlank()) {
            item { Text(statusMessage, color = MaterialTheme.colorScheme.secondary) }
        }
    }
}

@Composable
private fun SectionCard(title: String, content: @Composable () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            content()
        }
    }
}
