package com.eliasabdu.ethiopiancalendar

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.time.LocalDate

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    EthiopianCalendarScreen()
                }
            }
        }
    }
}

@Composable
private fun EthiopianCalendarScreen() {
    val today = remember { LocalDate.now() }
    val etToday = remember(today) { EthiopianDateConverter.toEthiopian(today) }

    var visibleYear by remember { mutableStateOf(etToday.year) }
    var visibleMonth by remember { mutableStateOf(etToday.month) }
    var selectedDate by remember { mutableStateOf(today) }

    val monthDays = EthiopianDateConverter.daysInMonth(visibleYear, visibleMonth)
    val firstGregorianDay = EthiopianDateConverter.toGregorian(EthiopianDate(visibleYear, visibleMonth, 1))
    val leadingCells = firstGregorianDay.dayOfWeek.value % 7
    val totalCells = ((leadingCells + monthDays + 6) / 7) * 7

    fun moveMonth(delta: Int) {
        val index = (visibleYear - 1) * 13 + visibleMonth - 1 + delta
        if (index < 0) return
        visibleYear = Math.floorDiv(index, 13) + 1
        visibleMonth = Math.floorMod(index, 13) + 1
        selectedDate = EthiopianDateConverter.toGregorian(EthiopianDate(visibleYear, visibleMonth, 1))
    }

    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(18.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("የኢትዮጵያ ዘመን አቆጣጠር", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Ethiopian Calendar", style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.secondary)

        Card(
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
            shape = RoundedCornerShape(18.dp),
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(Modifier.padding(16.dp)) {
                Text("Today", color = MaterialTheme.colorScheme.onPrimaryContainer)
                Text(
                    "${etToday.day} ${EthiopianDateConverter.monthNamesAmharic[etToday.month - 1]} ${etToday.year}",
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(today.toString(), color = MaterialTheme.colorScheme.onPrimaryContainer)
            }
        }

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            TextButton(onClick = { moveMonth(-1) }, enabled = !(visibleYear == 1 && visibleMonth == 1)) {
                Text("‹ Previous")
            }
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text(EthiopianDateConverter.monthNamesAmharic[visibleMonth - 1], fontWeight = FontWeight.Bold, fontSize = 20.sp)
                Text("${EthiopianDateConverter.monthNamesEnglish[visibleMonth - 1]} $visibleYear")
            }
            TextButton(onClick = { moveMonth(1) }) { Text("Next ›") }
        }

        val weekDays = listOf("እሑድ", "ሰኞ", "ማክሰኞ", "ረቡዕ", "ሐሙስ", "ዓርብ", "ቅዳሜ")
        Row(Modifier.fillMaxWidth()) {
            weekDays.forEach { day ->
                Text(day, modifier = Modifier.weight(1f), textAlign = TextAlign.Center, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
            }
        }

        for (week in 0 until totalCells / 7) {
            Row(Modifier.fillMaxWidth()) {
                for (column in 0 until 7) {
                    val cellIndex = week * 7 + column
                    val dayNumber = cellIndex - leadingCells + 1
                    if (dayNumber in 1..monthDays) {
                        val gregorian = EthiopianDateConverter.toGregorian(EthiopianDate(visibleYear, visibleMonth, dayNumber))
                        val isSelected = gregorian == selectedDate
                        val isToday = gregorian == today
                        Column(
                            modifier = Modifier.weight(1f).padding(2.dp)
                                .background(
                                    color = when {
                                        isSelected -> MaterialTheme.colorScheme.primary
                                        isToday -> MaterialTheme.colorScheme.tertiaryContainer
                                        else -> Color.Transparent
                                    },
                                    shape = RoundedCornerShape(10.dp)
                                )
                                .clickable { selectedDate = gregorian }
                                .padding(vertical = 10.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Text(
                                dayNumber.toString(),
                                color = if (isSelected) MaterialTheme.colorScheme.onPrimary else MaterialTheme.colorScheme.onSurface,
                                fontWeight = if (isToday || isSelected) FontWeight.Bold else FontWeight.Normal
                            )
                        }
                    } else {
                        Spacer(Modifier.weight(1f).height(38.dp))
                    }
                }
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
        ) {
            Column(Modifier.padding(14.dp)) {
                Text("Selected date", fontWeight = FontWeight.SemiBold)
                val converted = EthiopianDateConverter.toEthiopian(selectedDate)
                Text(
                    "${converted.day} ${EthiopianDateConverter.monthNamesAmharic[converted.month - 1]} ${converted.year}",
                    style = MaterialTheme.typography.titleLarge
                )
                Text("Gregorian: $selectedDate")
            }
        }

        Button(
            onClick = {
                visibleYear = etToday.year
                visibleMonth = etToday.month
                selectedDate = today
            },
            modifier = Modifier.fillMaxWidth()
        ) { Text("Return to Today") }
    }
}
