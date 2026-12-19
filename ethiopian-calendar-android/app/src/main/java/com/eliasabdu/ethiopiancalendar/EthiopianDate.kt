package com.eliasabdu.ethiopiancalendar

import java.time.LocalDate

data class EthiopianDate(val year: Int, val month: Int, val day: Int)

object EthiopianDateConverter {
    private const val JDN_OFFSET = 1_723_856

    val monthNamesAmharic = listOf(
        "መስከረም", "ጥቅምት", "ኅዳር", "ታኅሣሥ",
        "ጥር", "የካቲት", "መጋቢት", "ሚያዝያ",
        "ግንቦት", "ሰኔ", "ሐምሌ", "ነሐሴ", "ጳጉሜ"
    )

    val monthNamesEnglish = listOf(
        "Meskerem", "Tikimt", "Hidar", "Tahsas",
        "Tir", "Yekatit", "Megabit", "Miyazya",
        "Ginbot", "Sene", "Hamle", "Nehase", "Pagume"
    )

    fun isLeapYear(year: Int): Boolean = year % 4 == 3

    fun daysInMonth(year: Int, month: Int): Int {
        require(year >= 1) { "Ethiopian year must be positive." }
        require(month in 1..13) { "Ethiopian month must be from 1 to 13." }
        return if (month == 13) if (isLeapYear(year)) 6 else 5 else 30
    }

    fun toEthiopian(gregorian: LocalDate): EthiopianDate {
        val jdn = gregorianToJdn(gregorian)
        val r = Math.floorMod(jdn - JDN_OFFSET, 1461)
        val n = (r % 365) + 365 * (r / 1460)
        val cycle = Math.floorDiv(jdn - JDN_OFFSET, 1461)
        val year = 4 * cycle + r / 365 - r / 1460
        return EthiopianDate(year, n / 30 + 1, n % 30 + 1)
    }

    fun toGregorian(ethiopian: EthiopianDate): LocalDate {
        require(ethiopian.year >= 1) { "Ethiopian year must be positive." }
        require(ethiopian.month in 1..13) { "Ethiopian month must be from 1 to 13." }
        require(ethiopian.day in 1..daysInMonth(ethiopian.year, ethiopian.month)) {
            "Day is not valid for this Ethiopian month."
        }
        val jdn = JDN_OFFSET + 365 +
            365 * (ethiopian.year - 1) +
            ethiopian.year / 4 +
            30 * ethiopian.month +
            ethiopian.day - 31
        return jdnToGregorian(jdn)
    }

    private fun gregorianToJdn(date: LocalDate): Int {
        val a = (14 - date.monthValue) / 12
        val y = date.year + 4800 - a
        val m = date.monthValue + 12 * a - 3
        return date.dayOfMonth + (153 * m + 2) / 5 + 365 * y +
            y / 4 - y / 100 + y / 400 - 32045
    }

    private fun jdnToGregorian(jdn: Int): LocalDate {
        var l = jdn + 68569
        val n = 4 * l / 146097
        l -= (146097 * n + 3) / 4
        val i = 4000 * (l + 1) / 1461001
        l = l - 1461 * i / 4 + 31
        val j = 80 * l / 2447
        val day = l - 2447 * j / 80
        l = j / 11
        val month = j + 2 - 12 * l
        val year = 100 * (n - 49) + i + l
        return LocalDate.of(year, month, day)
    }
}
