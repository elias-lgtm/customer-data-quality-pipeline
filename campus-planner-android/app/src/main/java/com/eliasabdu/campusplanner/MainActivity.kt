package com.eliasabdu.campusplanner

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate

data class CampusItem(
    val id: Long,
    val title: String,
    val course: String,
    val date: String,
    val kind: String,
    val notes: String
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { CampusPlannerScreen() } } }
    }
}

private fun loadItems(context: Context): List<CampusItem> {
    val raw = context.getSharedPreferences("campus_planner", Context.MODE_PRIVATE)
        .getString("items", "[]") ?: "[]"
    val json = JSONArray(raw)
    return (0 until json.length()).map { index ->
        val item = json.getJSONObject(index)
        CampusItem(
            item.getLong("id"), item.getString("title"), item.getString("course"),
            item.getString("date"), item.getString("kind"), item.getString("notes")
        )
    }
}

private fun saveItems(context: Context, items: List<CampusItem>) {
    val json = JSONArray()
    items.forEach { item ->
        json.put(JSONObject()
            .put("id", item.id)
            .put("title", item.title)
            .put("course", item.course)
            .put("date", item.date)
            .put("kind", item.kind)
            .put("notes", item.notes))
    }
    context.getSharedPreferences("campus_planner", Context.MODE_PRIVATE)
        .edit().putString("items", json.toString()).apply()
}

@Composable
private fun CampusPlannerScreen() {
    val context = LocalContext.current
    val entries = remember { mutableStateListOf<CampusItem>().apply { addAll(loadItems(context)) } }
    var title by remember { mutableStateOf("") }
    var course by remember { mutableStateOf("") }
    var date by remember { mutableStateOf("") }
    var kind by remember { mutableStateOf("Assignment") }
    var notes by remember { mutableStateOf("") }
    var message by remember { mutableStateOf("") }

    val upcoming = entries.count {
        runCatching { LocalDate.parse(it.date).isAfter(LocalDate.now().minusDays(1)) }.getOrDefault(false)
    }

    Column(Modifier.fillMaxSize().padding(18.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
        Text("Campus Planner", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Organize classes, exams, assignments and study sessions.")
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(14.dp)) {
                Text("Your schedule", fontWeight = FontWeight.SemiBold)
                Text("${entries.size} total items • $upcoming upcoming")
            }
        }
        OutlinedTextField(title, { title = it }, label = { Text("Title") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(course, { course = it }, label = { Text("Course or subject") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(date, { date = it }, label = { Text("Date (YYYY-MM-DD)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(kind, { kind = it }, label = { Text("Type (Class, Exam, Assignment...)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(notes, { notes = it }, label = { Text("Notes (optional)") }, modifier = Modifier.fillMaxWidth())
        Button(
            onClick = {
                val parsed = runCatching { LocalDate.parse(date.trim()) }.getOrNull()
                if (title.isBlank() || course.isBlank() || parsed == null || kind.isBlank()) {
                    message = "Enter a title, course, valid date and item type."
                } else {
                    entries.add(CampusItem(System.currentTimeMillis(), title.trim(), course.trim(), parsed.toString(), kind.trim(), notes.trim()))
                    val sorted = entries.sortedBy { it.date }
                    entries.clear()
                    entries.addAll(sorted)
                    saveItems(context, entries)
                    title = ""; course = ""; date = ""; notes = ""; message = "Campus item saved."
                }
            },
            modifier = Modifier.fillMaxWidth()
        ) { Text("Add to planner") }
        if (message.isNotBlank()) Text(message, color = MaterialTheme.colorScheme.secondary)
        Text("Schedule", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        if (entries.isEmpty()) Text("Your schedule is empty.")
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(entries, key = { it.id }) { item ->
                Card(Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(12.dp)) {
                        Column(Modifier.weight(1f)) {
                            Text(item.title, fontWeight = FontWeight.SemiBold)
                            Text("${item.course} • ${item.kind}")
                            Text(item.date)
                            if (item.notes.isNotBlank()) Text(item.notes, style = MaterialTheme.typography.bodySmall)
                        }
                        TextButton(onClick = {
                            entries.removeAll { it.id == item.id }
                            saveItems(context, entries)
                        }) { Text("Delete") }
                    }
                }
            }
        }
        Text("All schedule data is stored locally on this device.", style = MaterialTheme.typography.bodySmall)
    }
}
