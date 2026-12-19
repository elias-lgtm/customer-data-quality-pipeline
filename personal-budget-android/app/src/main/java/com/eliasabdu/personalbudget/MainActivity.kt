package com.eliasabdu.personalbudget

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

data class Expense(
    val id: Long,
    val title: String,
    val category: String,
    val amount: Double,
    val date: String
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface(Modifier.fillMaxSize()) { BudgetScreen() } } }
    }
}

private fun loadExpenses(context: Context): List<Expense> {
    val raw = context.getSharedPreferences("budget", Context.MODE_PRIVATE)
        .getString("expenses", "[]") ?: "[]"
    val json = JSONArray(raw)
    return (0 until json.length()).map { index ->
        val item = json.getJSONObject(index)
        Expense(
            item.getLong("id"), item.getString("title"), item.getString("category"),
            item.getDouble("amount"), item.getString("date")
        )
    }
}

private fun saveExpenses(context: Context, expenses: List<Expense>) {
    val json = JSONArray()
    expenses.forEach { expense ->
        json.put(JSONObject()
            .put("id", expense.id)
            .put("title", expense.title)
            .put("category", expense.category)
            .put("amount", expense.amount)
            .put("date", expense.date))
    }
    context.getSharedPreferences("budget", Context.MODE_PRIVATE)
        .edit().putString("expenses", json.toString()).apply()
}

@Composable
private fun BudgetScreen() {
    val context = LocalContext.current
    val expenses = remember { mutableStateListOf<Expense>().apply { addAll(loadExpenses(context)) } }
    var title by remember { mutableStateOf("") }
    var category by remember { mutableStateOf("") }
    var amountText by remember { mutableStateOf("") }
    var message by remember { mutableStateOf("") }
    val total = expenses.sumOf { it.amount }

    Column(
        Modifier.fillMaxSize().padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Text("Personal Budget & Expenses", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp)) {
                Text("Recorded spending")
                Text("ETB %.2f".format(total), style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("${expenses.size} expense records")
            }
        }
        OutlinedTextField(title, { title = it }, label = { Text("Expense description") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(category, { category = it }, label = { Text("Category (e.g. Food, Transport)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(amountText, { amountText = it }, label = { Text("Amount in ETB") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        Button(
            onClick = {
                val amount = amountText.toDoubleOrNull()
                if (title.isBlank() || category.isBlank() || amount == null || amount <= 0.0) {
                    message = "Enter a description, category and positive amount."
                } else {
                    expenses.add(0, Expense(System.currentTimeMillis(), title.trim(), category.trim(), amount, LocalDate.now().toString()))
                    saveExpenses(context, expenses)
                    title = ""; category = ""; amountText = ""; message = "Expense saved."
                }
            },
            modifier = Modifier.fillMaxWidth()
        ) { Text("Add expense") }
        if (message.isNotBlank()) Text(message, color = MaterialTheme.colorScheme.secondary)
        Text("Expense history", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        if (expenses.isEmpty()) Text("No expenses recorded yet.")
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(expenses, key = { it.id }) { expense ->
                Card(Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(12.dp)) {
                        Column(Modifier.weight(1f)) {
                            Text(expense.title, fontWeight = FontWeight.SemiBold)
                            Text("${expense.category} • ${expense.date}", style = MaterialTheme.typography.bodySmall)
                        }
                        Column {
                            Text("ETB %.2f".format(expense.amount), fontWeight = FontWeight.Bold)
                            TextButton(onClick = {
                                expenses.removeAll { it.id == expense.id }
                                saveExpenses(context, expenses)
                            }) { Text("Delete") }
                        }
                    }
                }
            }
        }
        Text("Offline personal record only; no bank account is connected.", style = MaterialTheme.typography.bodySmall)
    }
}
