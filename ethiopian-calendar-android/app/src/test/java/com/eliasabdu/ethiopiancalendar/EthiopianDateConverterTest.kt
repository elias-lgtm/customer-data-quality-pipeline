package com.eliasabdu.ethiopiancalendar

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import java.time.LocalDate

class EthiopianDateConverterTest {

    @Test
    fun convertsKnownEthiopianNewYear2025() {
        assertEquals(
            EthiopianDate(2018, 1, 1),
            EthiopianDateConverter.toEthiopian(LocalDate.of(2025, 9, 11))
        )
    }

    @Test
    fun convertsKnownEthiopianNewYear2024() {
        assertEquals(
            EthiopianDate(2017, 1, 1),
            EthiopianDateConverter.toEthiopian(LocalDate.of(2024, 9, 11))
        )
    }

    @Test
    fun convertsGregorianDateNearLeapPagume() {
        val gregorian = LocalDate.of(2023, 9, 10)
        val ethiopian = EthiopianDate(2015, 13, 6)
        assertEquals(ethiopian, EthiopianDateConverter.toEthiopian(gregorian))
        assertEquals(gregorian, EthiopianDateConverter.toGregorian(ethiopian))
    }

    @Test
    fun convertsKnownGregorianJanuaryDate() {
        assertEquals(
            EthiopianDate(2018, 4, 23),
            EthiopianDateConverter.toEthiopian(LocalDate.of(2026, 1, 1))
        )
    }

    @Test
    fun recognizesSixDayPagumeInLeapYears() {
        assertEquals(6, EthiopianDateConverter.daysInMonth(2019, 13))
        assertEquals(5, EthiopianDateConverter.daysInMonth(2018, 13))
    }

    @Test
    fun roundTripsGregorianDate() {
        val original = LocalDate.of(2026, 12, 3)
        val ethiopian = EthiopianDateConverter.toEthiopian(original)
        assertEquals(original, EthiopianDateConverter.toGregorian(ethiopian))
    }

    @Test
    fun rejectsInvalidPagumeDay() {
        assertThrows(IllegalArgumentException::class.java) {
            EthiopianDateConverter.toGregorian(EthiopianDate(2018, 13, 6))
        }
    }

    @Test
    fun rejectsInvalidMonthAndDay() {
        assertThrows(IllegalArgumentException::class.java) {
            EthiopianDateConverter.toGregorian(EthiopianDate(2018, 14, 1))
        }
        assertThrows(IllegalArgumentException::class.java) {
            EthiopianDateConverter.toGregorian(EthiopianDate(2018, 2, 31))
        }
    }
}
