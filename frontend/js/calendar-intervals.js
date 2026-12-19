/* Exact interval projection for the veterinarian availability grid.
 * API intervals are half-open, offset-aware and authoritative. */
const PawthyCalendar = (() => {
    const MINUTE = 60000;
    const time = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Europe/Istanbul", hour: "2-digit", minute: "2-digit", second: "2-digit",
        hourCycle: "h23"
    });

    function clipToHour(intervals, hourStart) {
        const from = new Date(hourStart).getTime();
        const to = from + 60 * MINUTE;
        return intervals
            .map(interval => ({
                status: interval.status,
                start: Math.max(from, Date.parse(interval.starts_at)),
                end: Math.min(to, Date.parse(interval.ends_at))
            }))
            .filter(segment => segment.start < segment.end)
            .sort((a, b) => a.start - b.start);
    }

    function clock(timestamp) {
        return time.format(new Date(timestamp)).replace(/:00$/, "");
    }

    function displayEnd(timestamp) {
        return clock(timestamp) === "00:00" ? "24:00" : clock(timestamp);
    }

    // Minute-resolution forms must never round outward into a busy/closed
    // period. A same-day form cannot represent midnight as an end time.
    function minuteWindow(segment, maxMinutes = Infinity, minMinutes = 1) {
        const start = Math.ceil(segment.start / MINUTE) * MINUTE;
        const boundary = Math.floor(segment.end / MINUTE) * MINUTE;
        const end = Math.min(
            clock(boundary) === "00:00" ? boundary - MINUTE : boundary,
            start + maxMinutes * MINUTE
        );
        if (end - start < minMinutes * MINUTE) return null;
        return { start: clock(start), end: clock(end) };
    }

    return { clipToHour, clock, displayEnd, minuteWindow };
})();

if (typeof module !== "undefined" && module.exports) module.exports = PawthyCalendar;
