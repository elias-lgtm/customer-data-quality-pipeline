package com.eliasabdu.offlinenotes

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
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
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

data class Note(val id: Long, val title: String, val body: String, val updatedAt: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { NotesScreen() } } }
    }
}

private fun loadNotes(context: Context): List<Note> {
    val raw = context.getSharedPreferences("offline_notes", Context.MODE_PRIVATE)
        .getString("notes", "[]") ?: "[]"
    val json = JSONArray(raw)
    return (0 until json.length()).map { index ->
        val item = json.getJSONObject(index)
        Note(
            item.getLong("id"), item.getString("title"),
            item.getString("body"), item.getString("updatedAt")
        )
    }
}

private fun saveNotes(context: Context, notes: List<Note>) {
    val json = JSONArray()
    notes.forEach { note ->
        json.put(JSONObject()
            .put("id", note.id)
            .put("title", note.title)
            .put("body", note.body)
            .put("updatedAt", note.updatedAt))
    }
    context.getSharedPreferences("offline_notes", Context.MODE_PRIVATE)
        .edit().putString("notes", json.toString()).apply()
}

@Composable
private fun NotesScreen() {
    val context = LocalContext.current
    val notes = remember { mutableStateListOf<Note>().apply { addAll(loadNotes(context)) } }
    var title by remember { mutableStateOf("") }
    var body by remember { mutableStateOf("") }
    var search by remember { mutableStateOf("") }
    var editingId by remember { mutableStateOf<Long?>(null) }
    var message by remember { mutableStateOf("") }

    val visibleNotes = notes.filter {
        it.title.contains(search, ignoreCase = true) ||
            it.body.contains(search, ignoreCase = true)
    }.sortedByDescending { it.updatedAt }

    fun clearEditor() {
        title = ""
        body = ""
        editingId = null
    }

    Column(Modifier.fillMaxSize().padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Offline Notes", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Your notes stay on this device.")
        OutlinedTextField(
            title, { title = it }, label = { Text("Note title") },
            modifier = Modifier.fillMaxWidth(), singleLine = true
        )
        OutlinedTextField(
            body, { body = it }, label = { Text("Write your note") },
            modifier = Modifier.fillMaxWidth(), minLines = 3
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(
                onClick = {
                    if (title.isBlank() || body.isBlank()) {
                        message = "A title and note body are required."
                    } else {
                        val timestamp = LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)
                        val targetId = editingId
                        if (targetId == null) {
                            notes.add(Note(System.currentTimeMillis(), title.trim(), body.trim(), timestamp))
                        } else {
                            val index = notes.indexOfFirst { it.id == targetId }
                            if (index >= 0) notes[index] = Note(targetId, title.trim(), body.trim(), timestamp)
                        }
                        saveNotes(context, notes)
                        clearEditor()
                        message = "Note saved."
                    }
                }
            ) { Text(if (editingId == null) "Save note" else "Update note") }
            if (editingId != null) {
                TextButton(onClick = { clearEditor(); message = "Editing cancelled." }) { Text("Cancel") }
            }
        }
        if (message.isNotBlank()) Text(message, color = MaterialTheme.colorScheme.secondary)
        OutlinedTextField(
            search, { search = it }, label = { Text("Search notes") },
            modifier = Modifier.fillMaxWidth(), singleLine = true
        )
        Text("${visibleNotes.size} notes", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        if (visibleNotes.isEmpty()) Text("No matching notes.")
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(visibleNotes, key = { it.id }) { note ->
                Card(Modifier.fillMaxWidth().clickable {
                    editingId = note.id
                    title = note.title
                    body = note.body
                    message = "Editing selected note."
                }) {
                    Column(Modifier.padding(12.dp)) {
                        Text(note.title, fontWeight = FontWeight.SemiBold)
                        Text(note.body, maxLines = 4)
                        Text("Updated: ${note.updatedAt}", style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = {
                            notes.removeAll { it.id == note.id }
                            saveNotes(context, notes)
                            if (editingId == note.id) clearEditor()
                        }) { Text("Delete") }
                    }
                }
            }
        }
    }
}
