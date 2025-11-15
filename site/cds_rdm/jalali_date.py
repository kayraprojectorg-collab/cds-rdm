# -*- coding: utf-8 -*-
#
# This file is part of CDS RDM.
# Copyright (C) 2025 CERN.
#
# CDS RDM is free software; you can redistribute it and/or modify it
# under the terms of the GPL-2.0 License; see LICENSE file for more details.

"""Jalali (Persian) date utilities for CDS RDM."""

from datetime import datetime
from typing import Dict, Optional, Tuple, Union


class JalaliDateConverter:
    """Utility class for converting between Gregorian and Jalali dates.

    Uses the pure Python algorithm for Jalali/Gregorian date conversion
    based on Kazimierz M. Borkowski's algorithm.
    """

    # Persian month names
    PERSIAN_MONTHS = [
        "فروردین",
        "اردیبهشت",
        "خرداد",
        "تیر",
        "مرداد",
        "شهریور",
        "مهر",
        "آبان",
        "آذر",
        "دی",
        "بهمن",
        "اسفند",
    ]

    # Persian day names (Saturday = 0)
    PERSIAN_DAYS = [
        "شنبه",
        "یکشنبه",
        "دوشنبه",
        "سه‌شنبه",
        "چهارشنبه",
        "پنج‌شنبه",
        "جمعه",
    ]

    @staticmethod
    def gregorian_to_jalali(year: int, month: int, day: int) -> Optional[Dict[str, int]]:
        """Convert Gregorian date to Jalali date.

        Algorithm based on the jalaali-js library implementation.

        Args:
            year: Gregorian year
            month: Gregorian month (1-12)
            day: Gregorian day (1-31)

        Returns:
            Dictionary with keys 'jy', 'jm', 'jd' for Jalali year, month, day
            Returns None if conversion fails
        """
        try:
            gy = year
            gm = month
            gd = day

            # Calculate day of year
            g_days_in_month = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
            if gy > 1600:
                jy = 979
                gy -= 1600
            else:
                jy = 0
                gy -= 621

            if gm > 2:
                gy2 = gy + 1
            else:
                gy2 = gy

            days = (365 * gy +
                   ((gy2 + 3) // 4) -
                   ((gy2 + 99) // 100) +
                   ((gy2 + 399) // 400) -
                   80 +
                   gd +
                   g_days_in_month[gm - 1])

            jy += 400 * (days // 146097)
            days %= 146097

            if days >= 36525:
                days -= 1
                jy += 100 * (days // 36524)
                days %= 36524
                if days >= 365:
                    days += 1

            jy += 4 * (days // 1461)
            days %= 1461

            if days > 365:
                days -= 1
                jy += days // 365
                days = days % 365

            jd = days + 1

            if jd <= 186:
                jm = (jd - 1) // 31 + 1
                jd = (jd - 1) % 31 + 1
            else:
                jm = (jd - 187) // 30 + 7
                jd = (jd - 187) % 30 + 1

            # Ensure jm doesn't exceed 12
            if jm > 12:
                jm = 12
                jd = 30

            return {"jy": jy, "jm": jm, "jd": jd}
        except Exception as e:
            print(f"Error converting to Jalali: {e}")
            return None

    @staticmethod
    def jalali_to_gregorian(jy: int, jm: int, jd: int) -> Optional[Dict[str, int]]:
        """Convert Jalali date to Gregorian date.

        Algorithm based on Kazimierz M. Borkowski's algorithm.

        Args:
            jy: Jalali year
            jm: Jalali month (1-12)
            jd: Jalali day (1-31)

        Returns:
            Dictionary with keys 'y', 'm', 'd' for Gregorian year, month, day
            Returns None if conversion fails
        """
        try:
            if jm < 7:
                days = (jm - 1) * 31
            else:
                days = (jm - 7) * 30 + 186

            days += jd

            gy = 400 * (jy // 1029983)
            jy %= 1029983

            if jy >= 128058:
                jy -= 128058
                gy += 400
                jy = 683 * (jy // 110595) + ((jy % 110595) // 683)

            flag = False
            if jy >= 36525:
                jy -= 36525
                gy += 100
                jy = 4 * (jy // 1461) + ((jy % 1461) // 365)
                if jy > 3:
                    jy -= 1
                flag = True

            if not flag:
                jy = 4 * (jy // 1461) + ((jy % 1461) // 365)
                if jy > 3:
                    jy -= 1

            gy += jy

            leap = False
            if gy % 400 == 0:
                leap = True
            elif gy % 100 == 0:
                leap = False
            elif gy % 4 == 0:
                leap = True

            dates = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

            gm = 0
            for i, d in enumerate(dates):
                gm = i + 1
                if days <= d:
                    break
                days -= d

            return {"y": gy, "m": gm, "d": days}
        except Exception as e:
            print(f"Error converting to Gregorian: {e}")
            return None

    @staticmethod
    def datetime_to_jalali(dt: datetime) -> Optional[Dict[str, int]]:
        """Convert datetime object to Jalali date.

        Args:
            dt: datetime object

        Returns:
            Dictionary with keys 'jy', 'jm', 'jd' for Jalali year, month, day
        """
        if not dt:
            return None

        return JalaliDateConverter.gregorian_to_jalali(dt.year, dt.month, dt.day)

    @staticmethod
    def iso_string_to_jalali(iso_date_str: str) -> Optional[Dict[str, int]]:
        """Convert ISO date string to Jalali date.

        Args:
            iso_date_str: ISO format date string (e.g., "2025-11-15", "2025-11-15T21:33:00Z")

        Returns:
            Dictionary with keys 'jy', 'jm', 'jd' for Jalali year, month, day
        """
        if not iso_date_str:
            return None

        try:
            # Parse ISO date string
            if "T" in iso_date_str:
                iso_date_str = iso_date_str.split("T")[0]

            parts = iso_date_str.split("-")
            if len(parts) < 3:
                return None

            year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
            return JalaliDateConverter.gregorian_to_jalali(year, month, day)
        except Exception as e:
            print(f"Error parsing ISO date string: {e}")
            return None

    @staticmethod
    def format_jalali_date(
        iso_date_str: str, date_format: str = "{jy:04d}-{jm:02d}-{jd:02d}"
    ) -> str:
        """Format ISO date string as Jalali date string.

        Args:
            iso_date_str: ISO format date string
            date_format: Format string for the result (default: "YYYY-MM-DD")
                        Available placeholders: {jy}, {jm}, {jd}

        Returns:
            Formatted Jalali date string or empty string if conversion fails
        """
        jalali_date = JalaliDateConverter.iso_string_to_jalali(iso_date_str)
        if not jalali_date:
            return ""

        try:
            return date_format.format(**jalali_date)
        except Exception as e:
            print(f"Error formatting Jalali date: {e}")
            return ""

    @staticmethod
    def get_persian_month_name(month: int) -> str:
        """Get Persian name for a month.

        Args:
            month: Month number (1-12)

        Returns:
            Persian month name or empty string if invalid month
        """
        if 1 <= month <= 12:
            return JalaliDateConverter.PERSIAN_MONTHS[month - 1]
        return ""

    @staticmethod
    def get_persian_day_name(day_of_week: int) -> str:
        """Get Persian name for a day of week.

        Args:
            day_of_week: Day of week (0=Saturday to 6=Friday)

        Returns:
            Persian day name or empty string if invalid day
        """
        if 0 <= day_of_week <= 6:
            return JalaliDateConverter.PERSIAN_DAYS[day_of_week]
        return ""

    @staticmethod
    def format_jalali_date_with_names(iso_date_str: str) -> str:
        """Format ISO date string as Jalali date with Persian month name.

        Args:
            iso_date_str: ISO format date string

        Returns:
            Formatted date string like "15 آبان 1404" or empty string if conversion fails
        """
        jalali_date = JalaliDateConverter.iso_string_to_jalali(iso_date_str)
        if not jalali_date:
            return ""

        try:
            month_name = JalaliDateConverter.get_persian_month_name(jalali_date["jm"])
            return f"{jalali_date['jd']} {month_name} {jalali_date['jy']}"
        except Exception as e:
            print(f"Error formatting Jalali date with names: {e}")
            return ""

    @staticmethod
    def jalali_string_to_iso(jalali_date_str: str) -> Optional[str]:
        """Convert Jalali date string to ISO date string.

        Args:
            jalali_date_str: Jalali date string (e.g., "1404-08-24")

        Returns:
            ISO format date string (YYYY-MM-DD) or None if conversion fails
        """
        if not jalali_date_str:
            return None

        try:
            parts = jalali_date_str.split("-")
            if len(parts) < 3:
                return None

            jy, jm, jd = int(parts[0]), int(parts[1]), int(parts[2])
            gregorian = JalaliDateConverter.jalali_to_gregorian(jy, jm, jd)
            if not gregorian:
                return None

            return f"{gregorian['y']:04d}-{gregorian['m']:02d}-{gregorian['d']:02d}"
        except Exception as e:
            print(f"Error converting Jalali string to ISO: {e}")
            return None

    @staticmethod
    def compare_jalali_dates(
        iso_date_1: str, iso_date_2: str
    ) -> int:
        """Compare two ISO date strings based on Jalali calendar.

        Args:
            iso_date_1: First ISO format date string
            iso_date_2: Second ISO format date string

        Returns:
            -1 if date1 < date2, 0 if equal, 1 if date1 > date2
        """
        try:
            # For comparison, we can just use the ISO strings directly
            # since ISO format sorts chronologically
            if iso_date_1 < iso_date_2:
                return -1
            elif iso_date_1 > iso_date_2:
                return 1
            return 0
        except Exception as e:
            print(f"Error comparing Jalali dates: {e}")
            return 0
