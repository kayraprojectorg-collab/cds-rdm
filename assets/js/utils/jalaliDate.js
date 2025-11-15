/**
 * Jalali Date Utility Functions
 * Provides conversion and formatting utilities for Jalali (Persian) calendar dates
 */

import { DateTime } from "luxon";
import jalaali from "jalaali-js";

/**
 * Converts ISO date string to Jalali date object
 * @param {string} isoDateString - ISO format date string (e.g., "2025-11-15T21:33:00Z")
 * @returns {object} Jalali date object {jy, jm, jd} or null if invalid
 */
export const convertToJalali = (isoDateString) => {
  if (!isoDateString) return null;

  try {
    const dt = DateTime.fromISO(isoDateString);
    if (!dt.isValid) return null;

    const gregorianDate = {
      y: dt.year,
      m: dt.month,
      d: dt.day,
    };

    return jalaali.toJalaali(gregorianDate);
  } catch (error) {
    console.error("Error converting to Jalali date:", error);
    return null;
  }
};

/**
 * Converts Jalali date object to Gregorian date
 * @param {number} jy - Jalali year
 * @param {number} jm - Jalali month
 * @param {number} jd - Jalali day
 * @returns {object} Gregorian date object {y, m, d} or null if invalid
 */
export const convertToGregorian = (jy, jm, jd) => {
  try {
    return jalaali.toGregorian(jy, jm, jd);
  } catch (error) {
    console.error("Error converting to Gregorian date:", error);
    return null;
  }
};

/**
 * Formats an ISO date string to Jalali date string
 * @param {string} isoDateString - ISO format date string
 * @param {string} format - Format string (default: "jyyyy-jmm-jdd HH:mm")
 * @returns {string} Formatted Jalali date string
 */
export const formatJalaliDate = (isoDateString, format = "jyyyy-jmm-jdd HH:mm") => {
  if (!isoDateString) return "";

  try {
    const dt = DateTime.fromISO(isoDateString);
    if (!dt.isValid) return "";

    const jalaliDate = convertToJalali(isoDateString);
    if (!jalaliDate) return "";

    // Pad numbers with leading zeros
    const jy = String(jalaliDate.jy).padStart(4, "0");
    const jm = String(jalaliDate.jm).padStart(2, "0");
    const jd = String(jalaliDate.jd).padStart(2, "0");
    const hours = String(dt.hour).padStart(2, "0");
    const minutes = String(dt.minute).padStart(2, "0");
    const seconds = String(dt.second).padStart(2, "0");

    // Apply format string replacements
    return format
      .replace("jyyyy", jy)
      .replace("jyy", jy.slice(-2))
      .replace("jmm", jm)
      .replace("jdd", jd)
      .replace("HH", hours)
      .replace("mm", minutes)
      .replace("ss", seconds);
  } catch (error) {
    console.error("Error formatting Jalali date:", error);
    return "";
  }
};

/**
 * Formats an ISO date string to just Jalali date (without time)
 * @param {string} isoDateString - ISO format date string
 * @returns {string} Formatted Jalali date string (jyyyy-jmm-jdd)
 */
export const formatJalaliDateOnly = (isoDateString) => {
  return formatJalaliDate(isoDateString, "jyyyy-jmm-jdd");
};

/**
 * Gets Persian month name
 * @param {number} monthNumber - Month number (1-12)
 * @returns {string} Persian month name
 */
export const getPersianMonthName = (monthNumber) => {
  const persianMonths = [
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
  ];

  if (monthNumber < 1 || monthNumber > 12) return "";
  return persianMonths[monthNumber - 1];
};

/**
 * Gets Persian day name
 * @param {number} dayNumber - Day number (0-6, where 0 is Saturday)
 * @returns {string} Persian day name
 */
export const getPersianDayName = (dayNumber) => {
  const persianDays = [
    "شنبه",
    "یکشنبه",
    "دوشنبه",
    "سه‌شنبه",
    "چهارشنبه",
    "پنج‌شنبه",
    "جمعه",
  ];

  if (dayNumber < 0 || dayNumber > 6) return "";
  return persianDays[dayNumber];
};

/**
 * Formats date with Persian month and day names
 * @param {string} isoDateString - ISO format date string
 * @returns {string} Formatted date string with Persian names
 */
export const formatJalaliDateWithNames = (isoDateString) => {
  if (!isoDateString) return "";

  try {
    const jalaliDate = convertToJalali(isoDateString);
    if (!jalaliDate) return "";

    const monthName = getPersianMonthName(jalaliDate.jm);
    const dayName = getPersianDayName(
      DateTime.fromISO(isoDateString).weekday % 7
    );

    return `${jalaliDate.jd} ${monthName} ${jalaliDate.jy}`;
  } catch (error) {
    console.error("Error formatting Jalali date with names:", error);
    return "";
  }
};

/**
 * Converts a Jalali date string (jyyyy-jmm-jdd) to ISO date string
 * @param {string} jalaliDateString - Jalali date string format
 * @returns {string} ISO date string or null
 */
export const jalaliStringToISO = (jalaliDateString) => {
  if (!jalaliDateString) return null;

  try {
    const parts = jalaliDateString.split("-");
    if (parts.length < 3) return null;

    const jy = parseInt(parts[0]);
    const jm = parseInt(parts[1]);
    const jd = parseInt(parts[2]);

    const gregorianDate = convertToGregorian(jy, jm, jd);
    if (!gregorianDate) return null;

    return DateTime.fromObject({
      year: gregorianDate.y,
      month: gregorianDate.m,
      day: gregorianDate.d,
    }).toISODate();
  } catch (error) {
    console.error("Error converting Jalali string to ISO:", error);
    return null;
  }
};

/**
 * Compares two ISO date strings (for sorting by Jalali date)
 * @param {string} date1ISO - First ISO date string
 * @param {string} date2ISO - Second ISO date string
 * @returns {number} -1 if date1 < date2, 0 if equal, 1 if date1 > date2
 */
export const compareJalaliDates = (date1ISO, date2ISO) => {
  try {
    const dt1 = DateTime.fromISO(date1ISO);
    const dt2 = DateTime.fromISO(date2ISO);

    if (dt1 < dt2) return -1;
    if (dt1 > dt2) return 1;
    return 0;
  } catch (error) {
    console.error("Error comparing Jalali dates:", error);
    return 0;
  }
};

/**
 * Get current date in Jalali format
 * @returns {object} Current Jalali date {jy, jm, jd}
 */
export const getCurrentJalaliDate = () => {
  const now = DateTime.now();
  return convertToJalali(now.toISO());
};

/**
 * Format current date in Jalali format
 * @param {string} format - Format string (default: "jyyyy-jmm-jdd HH:mm")
 * @returns {string} Formatted current Jalali date
 */
export const formatCurrentJalaliDate = (format = "jyyyy-jmm-jdd HH:mm") => {
  const now = DateTime.now();
  return formatJalaliDate(now.toISO(), format);
};
