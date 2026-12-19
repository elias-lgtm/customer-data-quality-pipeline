package com.eliasabdu.habittracker

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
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
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.Checkbox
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
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import org.json.JSONArray
import org.json.JSONObject

data class Habit(val id: Long, val title: String, val completed: Boolean)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { HabitScreen() } } }
    }
}

private fun loadHabits(context: Context): List<Habit> {
    val raw = context.getSharedPreferences("habits", Context.MODE_PRIVATE)
        .getString("items", "[]") ?: "[]"
    val json = JSONArray(raw)
    return (0 until json.length()).map { index ->
        val item = json.getJSONObject(index)
        Habit(item.getLong("id"), item.getString("title"), item.getBoolean("completed"))
    }
}

private fun saveHabits(context: Context, habits: List<Habit>) {
    val json = JSONArray()
    habits.forEach { habit ->
        json.put(JSONObject().put("id", habit.id).put("title", habit.title).put("completed", habit.completed))
    }
    context.getSharedPreferences("habits", Context.MODE_PRIVATE)
        .edit().putString("items", json.toString()).apply()
}

@Composable
private fun HabitScreen() {
    val context = LocalContext.current
    val habits = remember { mutableStateListOf<Habit>().apply { addAll(loadHabits(context)) } }
    var title by remember { mutableStateOf("") }
    val completedCount = habits.count { it.completed }

    Column(
        Modifier.fillMaxSize().padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Habit & Goal Tracker", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Build consistency, one day at a time.")
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp)) {
                Text("Today's progress", fontWeight = FontWeight.SemiBold)
                Text("$completedCount of ${habits.size} habits completed", style = MaterialTheme.typography.titleLarge)
            }
        }
        OutlinedTextField(
            value = title,
            onValueChange = { title = it },
            label = { Text("New habit or goal") },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true
        )
        Button(
            onClick = {
                val clean = title.trim()
                if (clean.isNotEmpty()) {
                    habits.add(Habit(System.currentTimeMillis(), clean, false))
                    saveHabits(context, habits)
                    title = ""
                }
            },
            modifier = Modifier.fillMaxWidth()
        ) { Text("Add habit") }

        Text("My habits", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        if (habits.isEmpty()) Text("No habits yet. Add your first habit above.")
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(habits, key = { it.id }) { habit ->
                Card(Modifier.fillMaxWidth()) {
                    Row(
                        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Checkbox(
                            checked = habit.completed,
                            onCheckedChange = { checked ->
                                val index = habits.indexOfFirst { it.id == habit.id }
                                if (index >= 0) {
                                    habits[index] = habit.copy(completed = checked)
                                    saveHabits(context, habits)
                                }
                            }
                        )
                        Text(habit.title, Modifier.weight(1f))
                        TextButton(onClick = {
                            habits.removeAll { it.id == habit.id }
                            saveHabits(context, habits)
                        }) { Text("Remove") }
                    }
                }
            }
        }
        Spacer(Modifier.height(4.dp))
        Text("Data is saved locally on this device.", style = MaterialTheme.typography.bodySmall)
    }
}
